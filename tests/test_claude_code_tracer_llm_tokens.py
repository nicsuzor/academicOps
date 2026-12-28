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
