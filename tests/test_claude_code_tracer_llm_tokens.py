"""LLM span token extraction across delayed transcript flushes and native-trace dedup."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import claude_code_tracer as cct
import pytest
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

CONFIG = {"endpoint": "http://collector.invalid:4318", "project_name": "academicOps"}
SESSION = "sess-llm-tokens"


class _CollectingExporter(SpanExporter):
    def __init__(self) -> None:
        self.spans = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass

    def named(self, name: str) -> list:
        return [s for s in self.spans if s.name == name]

    def kind(self, kind_name: str) -> list:
        return [
            s
            for s in self.spans
            if (s.attributes or {}).get("openinference.span.kind") == kind_name
        ]


@pytest.fixture
def tracer_env(tmp_path, monkeypatch):
    monkeypatch.setattr(cct, "STATE_DIR", tmp_path / "tracer")
    monkeypatch.setenv("HOME", str(tmp_path))
    for var in (
        "AOPS_SESSION_ID",
        "CLAUDE_PROJECT_DIR",
        "CLAUDE_CODE_REMOTE",
        "TRACEPARENT",
        "TRACESTATE",
        "CLAUDE_CODE_ENABLE_TELEMETRY",
        "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA",
        "ENABLE_ENHANCED_TELEMETRY_BETA",
        "ENABLE_BETA_TRACING_DETAILED",
        "BETA_TRACING_ENDPOINT",
        "OTEL_TRACES_EXPORTER",
        "AOPS_HOOK_EMIT_LLM_SPANS",
    ):
        monkeypatch.delenv(var, raising=False)
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("", encoding="utf-8")
    return transcript


@pytest.fixture
def exporter():
    exp = _CollectingExporter()
    with patch.object(cct, "_create_exporter", return_value=exp):
        yield exp


def _write_transcript(path: Path, entries: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


def _assistant_entry(
    msg_id: str,
    model: str,
    usage: dict,
    content: list | None = None,
    ts: str = "2026-10-24T00:00:01.000Z",
) -> dict:
    msg: dict = {
        "id": msg_id,
        "model": model,
        "role": "assistant",
        "usage": usage,
    }
    if content is not None:
        msg["content"] = content
    return {"type": "assistant", "timestamp": ts, "message": msg}


def _tool_use(tool_use_id: str) -> dict:
    return {"type": "tool_use", "id": tool_use_id, "name": "Bash", "input": {}}


def _user_entry(text: str, ts: str = "2026-10-24T00:00:00.000Z") -> dict:
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}}


def test_delayed_transcript_usage_resolves_on_later_flush(tracer_env, exporter):
    """When usage is missing at tool completion, it resolves when transcript is flushed at turn stop."""
    cct.handle_user_prompt_submit(
        {"session_id": SESSION, "prompt": "Start task", "transcript_path": str(tracer_env)},
        CONFIG,
    )
    _write_transcript(tracer_env, [_user_entry("Start task")])
    cct.handle_pre_tool(
        {
            "session_id": SESSION,
            "tool_name": "Read",
            "tool_input": {"path": "file.txt"},
            "tool_use_id": "toolu_read",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )
    cct.handle_post_tool(
        {
            "session_id": SESSION,
            "tool_name": "Read",
            "tool_input": {"path": "file.txt"},
            "tool_response": "file content\n",
            "tool_use_id": "toolu_read",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )

    assert len(exporter.kind("TOOL")) == 1

    usage_1 = {
        "input_tokens": 100,
        "output_tokens": 15,
        "cache_read_input_tokens": 50,
        "cache_creation_input_tokens": 0,
    }
    usage_2 = {
        "input_tokens": 150,
        "output_tokens": 30,
        "cache_read_input_tokens": 60,
        "cache_creation_input_tokens": 0,
    }
    _write_transcript(
        tracer_env,
        [
            _user_entry("Start task"),
            _assistant_entry("msg_1", "claude-sonnet-4", usage_1),
            {
                "type": "user",
                "timestamp": "2026-10-24T00:00:02.000Z",
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": "toolu_read",
                            "content": "file content\n",
                        }
                    ],
                },
            },
            _assistant_entry("msg_2", "claude-sonnet-4", usage_2),
        ],
    )

    cct.handle_stop(
        {
            "session_id": SESSION,
            "last_assistant_message": "Task complete with file content.",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )

    llm_spans = exporter.kind("LLM")
    assert len(llm_spans) == 2, f"Expected 2 LLM spans, got {len(llm_spans)}"

    attrs_1 = llm_spans[0].attributes or {}
    assert attrs_1["llm.token_count.prompt"] == 150
    assert attrs_1["llm.token_count.completion"] == 15

    attrs_2 = llm_spans[1].attributes or {}
    assert attrs_2["llm.token_count.prompt"] == 210
    assert attrs_2["llm.token_count.completion"] == 30


_USAGE = {"input_tokens": 10, "output_tokens": 5}


# ---------------------------------------------------------------------------
# AC4: The transcript decides how many model calls a turn has
# ---------------------------------------------------------------------------


class _LiveSession:
    """Fires hooks and writes transcript entries in the order Claude Code does."""

    def __init__(self, transcript: Path) -> None:
        self.transcript = transcript
        self.entries: list[dict] = []

    def hook(self, handler, **data) -> None:
        base = {
            "session_id": SESSION,
            "prompt_id": "p1",
            "transcript_path": str(self.transcript),
        }
        handler({**base, **data}, CONFIG)

    def write(self, *entries: dict) -> None:
        self.entries.extend(entries)
        _write_transcript(self.transcript, self.entries)

    def prompt(self, text: str) -> None:
        self.hook(cct.handle_user_prompt_submit, prompt=text)
        self.write(_user_entry(text))

    def run_tool(self, tool_use_id: str) -> None:
        call = {"tool_name": "Bash", "tool_input": {"command": tool_use_id}}
        self.hook(cct.handle_pre_tool, **call, tool_use_id=tool_use_id)
        self.hook(
            cct.handle_post_tool,
            **call,
            tool_use_id=tool_use_id,
            tool_response=f"result of {tool_use_id}",
        )


def test_tools_of_one_response_run_in_sequence_are_one_model_call(tracer_env, exporter):
    """Tools that one response asks for can each start after the last has finished."""
    live = _LiveSession(tracer_env)
    live.prompt("Touch three files")
    live.write(
        *(
            _assistant_entry("msg_1", "claude-opus", _USAGE, [_tool_use(t)])
            for t in ("t1", "t2", "t3")
        )
    )
    for tool_use_id in ("t1", "t2", "t3"):
        live.run_tool(tool_use_id)
    live.write(_assistant_entry("msg_2", "claude-opus", _USAGE, [{"type": "text", "text": "x"}]))
    live.hook(cct.handle_stop, last_assistant_message="Done.")

    first, second = exporter.kind("LLM")
    assert first.attributes["llm.message.id"] == "msg_1"
    assert second.attributes["llm.message.id"] == "msg_2"
    assert all(t in first.attributes["output.value"] for t in ("t1", "t2", "t3"))
    assert "result of t3" in second.attributes["input.value"]
    assert second.attributes["output.value"] == "Done."
    assert {t.parent.span_id for t in exporter.kind("TOOL")} == {first.context.span_id}


@pytest.mark.parametrize("continuation_uses_a_tool", [False, True])
def test_model_calls_after_a_refused_reply_are_recorded_once(
    tracer_env, exporter, continuation_uses_a_tool
):
    """A Stop hook that refuses the reply makes Claude Code ask again with no new prompt."""
    live = _LiveSession(tracer_env)
    live.prompt("How many?")
    live.write(_assistant_entry("msg_1", "claude-opus", _USAGE))
    live.hook(cct.handle_stop, last_assistant_message="Forty.", stop_hook_active=False)
    live.write({**_user_entry("Stop hook feedback"), "isMeta": True})
    expected = ["msg_1", "msg_2"]
    if continuation_uses_a_tool:
        live.write(_assistant_entry("msg_2", "claude-opus", _USAGE, [_tool_use("t1")]))
        live.run_tool("t1")
        expected.append("msg_3")
    live.write(_assistant_entry(expected[-1], "claude-opus", _USAGE))
    live.hook(cct.handle_stop, last_assistant_message="Unknown.", stop_hook_active=True)

    assert [s.attributes["llm.message.id"] for s in exporter.kind("LLM")] == expected
    refused, continued = exporter.named("claude-code-turn")
    assert refused.attributes["output.value"] == "Forty."
    assert continued.attributes["output.value"] == "Unknown."
    assert continued.attributes["turn.source"] == "continuation"
    assert continued.parent.span_id == refused.context.span_id
    assert len({s.context.trace_id for s in exporter.spans}) == 1


@pytest.mark.parametrize("next_event", ["prompt", "session end"])
def test_an_interrupted_second_reply_is_recorded_at_the_next_event(
    tracer_env, exporter, next_event
):
    """Interrupting the model after a refusal fires no tool hook and no Stop."""
    live = _LiveSession(tracer_env)
    live.prompt("How many?")
    live.write(_assistant_entry("msg_1", "claude-opus", _USAGE))
    live.hook(cct.handle_stop, last_assistant_message="Forty.", stop_hook_active=False)
    live.write({**_user_entry("Stop hook feedback"), "isMeta": True})
    live.write(_assistant_entry("msg_2", "claude-opus", _USAGE))
    expected = ["msg_1", "msg_2"]
    if next_event == "prompt":
        live.hook(cct.handle_user_prompt_submit, prompt="Next", prompt_id="p2")
        live.write(_user_entry("Next"), _assistant_entry("msg_3", "claude-opus", _USAGE))
        live.hook(cct.handle_stop, last_assistant_message="Ok.", prompt_id="p2")
        expected.append("msg_3")
    else:
        live.hook(cct.handle_session_end)

    assert [s.attributes["llm.message.id"] for s in exporter.kind("LLM")] == expected
    refused, continued = exporter.named("claude-code-turn")[:2]
    assert continued.attributes["turn.source"] == "continuation"
    assert continued.parent.span_id == refused.context.span_id


def test_a_turn_with_no_new_prompt_does_not_resend_earlier_calls(tracer_env, exporter):
    """A tool can open a turn when no UserPromptSubmit fired and the prompt id is new."""
    live = _LiveSession(tracer_env)
    live.prompt("First")
    live.write(_assistant_entry("msg_1", "claude-opus", _USAGE))
    live.hook(cct.handle_stop, last_assistant_message="One.")
    live.write(_assistant_entry("msg_2", "claude-opus", _USAGE, [_tool_use("t1")]))
    call = {"tool_name": "Bash", "tool_input": {"command": "x"}, "tool_use_id": "t1"}
    live.hook(cct.handle_pre_tool, **call, prompt_id="p2")
    live.hook(cct.handle_post_tool, **call, prompt_id="p2", tool_response="r")
    live.write(_assistant_entry("msg_3", "claude-opus", _USAGE))
    live.hook(cct.handle_stop, last_assistant_message="Two.", prompt_id="p2")

    sent = [s.attributes["llm.message.id"] for s in exporter.kind("LLM")]
    assert sent == ["msg_1", "msg_2", "msg_3"]


def test_a_session_with_no_transcript_records_no_invented_model_calls(tracer_env, exporter):
    """Some hosted sessions run hooks where no transcript is written."""
    tracer_env.unlink()
    live = _LiveSession(tracer_env)
    live.hook(cct.handle_user_prompt_submit, prompt="Hello")
    live.run_tool("t1")
    live.hook(cct.handle_stop, last_assistant_message="Hi.")

    assert exporter.kind("LLM") == []
    (root,) = exporter.named("claude-code-turn")
    assert root.attributes["model_calls.missing"] == "no transcript"
    assert root.attributes["output.value"] == "Hi."


def test_valid_traceparent_suppresses_llm_spans_unless_disabled_or_overridden(
    tracer_env, exporter, monkeypatch
):
    """Valid TRACEPARENT suppresses hook LLM spans unless OTEL_TRACES_EXPORTER=none or AOPS_HOOK_EMIT_LLM_SPANS=1."""
    usage = {
        "input_tokens": 90,
        "output_tokens": 10,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
    }
    monkeypatch.setenv("TRACEPARENT", "00-11112222333344445555666677778888-aaaabbbbccccdddd-01")

    def _run_turn(sid: str) -> None:
        tracer_env.write_text("")
        cct.handle_user_prompt_submit(
            {"session_id": sid, "prompt": "Check dedup", "transcript_path": str(tracer_env)},
            CONFIG,
        )
        _write_transcript(
            tracer_env,
            [
                _user_entry("Check dedup"),
                _assistant_entry("msg_tp_1", "claude-sonnet-4", usage),
            ],
        )
        cct.handle_stop(
            {
                "session_id": sid,
                "last_assistant_message": "Dedup checked.",
                "transcript_path": str(tracer_env),
            },
            CONFIG,
        )

    _run_turn(f"{SESSION}-tp-only")
    assert exporter.kind("LLM") == []
    assert len(exporter.named("claude-code-turn")) == 1

    # An unsampled TRACEPARENT (Claude Code in the cloud) exports no native spans
    exporter.spans.clear()
    with monkeypatch.context() as mp:
        mp.setenv("TRACEPARENT", "00-11112222333344445555666677778888-aaaabbbbccccdddd-00")
        _run_turn(f"{SESSION}-tp-unsampled")
    assert len(exporter.kind("LLM")) == 1

    # A cloud session's TRACEPARENT is the platform's, so a sampled one says nothing of native spans
    exporter.spans.clear()
    with monkeypatch.context() as mp:
        mp.setenv("CLAUDE_CODE_REMOTE", "true")
        _run_turn(f"{SESSION}-tp-cloud")
    assert len(exporter.kind("LLM")) == 1
    exporter.spans.clear()
    monkeypatch.setenv("OTEL_TRACES_EXPORTER", "none")
    _run_turn(f"{SESSION}-tp-none")
    assert len(exporter.kind("LLM")) == 1

    exporter.spans.clear()
    monkeypatch.setenv("OTEL_TRACES_EXPORTER", "otlp")
    monkeypatch.setenv("AOPS_HOOK_EMIT_LLM_SPANS", "1")
    _run_turn(f"{SESSION}-tp-override")
    assert len(exporter.kind("LLM")) == 1


def test_subagent_events_do_not_rename_the_session_they_run_in(exporter, tracer_env):
    base = {"session_id": SESSION, "transcript_path": str(tracer_env)}
    sub = {**base, "agent_id": "a1b2c3", "agent_type": "crew:bayard"}
    cct.handle_user_prompt_submit({**base, "prompt": "Compose a workflow"}, CONFIG)
    cct.handle_subagent_start(sub, CONFIG)
    call = {**sub, "tool_name": "Read", "tool_use_id": "toolu_1", "tool_input": {"file_path": "x"}}
    cct.handle_pre_tool(call, CONFIG)
    cct.handle_post_tool({**call, "tool_response": "ok"}, CONFIG)
    cct.handle_subagent_stop(sub, CONFIG)
    cct.handle_stop({**base, "last_assistant_message": "Composed."}, CONFIG)

    turn = exporter.named("claude-code-turn")[-1]
    assert "agent.name" not in turn.attributes


_WAKE = '<wake><message trigger="true" from="human" trust="principal">hi</message></wake>'
_NOTICE = '<wake reason="thread-computer-status"></wake>'
_USAGE = {"input_tokens": 10, "output_tokens": 5}


@pytest.mark.parametrize("transcript_found_late", [False, True])
@pytest.mark.parametrize(
    "before",
    [
        # Queued messages open the session: only the last, a notice, reaches the hook
        [{**_user_entry("<relay/>"), "isMeta": True}, _user_entry(_WAKE)],
        # A notice alone opens a later turn
        [_user_entry("Earlier"), _assistant_entry("msg_0", "claude-old", _USAGE)],
    ],
)
def test_turn_opened_by_an_automatic_notice_counts_its_own_calls(
    tracer_env, exporter, before, transcript_found_late
):
    """Counting prompts to find the turn finds none, and its calls are recorded with 0 tokens."""
    _write_transcript(tracer_env, before)
    path = "" if transcript_found_late else str(tracer_env)
    cct.handle_user_prompt_submit(
        {"session_id": SESSION, "prompt": _NOTICE, "prompt_id": "p1", "transcript_path": path},
        CONFIG,
    )
    _write_transcript(
        tracer_env,
        [
            *before,
            {**_user_entry(_NOTICE), "isMeta": True, "promptId": "p1"},
            _assistant_entry("msg_1", "claude-opus", {"input_tokens": 100, "output_tokens": 7}),
        ],
    )
    stop = {"session_id": SESSION, "prompt_id": "p1", "last_assistant_message": "Done."}
    cct.handle_stop({**stop, "transcript_path": str(tracer_env)}, CONFIG)

    (span,) = exporter.kind("LLM")
    assert span.attributes["llm.model_name"] == "claude-opus"
    assert span.attributes["llm.token_count.total"] == 107


def test_first_turn_of_a_forked_session_counts_its_own_call(tracer_env, exporter):
    """A fork copies old prompts under the new turn's id, so the id alone finds the oldest."""
    prompt = {"session_id": SESSION, "prompt": "Third", "prompt_id": "p3"}
    cct.handle_user_prompt_submit({**prompt, "transcript_path": ""}, CONFIG)
    _write_transcript(
        tracer_env,
        [
            {**_user_entry("First"), "promptId": "p3"},
            _assistant_entry("msg_1", "claude-old", _USAGE),
            {**_user_entry("Third"), "promptId": "p3"},
            _assistant_entry("msg_3", "claude-opus", {"input_tokens": 100, "output_tokens": 7}),
            {**_user_entry("Skill text"), "promptId": "p3", "isMeta": True},
        ],
    )
    stop = {"session_id": SESSION, "prompt_id": "p3", "last_assistant_message": "Done."}
    cct.handle_stop({**stop, "transcript_path": str(tracer_env)}, CONFIG)

    (span,) = exporter.kind("LLM")
    assert span.attributes["llm.message.id"] == "msg_3"
    assert span.attributes["llm.token_count.total"] == 107
