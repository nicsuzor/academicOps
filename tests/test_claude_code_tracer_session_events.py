"""Tool spans are redacted and capped, turn numbers carry across a session's
turns, and permission, notification, compaction and failed-turn events reach
Phoenix as spans under the turn they happened in.

The hooks are driven the way Claude Code drives them: one call per hook
event, a fresh state load each time, exports captured by a collecting
exporter in place of OTLP.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult
from opentelemetry.trace import StatusCode

REPO_ROOT = Path(__file__).resolve().parent.parent
LIB_HOOKS = REPO_ROOT / "lib" / "hooks"
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
# Appended, never inserted at the front: ida's handlers.py must not shadow
# another test module's bare handlers import. The directory is needed on the
# path so ida's handlers can import agy_tracer.
if str(IDA_HOOKS) not in sys.path:
    sys.path.append(str(IDA_HOOKS))

import claude_code_tracer as cct
import dispatch

# ida wires every hook event to the shared tracer.
_handlers_spec = importlib.util.spec_from_file_location(
    "tracer_events_ida_handlers", IDA_HOOKS / "handlers.py"
)
assert _handlers_spec is not None and _handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(_handlers_spec)
sys.modules["tracer_events_ida_handlers"] = handlers
_handlers_spec.loader.exec_module(handlers)

CONFIG = {"endpoint": "http://collector.invalid:4318", "project_name": "test"}
SESSION = "sess-session-events"
SECRET = "ghp_supersecretvalue123456"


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
        "CLAUDE_CODE_REMOTE_SESSION_ID",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "GENAI_ENGINE_TRACE_PROTOCOL",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "OTEL_EXPORTER_OTLP_PROTOCOL",
        "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
    ):
        monkeypatch.delenv(var, raising=False)
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("")
    return transcript


@pytest.fixture
def exporter():
    exp = _CollectingExporter()
    with patch.object(cct, "_create_exporter", return_value=exp):
        yield exp


def _hook(handler, transcript: Path, **payload) -> None:
    handler({"session_id": SESSION, "transcript_path": str(transcript), **payload}, CONFIG)


def _hex(span_id: int) -> str:
    return f"{span_id:016x}"


# --- Tool span input and output: redaction and size cap ----------------------


@pytest.mark.parametrize(
    "var",
    ["GH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "ANTIGRAVITY_CSRF_TOKEN", "DISPATCHER_MCP_TOKEN_ID"],
)
def test_tool_span_input_and_output_redact_secrets(monkeypatch, var):
    monkeypatch.setenv(var, SECRET)
    rec = cct._build_tool_span_record(
        tool_name="Bash",
        tool_input={"command": f"curl -H 'Authorization: {SECRET}' https://x"},
        tool_response={"stdout": f"token={SECRET}"},
        start_ns=1,
        end_ns=2,
        trace_id="0" * 32,
        root_span_id="0" * 16,
    )
    attrs = rec["attributes"]
    assert SECRET not in attrs["input.value"]
    assert SECRET not in attrs["output.value"]
    assert "<REDACTED_SECRET>" in attrs["input.value"]
    assert "<REDACTED_SECRET>" in attrs["output.value"]


def test_failed_tool_span_redacts_error_message_and_status(monkeypatch):
    monkeypatch.setenv("SOME_API_KEY", SECRET)
    rec = cct._build_tool_span_record(
        tool_name="Bash",
        tool_input={"command": "x"},
        tool_response=f"denied for {SECRET}",
        start_ns=1,
        end_ns=2,
        trace_id="0" * 32,
        root_span_id="0" * 16,
        is_failure=True,
        error_msg=f"bad key {SECRET}",
    )
    assert SECRET not in rec["attributes"]["output.value"]
    assert SECRET not in rec["error_msg"]


def test_tool_span_input_and_output_are_capped(monkeypatch):
    monkeypatch.setattr(cct, "_MAX_ATTR_BYTES", 100)
    rec = cct._build_tool_span_record(
        tool_name="Read",
        tool_input={"file_path": "/a" * 200},
        tool_response="x" * 1000,
        start_ns=1,
        end_ns=2,
        trace_id="0" * 32,
        root_span_id="0" * 16,
    )
    for key in ("input.value", "output.value"):
        value = rec["attributes"][key]
        assert value.endswith("...[truncated]")
        assert len(value.encode()) == 100 + len("...[truncated]")


def test_retriever_input_is_redacted(monkeypatch):
    monkeypatch.setenv("GH_TOKEN", SECRET)
    rec = cct._build_tool_span_record(
        tool_name="WebFetch",
        tool_input={"url": f"https://x/?t={SECRET}"},
        tool_response="ok",
        start_ns=1,
        end_ns=2,
        trace_id="0" * 32,
        root_span_id="0" * 16,
    )
    assert SECRET not in rec["attributes"]["input.value"]


def test_exported_tool_span_is_redacted(tracer_env, exporter, monkeypatch):
    """Through the real PreToolUse/PostToolUse hooks, not just the record builder."""
    monkeypatch.setenv("GH_TOKEN", SECRET)
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    tin = {"command": f"echo {SECRET}"}
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input=tin, tool_use_id="t1")
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="Bash",
        tool_input=tin,
        tool_use_id="t1",
        tool_response={"stdout": SECRET},
    )
    (span,) = exporter.named("Bash")
    assert SECRET not in span.attributes["input.value"]
    assert SECRET not in span.attributes["output.value"]


def test_turn_root_redacts_prompt_and_stop_output(tracer_env, exporter, monkeypatch):
    """The turn root CHAIN span carries prompt as input.value and last assistant message
    as output.value; both are redacted."""
    monkeypatch.setenv("GH_TOKEN", SECRET)
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt=f"use token {SECRET}")
    _hook(cct.handle_stop, tracer_env, last_assistant_message=f"done with {SECRET}")
    (span,) = exporter.named("claude-code-turn")
    assert SECRET not in span.attributes["input.value"]
    assert "<REDACTED_SECRET>" in span.attributes["input.value"]
    assert SECRET not in span.attributes["output.value"]
    assert "<REDACTED_SECRET>" in span.attributes["output.value"]


def test_turn_root_redacts_a_secret_cut_by_the_preview_limit(tracer_env, exporter, monkeypatch):
    """Redaction runs before the preview cut, so no prefix of the secret survives."""
    monkeypatch.setenv("GH_TOKEN", SECRET)
    prompt = "x" * 490 + SECRET
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt=prompt)
    _hook(cct.handle_stop, tracer_env, last_assistant_message="ok")
    (span,) = exporter.named("claude-code-turn")
    assert SECRET[:10] not in span.attributes["input.value"]


# --- turn_number across turns -------------------------------------------------


def _turn_numbers(exporter: _CollectingExporter) -> list[int]:
    return [s.attributes["turn_number"] for s in exporter.named("claude-code-turn")]


def test_turn_number_increments_across_turns(tracer_env, exporter):
    for prompt in ("one", "two", "three"):
        _hook(cct.handle_user_prompt_submit, tracer_env, prompt=prompt)
        _hook(cct.handle_stop, tracer_env)
    assert _turn_numbers(exporter) == [1, 2, 3]


def test_turn_number_increments_when_a_turn_starts_without_user_prompt_submit(tracer_env, exporter):
    """The PreToolUse fallback that opens a turn reads the same counter."""
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="one")
    _hook(cct.handle_stop, tracer_env)
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input={}, tool_use_id="t")
    _hook(cct.handle_stop, tracer_env)
    assert _turn_numbers(exporter) == [1, 2]


def test_session_end_deletes_state(tracer_env, exporter):
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="one")
    _hook(cct.handle_stop, tracer_env)
    _hook(cct.handle_session_end, tracer_env)
    assert not cct._state_path(SESSION).exists()


def test_session_end_sends_a_turn_left_open(tracer_env, exporter):
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="one")
    _hook(cct.handle_session_end, tracer_env)
    assert _turn_numbers(exporter) == [1]
    assert not cct._state_path(SESSION).exists()


def _append_prompt(transcript: Path, text: str) -> None:
    """Write a human prompt the way Claude Code does once UserPromptSubmit returns."""
    entry = {"type": "user", "message": {"role": "user", "content": text}}
    with transcript.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def _prompted_turn(transcript: Path, text: str) -> None:
    _hook(cct.handle_user_prompt_submit, transcript, prompt=text)
    _append_prompt(transcript, text)
    _hook(cct.handle_stop, transcript)


def test_turn_number_continues_after_session_end_and_resume(tracer_env, exporter):
    """``claude --resume`` reuses the session id and transcript, but SessionEnd
    deleted the state file holding the counter."""
    _prompted_turn(tracer_env, "one")
    _prompted_turn(tracer_env, "two")
    _hook(cct.handle_session_end, tracer_env)
    assert not cct._state_path(SESSION).exists()

    _prompted_turn(tracer_env, "three")
    assert _turn_numbers(exporter) == [1, 2, 3]


def test_turn_opened_by_pre_tool_continues_after_resume(tracer_env, exporter):
    _prompted_turn(tracer_env, "one")
    _hook(cct.handle_session_end, tracer_env)

    _append_prompt(tracer_env, "two")
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input={}, tool_use_id="t")
    _hook(cct.handle_stop, tracer_env)
    assert _turn_numbers(exporter) == [1, 2]


def test_unprompted_turn_root_carries_own_trigger_not_repeated_prompt(tracer_env, exporter):
    """A turn starting without a new user prompt (e.g. continuation or unprompted tool)
    carries its own trigger as input.value and turn.source, rather than repeating
    the earlier turn's prompt."""
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="first prompt")
    _append_prompt(tracer_env, "first prompt")
    _hook(cct.handle_stop, tracer_env, last_assistant_message="first reply")

    # Turn 2 starts via PreToolUse without a new UserPromptSubmit or new transcript entry
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        tool_name="Bash",
        tool_input={"command": "ls -la", "description": "list files"},
        tool_use_id="t2",
    )
    _hook(cct.handle_stop, tracer_env, last_assistant_message="second reply")

    roots = exporter.named("claude-code-turn")
    assert len(roots) == 2
    turn1, turn2 = roots
    assert turn1.attributes["input.value"] == "first prompt"
    assert turn1.attributes["output.value"] == "first reply"

    assert turn2.attributes.get("input.value") != "first prompt"
    assert "Bash" in turn2.attributes.get("input.value", "")
    assert turn2.attributes.get("turn.source") == "tool"
    assert turn2.attributes["output.value"] == "second reply"


def test_subagent_background_tool_does_not_create_phantom_repeated_prompt_turn(
    tracer_env, exporter
):
    """In-process subagent background tool calls while the main turn is closed
    must not open a phantom turn root that repeats the parent turn's prompt."""
    # Turn 1: Main thread dispatches a subagent
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="scheduled task")
    _append_prompt(tracer_env, "scheduled task")
    tin = {"subagent_type": "sweeper", "prompt": "run sweep"}
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Agent", tool_input=tin, tool_use_id="a1")
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="Agent",
        tool_input=tin,
        tool_use_id="a1",
        tool_response={"agentId": "sub_1", "agentType": "sweeper"},
    )
    _hook(cct.handle_stop, tracer_env, last_assistant_message="sweeper running")

    # Background subagent executes a tool call while main turn is closed
    sub_tool_in = {"command": "echo check"}
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub_1",
        agent_type="sweeper",
        tool_name="Bash",
        tool_input=sub_tool_in,
        tool_use_id="st1",
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub_1",
        agent_type="sweeper",
        tool_name="Bash",
        tool_input=sub_tool_in,
        tool_use_id="st1",
        tool_response={"stdout": "check"},
    )

    # Hand-back arrives from subagent
    _hook(
        cct.handle_user_prompt_submit,
        tracer_env,
        prompt="<agent-message from='sub_1'>done</agent-message>",
    )
    _append_prompt(tracer_env, "<agent-message from='sub_1'>done</agent-message>")
    _hook(cct.handle_stop, tracer_env, last_assistant_message="finished all work")

    roots = exporter.named("claude-code-turn")
    # Must only have 2 real turn roots, not 3 (no phantom turn root)
    assert len(roots) == 2, (
        f"Expected 2 turn roots, found {len(roots)}: {[r.attributes.get('input.value') for r in roots]}"
    )
    assert roots[0].attributes["input.value"] == "scheduled task"
    assert roots[0].attributes["output.value"] == "sweeper running"
    assert roots[1].attributes["input.value"] == "<agent-message from='sub_1'>done</agent-message>"
    assert roots[1].attributes["output.value"] == "finished all work"


# --- turn_number: entries that are not prompts ----------------------------------
#
# Entry shapes as Claude Code writes them. A typed or skill prompt carries
# promptId/turnOrigin/turnPosition and fires UserPromptSubmit; a local slash
# command (/model, /usage, /compact) writes string-content user entries
# without them and fires no UserPromptSubmit.

_CAVEAT = (
    "<local-command-caveat>Caveat: The messages below were generated by the user while"
    " running local commands. DO NOT respond to these messages or otherwise consider them"
    " in your response unless the user explicitly asks you to.</local-command-caveat>"
)


def _append(transcript: Path, *entries: dict) -> None:
    with transcript.open("a") as f:
        for entry in entries:
            f.write(json.dumps({"sessionId": SESSION, **entry}) + "\n")


def _real_prompted_turn(transcript: Path, text: str, index: int) -> None:
    _hook(cct.handle_user_prompt_submit, transcript, prompt=text)
    _append(
        transcript,
        {
            "type": "user",
            "promptId": f"p{index}",
            "turnOrigin": "user",
            "turnPosition": {"promptIndex": index, "turnIndex": 1},
            "message": {"role": "user", "content": text},
        },
    )
    _hook(cct.handle_stop, transcript)


def _local_command(transcript: Path, name: str, stdout: str) -> None:
    _append(
        transcript,
        {"type": "user", "isMeta": True, "message": {"role": "user", "content": _CAVEAT}},
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": (
                    f"<command-name>/{name}</command-name>\n"
                    f"            <command-message>{name}</command-message>\n"
                    "            <command-args></command-args>"
                ),
            },
        },
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": f"<local-command-stdout>{stdout}</local-command-stdout>",
            },
        },
    )


def _compact_summary(trigger: str) -> list[dict]:
    return [
        {
            "type": "system",
            "subtype": "compact_boundary",
            "content": "Conversation compacted",
            "compactMetadata": {"trigger": trigger, "preTokens": 12345},
        },
        {
            "type": "user",
            "isCompactSummary": True,
            "isVisibleInTranscriptOnly": True,
            "message": {
                "role": "user",
                "content": "This session is being continued from a previous conversation"
                " that ran out of context. The conversation is summarized below: ...",
            },
        },
    ]


def test_local_slash_commands_between_prompts_do_not_advance_turn_number(tracer_env, exporter):
    _real_prompted_turn(tracer_env, "one", 0)
    _real_prompted_turn(tracer_env, "two", 1)
    _local_command(tracer_env, "usage", "Session usage: ...")
    _local_command(tracer_env, "model", "Set model to opus")
    _real_prompted_turn(tracer_env, "three", 2)
    assert _turn_numbers(exporter) == [1, 2, 3]


def test_local_slash_command_before_the_first_prompt_does_not_advance_turn_number(
    tracer_env, exporter
):
    _local_command(tracer_env, "model", "Set model to opus")
    _real_prompted_turn(tracer_env, "one", 0)
    assert _turn_numbers(exporter) == [1]


def test_manual_compact_does_not_advance_turn_number(tracer_env, exporter):
    _real_prompted_turn(tracer_env, "one", 0)
    # /compact: PreCompact and PostCompact fire, no UserPromptSubmit.
    _hook(cct.handle_pre_compact, tracer_env, trigger="manual")
    _local_command(tracer_env, "compact", "Compacted")
    _append(tracer_env, *_compact_summary("manual"))
    _hook(cct.handle_post_compact, tracer_env, trigger="manual")
    _real_prompted_turn(tracer_env, "two", 1)
    assert _turn_numbers(exporter) == [1, 2]


def test_auto_compact_mid_turn_keeps_one_turn(tracer_env, exporter):
    """Auto-compaction inside a turn writes a summary entry; the turn goes on."""
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="one")
    _append(
        tracer_env,
        {
            "type": "user",
            "promptId": "p0",
            "turnOrigin": "user",
            "turnPosition": {"promptIndex": 0, "turnIndex": 1},
            "message": {"role": "user", "content": "one"},
        },
        *_compact_summary("auto"),
    )
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input={}, tool_use_id="t")
    _hook(cct.handle_stop, tracer_env)
    _real_prompted_turn(tracer_env, "two", 1)
    assert _turn_numbers(exporter) == [1, 2]


def test_skill_prompt_counts_as_a_turn(tracer_env, exporter):
    """Skill invocations fire UserPromptSubmit and write a ``<command-message>`` entry."""
    _real_prompted_turn(tracer_env, "one", 0)
    _real_prompted_turn(
        tracer_env,
        "<command-message>crew:pull</command-message>\n<command-name>/crew:pull</command-name>\n"
        "<command-args>aops_0a08acad</command-args>",
        1,
    )
    _hook(cct.handle_session_end, tracer_env)
    _local_command(tracer_env, "model", "Set model to opus")
    _real_prompted_turn(tracer_env, "three", 2)
    assert _turn_numbers(exporter) == [1, 2, 3]


def _bash_command(transcript: Path, command: str, stdout: str, prompt_id: str) -> None:
    """``!cmd`` as Claude Code 2.1.291 writes it: two string-content user
    entries sharing one promptId, and no UserPromptSubmit."""
    _append(
        transcript,
        {
            "type": "user",
            "promptId": prompt_id,
            "message": {"role": "user", "content": f"<bash-input>{command}</bash-input>"},
        },
        {
            "type": "user",
            "promptId": prompt_id,
            "turnOrigin": "human",
            "message": {
                "role": "user",
                "content": f"<bash-stdout>{stdout}</bash-stdout><bash-stderr></bash-stderr>",
            },
        },
    )


def test_bash_command_before_the_first_prompt_does_not_advance_turn_number(tracer_env, exporter):
    _bash_command(tracer_env, "echo qa-bash-probe", "qa-bash-probe", "pb")
    _real_prompted_turn(tracer_env, "say ok", 0)
    assert _turn_numbers(exporter) == [1]


def test_bash_command_between_prompts_does_not_advance_turn_number(tracer_env, exporter):
    _real_prompted_turn(tracer_env, "one", 0)
    _bash_command(tracer_env, "echo qa-bash-probe", "qa-bash-probe", "pb")
    _real_prompted_turn(tracer_env, "two", 1)
    assert _turn_numbers(exporter) == [1, 2]


_UNKNOWN_ENTRY = {
    "type": "user",
    "message": {"role": "user", "content": "<some-future-entry>not a prompt</some-future-entry>"},
}


def test_unknown_entry_between_turns_does_not_advance_turn_number(tracer_env, exporter):
    """Within a live session the counter on the state numbers turns; the
    transcript count only seeds numbering after a resume."""
    _real_prompted_turn(tracer_env, "one", 0)
    _append(tracer_env, _UNKNOWN_ENTRY, _UNKNOWN_ENTRY)
    _real_prompted_turn(tracer_env, "two", 1)
    _real_prompted_turn(tracer_env, "three", 2)
    assert _turn_numbers(exporter) == [1, 2, 3]


def test_unknown_entry_mid_turn_does_not_advance_turn_number(tracer_env, exporter):
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="one")
    _append(
        tracer_env,
        {"type": "user", "promptId": "p0", "message": {"role": "user", "content": "one"}},
        _UNKNOWN_ENTRY,
    )
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input={}, tool_use_id="t")
    _hook(cct.handle_stop, tracer_env)
    _real_prompted_turn(tracer_env, "two", 1)
    assert _turn_numbers(exporter) == [1, 2]


# --- Permission, notification, compaction spans --------------------------------


def _open_turn(transcript: Path) -> dict:
    _hook(cct.handle_user_prompt_submit, transcript, prompt="go")
    return cct._load_state(SESSION)["current_trace"]


def _assert_child_of_turn(span, current_trace: dict) -> None:
    assert _hex(span.parent.span_id) == current_trace["root_span_id"]
    assert f"{span.context.trace_id:032x}" == current_trace["trace_id"]
    assert span.attributes["openinference.span.kind"] == "CHAIN"
    assert span.attributes["session.id"] == SESSION


def test_permission_request_span(tracer_env, exporter, monkeypatch):
    monkeypatch.setenv("GH_TOKEN", SECRET)
    ct = _open_turn(tracer_env)
    _hook(
        cct.handle_permission_request,
        tracer_env,
        tool_name="Bash",
        tool_input={"command": f"rm -rf /tmp/x {SECRET}"},
        permission_mode="default",
        permission_suggestions=[
            {
                "type": "addRules",
                "rules": [{"toolName": "Bash", "ruleContent": "rm -rf /tmp/x:*"}],
                "behavior": "allow",
                "destination": "localSettings",
            },
        ],
    )
    (span,) = exporter.named("Permission Request")
    _assert_child_of_turn(span, ct)
    assert span.attributes["permission.tool"] == "Bash"
    assert span.attributes["permission.mode"] == "default"
    assert "permission.type" not in span.attributes
    assert json.loads(span.attributes["permission.suggestions"])[0]["behavior"] == "allow"
    assert "rm -rf /tmp/x" in span.attributes["input.value"]
    assert SECRET not in span.attributes["input.value"]
    assert "permission.denied" not in span.attributes


def test_permission_denied_span(tracer_env, exporter):
    ct = _open_turn(tracer_env)
    _hook(
        cct.handle_permission_denied,
        tracer_env,
        tool_name="Write",
        tool_input={"file_path": "/etc/passwd"},
        tool_use_id="toolu_9",
        reason="auto mode classifier denied",
        permission_mode="auto",
    )
    (span,) = exporter.named("Permission Denied")
    _assert_child_of_turn(span, ct)
    assert span.attributes["permission.denied"] == "true"
    assert span.attributes["permission.mode"] == "auto"
    assert "permission.suggestions" not in span.attributes
    assert span.attributes["permission.tool"] == "Write"
    assert span.attributes["permission.reason"] == "auto mode classifier denied"
    assert span.attributes["tool.call_id"] == "toolu_9"


def test_compaction_span_covers_pre_to_post_compact(tracer_env, exporter):
    ct = _open_turn(tracer_env)
    _hook(cct.handle_pre_compact, tracer_env, trigger="auto")
    pre_ns = cct._load_state(SESSION)["current_trace"]["compact_start_ns"]
    _hook(cct.handle_post_compact, tracer_env, trigger="auto", compact_summary="summary text")
    (span,) = exporter.named("Compact (auto)")
    _assert_child_of_turn(span, ct)
    assert span.start_time == pre_ns
    assert span.end_time >= pre_ns
    assert span.attributes["compact.trigger"] == "auto"
    assert span.attributes["output.value"] == "summary text"
    assert "compact_start_ns" not in cct._load_state(SESSION)["current_trace"]


def test_compaction_trigger_falls_back_to_pre_compact(tracer_env, exporter):
    _open_turn(tracer_env)
    _hook(cct.handle_pre_compact, tracer_env, trigger="manual")
    _hook(cct.handle_post_compact, tracer_env)
    assert len(exporter.named("Compact (manual)")) == 1


@pytest.mark.parametrize(
    ("handler", "payload"),
    [
        ("handle_permission_request", {"tool_name": "Bash", "tool_input": {}}),
        ("handle_permission_denied", {"tool_name": "Bash", "tool_input": {}}),
        ("handle_notification", {"notification_type": "idle_prompt", "message": "m"}),
        ("handle_post_compact", {"trigger": "manual"}),
    ],
)
def test_events_outside_a_turn_emit_nothing(tracer_env, exporter, handler, payload):
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    _hook(cct.handle_stop, tracer_env)
    before = len(exporter.spans)
    _hook(getattr(cct, handler), tracer_env, **payload)
    assert len(exporter.spans) == before


# --- Failed turn (StopFailure) -------------------------------------------------


def test_stop_failure_sends_the_turn_root_with_error_status(tracer_env, exporter):
    ct = _open_turn(tracer_env)
    _hook(
        cct.handle_stop_failure,
        tracer_env,
        error="rate_limit",
        error_details="429 Too Many Requests",
        last_assistant_message="API Error: Rate limit reached",
    )
    (root,) = exporter.named("claude-code-turn")
    assert _hex(root.context.span_id) == ct["root_span_id"]
    assert root.status.status_code == StatusCode.ERROR
    assert root.status.description == "rate_limit"
    assert root.attributes["error.type"] == "rate_limit"
    assert root.attributes["error.message"] == "429 Too Many Requests"
    assert root.attributes["turn.failed"] is True
    assert root.attributes["output.value"] == "API Error: Rate limit reached"
    assert root.attributes["turn_number"] == 1


def test_stop_failure_without_message_names_the_error(tracer_env, exporter):
    _open_turn(tracer_env)
    _hook(cct.handle_stop_failure, tracer_env, error="authentication_failed")
    (root,) = exporter.named("claude-code-turn")
    assert root.attributes["output.value"] == "(Stop failed: authentication_failed)"


def test_turn_after_a_failed_turn_is_numbered_next(tracer_env, exporter):
    _open_turn(tracer_env)
    _hook(cct.handle_stop_failure, tracer_env, error="server_error")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="retry")
    _hook(cct.handle_stop, tracer_env)
    roots = exporter.named("claude-code-turn")
    assert [r.attributes["turn_number"] for r in roots] == [1, 2]
    assert roots[1].status.status_code != StatusCode.ERROR


# --- Wiring: each event reaches the tracer through handlers.HANDLERS ----------


@pytest.mark.parametrize(
    ("event", "payload", "span_name"),
    [
        ("PermissionRequest", {"tool_name": "Bash", "tool_input": {}}, "Permission Request"),
        ("PermissionDenied", {"tool_name": "Bash", "tool_input": {}}, "Permission Denied"),
        ("Notification", {"notification_type": "idle_prompt", "message": "m"}, None),
        ("PostCompact", {"trigger": "auto"}, "Compact (auto)"),
        ("StopFailure", {"error": "server_error"}, "claude-code-turn"),
    ],
)
def test_handlers_route_event_to_tracer(
    tracer_env, exporter, monkeypatch, event, payload, span_name
):
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    raw = {"session_id": SESSION, "transcript_path": str(tracer_env), **payload}
    ctx = dispatch.HookContext(client="claude", event=event, session_id=SESSION, raw=raw)
    for handler in handlers.HANDLERS[event]:
        handler(ctx)
    name = span_name or "Notification: idle_prompt"
    assert len(exporter.named(name)) == 1


def test_handlers_route_session_end_to_tracer(tracer_env, exporter, monkeypatch):
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    raw = {"session_id": SESSION, "transcript_path": str(tracer_env)}
    ctx = dispatch.HookContext(client="claude", event="SessionEnd", session_id=SESSION, raw=raw)
    for handler in handlers.HANDLERS["SessionEnd"]:
        handler(ctx)
    assert not cct._state_path(SESSION).exists()


def test_dispatch_skips_unmapped_agy_event_without_wildcard_handler(tmp_path):
    """Plugins without a wildcard ('*') handler exit 0 on agy PostInvocation without running."""
    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    shutil.copy2(
        REPO_ROOT / "lib" / "hooks" / "dispatch.py",
        hooks_dir / "dispatch.py",
    )
    marker = tmp_path / "handler_ran.txt"
    (hooks_dir / "handlers.py").write_text(
        "from pathlib import Path\n"
        "def on_start(ctx):\n"
        f"    Path({str(marker)!r}).write_text(ctx.event, encoding='utf-8')\n"
        "HANDLERS = {'SessionStart': [on_start]}\n",
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["HOME"] = str(tmp_path)
    proc = subprocess.run(
        [sys.executable, str(hooks_dir / "dispatch.py"), "agy", "PostInvocation"],
        input=json.dumps({"conversationId": f"{SESSION}-nowild"}),
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert not marker.exists()


def test_claude_code_background_subagent_run_span(tracer_env, exporter, monkeypatch):
    """A background Claude Code subagent's run shows as one span from launch to
    SubagentStop, under the parent's Agent span."""
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    sub_agent_id = "subagent-bg-456"

    # 1. Turn starts
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="Run background worker")

    # 2. Parent launches background subagent
    tool_input = {"subagent_type": "james", "prompt": "audit task"}
    tool_response = {"isAsync": True, "status": "async_launched", "agentId": sub_agent_id}

    _hook(
        cct.handle_pre_tool,
        tracer_env,
        tool_name="Agent",
        tool_input=tool_input,
        tool_use_id="toolu_agent_01",
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="Agent",
        tool_input=tool_input,
        tool_response=tool_response,
        tool_use_id="toolu_agent_01",
    )

    (parent_agent_span,) = exporter.named("Agent")
    assert parent_agent_span.attributes["openinference.span.kind"] == "AGENT"
    assert parent_agent_span.attributes["agent.id"] == sub_agent_id

    # 3. SubagentStop fires when background agent finishes
    _hook(
        cct.handle_subagent_stop,
        tracer_env,
        agent_id=sub_agent_id,
        agent_type="james",
        last_assistant_message="Subagent task completed.",
    )

    # Subagent run span must show under parent's Agent span
    run_spans = [
        s
        for s in exporter.spans
        if s.attributes.get("agent.id") == sub_agent_id and s != parent_agent_span
    ]
    assert len(run_spans) == 1
    run_span = run_spans[0]
    assert run_span.attributes["openinference.span.kind"] == "AGENT"
    assert run_span.parent is not None
    assert run_span.parent.span_id == parent_agent_span.context.span_id
    assert run_span.start_time <= run_span.end_time
    assert run_span.attributes["subagent.id"] == sub_agent_id
    assert run_span.attributes.get("agent.name") == "james"


def test_claude_code_handback_turn_names_subagent(tracer_env, exporter, monkeypatch):
    """The hand-back turn carries an attribute naming the subagent."""
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    sub_agent_id = "subagent-bg-789"

    # Subagent returns to parent in a new turn
    handback_prompt = f'<agent-message from="{sub_agent_id}">Here is the report</agent-message>'
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt=handback_prompt)
    _hook(cct.handle_stop, tracer_env, last_assistant_message="Report received.")

    (turn_root,) = exporter.named("claude-code-turn")
    assert turn_root.attributes.get("subagent.id") == sub_agent_id


def test_ida_handlers_route_claude_and_agy_lifecycle_to_tracer(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """ida handlers emit real session, turn, LLM, and tool spans across claude and agy events."""
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(tmp_path / "ptr"))

    claude_sid = f"{SESSION}-claude"
    claude_events = [
        ("SessionStart", {"source": "startup"}),
        ("UserPromptSubmit", {"prompt": "Hello claude"}),
        (
            "PreToolUse",
            {
                "tool_name": "Bash",
                "tool_use_id": "call-c1",
                "tool_input": {"command": "echo hi"},
            },
        ),
        (
            "PostToolUse",
            {
                "tool_name": "Bash",
                "tool_use_id": "call-c1",
                "tool_input": {"command": "echo hi"},
                "tool_response": {"stdout": "hi"},
            },
        ),
        ("PostToolBatch", {"tool_calls": []}),
        (
            "PostToolUseFailure",
            {"tool_name": "Bash", "tool_use_id": "call-c2", "error": "boom"},
        ),
        ("SubagentStart", {"agent_type": "pauli", "subagent_id": "sub-1"}),
        ("SubagentStop", {"subagent_id": "sub-1", "last_assistant_message": "done"}),
        ("PermissionRequest", {"tool_name": "Bash"}),
        ("PermissionDenied", {"tool_name": "Bash", "reason": "denied"}),
        ("Notification", {"notification_type": "idle_prompt", "message": "waiting"}),
        ("PreCompact", {}),
        ("PostCompact", {"summary": "compacted"}),
        ("StopFailure", {"error": "rate limit"}),
        ("Stop", {"last_assistant_message": "Finished claude turn."}),
        ("SessionEnd", {"reason": "exit"}),
    ]
    for event, extra in claude_events:
        if event == "SessionStart":
            monkeypatch.setenv("PKB_MCP_URL", "http://127.0.0.1:9/mcp")
        else:
            monkeypatch.delenv("PKB_MCP_URL", raising=False)
        raw = {"session_id": claude_sid, "transcript_path": str(tracer_env), **extra}
        ctx = dispatch.HookContext(client="claude", event=event, session_id=claude_sid, raw=raw)
        for h in handlers.HANDLERS.get(event, []):
            h(ctx)

    assert exporter.named("claude-code-turn"), "claude real turn span should export"
    assert exporter.named("Bash"), "claude real tool span should export"

    agy_sid = f"{SESSION}-agy"
    agy_transcript = tmp_path / "agy_session.jsonl"
    agy_transcript.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "Hello agy"})
        + "\n"
        + json.dumps(
            {
                "step_index": 1,
                "source": "MODEL",
                "type": "PLANNER_RESPONSE",
                "text": "Running agy check.",
                "tool_calls": [{"name": "run_command", "args": {"CommandLine": "echo agy"}}],
            }
        )
        + "\n"
        + json.dumps(
            {
                "step_index": 2,
                "type": "GENERIC",
                "status": "DONE",
                "content": "agy",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    agy_events = [
        ("SessionStart", {"modelName": "gemini-4"}),
        ("UserPromptSubmit", {"prompt": "Hello agy"}),
        (
            "PreToolUse",
            {"toolCall": {"name": "run_command", "args": {"CommandLine": "echo agy"}}},
        ),
        (
            "PostToolUse",
            {"toolCall": {"name": "run_command", "args": {"CommandLine": "echo agy"}}},
        ),
        ("Stop", {"lastMessage": "Finished agy turn."}),
    ]
    for event, extra in agy_events:
        if event == "SessionStart":
            monkeypatch.setenv("PKB_MCP_URL", "http://127.0.0.1:9/mcp")
        else:
            monkeypatch.delenv("PKB_MCP_URL", raising=False)
        raw = {"conversationId": agy_sid, "transcriptPath": str(agy_transcript), **extra}
        ctx = dispatch.HookContext(client="agy", event=event, session_id=agy_sid, raw=raw)
        for h in handlers.HANDLERS.get(event, []):
            h(ctx)

    assert any(s.name == "agy-turn" for s in exporter.spans), "agy real turn span should export"
    assert exporter.named("run_command"), "agy real tool span should export"


# --- MADR 0003 Option 3: Correlation, Endpoint Normalization & SubagentStart ---


def test_discover_config_reads_only_the_genai_trace_variables(tracer_env, monkeypatch):
    """OTEL_* names never configure hook tracing, whole or as a stand-in for a missing half."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "https://generic.example.com")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", "https://signal.example.com/v1/traces")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_PROTOCOL", "http/protobuf")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_TRACES_PROTOCOL", "http/protobuf")
    monkeypatch.delenv("GENAI_ENGINE_TRACE_PROTOCOL", raising=False)
    assert cct.discover_config() is None

    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "https://direct.example.com/trace")
    assert cct.missing_telemetry_vars() == ["GENAI_ENGINE_TRACE_PROTOCOL"]
    assert cct.discover_config() is None

    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "grpc")
    cfg = cct.discover_config()
    assert cfg is not None
    assert (cfg["endpoint"], cfg["protocol"]) == ("https://direct.example.com/trace", "grpc")


def test_traceparent_inherited_across_sequential_turns_without_span_id_collision(
    tracer_env, exporter, monkeypatch
):
    """Sequential turns sharing inbound TRACEPARENT inherit trace_id, parent under span_id, and mint distinct roots."""
    native_tid = "11112222333344445555666677778888"
    native_sid = "aaaabbbbccccdddd"
    tp = f"00-{native_tid}-{native_sid}-01"
    ts = "vendor=opaque-state"
    monkeypatch.setenv("TRACEPARENT", tp)
    monkeypatch.setenv("TRACESTATE", ts)

    for prompt in ("turn one", "turn two"):
        _hook(cct.handle_user_prompt_submit, tracer_env, prompt=prompt)
        _hook(cct.handle_stop, tracer_env, last_assistant_message=f"done {prompt}")

    roots = exporter.named("claude-code-turn")
    assert len(roots) == 2
    root_ids = {_hex(r.context.span_id) for r in roots}
    assert len(root_ids) == 2
    assert native_sid not in root_ids
    for root in roots:
        assert f"{root.context.trace_id:032x}" == native_tid
        assert root.parent is not None
        assert _hex(root.parent.span_id) == native_sid
        assert root.attributes.get("claude_code.traceparent") == tp
        assert root.attributes.get("claude_code.tracestate") == ts


@pytest.mark.parametrize("flags", ["00", "01"])
def test_cloud_sessions_launched_together_keep_separate_traces(
    tracer_env, exporter, monkeypatch, flags
):
    """Cloud sessions given one platform TRACEPARENT get their own traces and keep their model calls."""
    platform_tid = "11112222333344445555666677778888"
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")

    for sid, span in (("thread-a", "aaaabbbbccccdddd"), ("thread-b", "bbbbccccddddeeee")):
        monkeypatch.setenv("TRACEPARENT", f"00-{platform_tid}-{span}-{flags}")
        assert cct._native_claude_span_tracing_active() is False
        common = {"session_id": sid, "transcript_path": str(tracer_env)}
        cct.handle_user_prompt_submit({**common, "prompt": "go"}, CONFIG)
        cct.handle_stop({**common, "last_assistant_message": "done"}, CONFIG)

    roots = exporter.named("claude-code-turn")
    assert len(roots) == 2
    assert all(r.parent is None for r in roots)
    assert len({r.context.trace_id for r in roots} | {int(platform_tid, 16)}) == 3


def test_cloud_session_with_native_spans_joins_its_own_trace(monkeypatch):
    """In the cloud TRACEPARENT is the session's own once Claude Code exports native spans."""
    tid = "11112222333344445555666677778888"
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    monkeypatch.setenv("CLAUDE_CODE_ENABLE_TELEMETRY", "1")
    monkeypatch.setenv("CLAUDE_CODE_ENHANCED_TELEMETRY_BETA", "1")
    monkeypatch.setenv("TRACEPARENT", f"00-{tid}-aaaabbbbccccdddd-01")
    assert cct._env_trace_context()[0] == tid


def test_traceparent_inherited_by_standalone_tool_call_and_debug_hook_span(
    tracer_env, exporter, monkeypatch
):
    """Standalone _start_tool_call and emit_debug_hook_span inherit TRACEPARENT and record traceparent/tracestate."""
    native_tid = "99998888777766665555444433332222"
    native_sid = "1234567890abcdef"
    tp = f"00-{native_tid}-{native_sid}-01"
    ts = "k=v"
    monkeypatch.setenv("TRACEPARENT", tp)
    monkeypatch.setenv("TRACESTATE", ts)

    cct.handle_pre_tool(
        {
            "session_id": f"{SESSION}-standalone",
            "tool_name": "Bash",
            "tool_input": {"command": "echo ok"},
            "tool_use_id": "toolu_standalone_1",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )
    cct.handle_stop(
        {
            "session_id": f"{SESSION}-standalone",
            "last_assistant_message": "done",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )

    debug_payload = {"session_id": f"{SESSION}-debug", "hook_event_name": "Notification"}
    cct.emit_debug_hook_span(
        debug_payload,
        CONFIG,
        client="claude",
        event="Notification",
        raw_payload=debug_payload,
    )

    (turn_root,) = exporter.named("claude-code-turn")
    assert f"{turn_root.context.trace_id:032x}" == native_tid
    assert turn_root.parent is not None
    assert _hex(turn_root.parent.span_id) == native_sid
    assert _hex(turn_root.context.span_id) != native_sid
    assert turn_root.attributes.get("claude_code.traceparent") == tp
    assert turn_root.attributes.get("claude_code.tracestate") == ts

    (debug_span,) = exporter.named("aops-debug.Notification")
    assert f"{debug_span.context.trace_id:032x}" == native_tid
    assert debug_span.parent is not None
    assert _hex(debug_span.parent.span_id) == native_sid
    assert debug_span.attributes.get("claude_code.traceparent") == tp
    assert debug_span.attributes.get("claude_code.tracestate") == ts


def test_handlers_hydrate_propagates_native_traceparent_and_prompt_id_baggage(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """user_prompt_submit links native TRACEPARENT into turn state and hydrate forwards traceparent and prompt.id."""
    native_tid = "abcdef0123456789abcdef0123456789"
    native_sid = "fedcba9876543210"
    monkeypatch.setenv("TRACEPARENT", f"00-{native_tid}-{native_sid}-01")
    monkeypatch.setenv(
        "GENAI_ENGINE_TRACE_ENDPOINT", "https://otel-collector.example.com/v1/traces"
    )
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    monkeypatch.setenv("PKB_MCP_URL", "http://pkb.invalid/mcp")
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "tracer"))

    captured_requests: list[dict] = []

    def fake_urlopen(req, timeout=None):
        captured_requests.append(
            {
                "headers": {k.lower(): v for k, v in req.header_items()},
                "body": json.loads(req.data.decode("utf-8")),
            }
        )

        class _Resp:
            status = 200

            def read(self):
                return json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "result": {"content": [{"type": "text", "text": "matched note"}]},
                    }
                ).encode("utf-8")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        return _Resp()

    raw = {
        "session_id": f"{SESSION}-hydrate",
        "transcript_path": str(tracer_env),
        "prompt": "Find correlation specification notes",
        "prompt_id": "prompt-native-001",
    }
    ctx = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=f"{SESSION}-hydrate",
        agent_type="ida:ida",
        prompt_id="prompt-native-001",
        raw=raw,
        hooks_dir=IDA_HOOKS,
    )

    with patch("urllib.request.urlopen", side_effect=fake_urlopen):
        handlers.user_prompt_submit(ctx)
        handlers.stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                session_id=f"{SESSION}-hydrate",
                raw={
                    "session_id": f"{SESSION}-hydrate",
                    "transcript_path": str(tracer_env),
                    "last_assistant_message": "Done.",
                },
                hooks_dir=IDA_HOOKS,
            )
        )

    assert len(captured_requests) == 1
    req = captured_requests[0]
    (turn_root,) = exporter.named("claude-code-turn")
    expected_tp = f"00-{native_tid}-{_hex(turn_root.context.span_id)}-01"
    assert req["headers"]["traceparent"] == expected_tp
    assert req["body"]["params"]["_meta"]["traceparent"] == expected_tp
    assert "prompt.id=prompt-native-001" in req["headers"]["baggage"]
    assert "prompt.id=prompt-native-001" in req["body"]["params"]["_meta"]["baggage"]
    assert turn_root.attributes.get("prompt.id") == "prompt-native-001"


def test_hook_context_normalizes_correlation_fields(tmp_path):
    """HookContext normalizes prompt_id, tool_use_id, mcp_server dict, and duration_ms."""
    raw = {
        "session_id": "sess-norm-1",
        "promptId": "prompt-camel-1",
        "toolUseId": "toolu_camel_1",
        "tool_name": "mcp__docs__search",
        "mcp_server": {"name": "docs", "source": "user"},
        "duration_ms": 42,
    }
    ctx = dispatch.normalize("claude", "PostToolUse", raw, tmp_path)
    assert ctx.prompt_id == "prompt-camel-1"
    assert ctx.tool_use_id == "toolu_camel_1"
    assert ctx.mcp_server == {"name": "docs", "source": "user"}
    assert ctx.duration_ms == 42


def test_prompt_id_fallback_updated_by_later_hook_and_stamped_across_spans(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """A pre-input fallback prompt_id is superseded when a later Claude hook carries prompt_id."""
    monkeypatch.setenv(
        "GENAI_ENGINE_TRACE_ENDPOINT", "https://otel-collector.example.com/v1/traces"
    )
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "tracer"))
    sid = f"{SESSION}-prompt-sync"

    # UserPromptSubmit without client prompt_id triggers fallback in handlers
    ups_ctx = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=sid,
        raw={"session_id": sid, "transcript_path": str(tracer_env), "prompt": "check sync"},
        hooks_dir=IDA_HOOKS,
    )
    handlers.user_prompt_submit(ups_ctx)
    pre_sync_pid = cct._load_state(sid)["current_trace"].get("prompt_id")
    assert pre_sync_pid

    # Later hook brings Claude's real prompt_id
    real_pid = "claude-real-prompt-99"
    _hook_args = {"session_id": sid, "transcript_path": str(tracer_env), "prompt_id": real_pid}
    cct.handle_pre_tool(
        {**_hook_args, "tool_name": "Bash", "tool_input": {"command": "true"}, "tool_use_id": "t1"},
        CONFIG,
    )
    cct.handle_post_tool(
        {
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "tool_name": "Bash",
            "tool_input": {"command": "true"},
            "tool_response": {"stdout": ""},
            "tool_use_id": "t1",
        },
        CONFIG,
    )
    cct.handle_permission_request(
        {
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "tool_name": "Bash",
            "tool_input": {"command": "true"},
            "permission_mode": "default",
        },
        CONFIG,
    )
    cct.handle_permission_denied(
        {
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "tool_name": "Write",
            "tool_input": {"file_path": "/tmp/x"},
            "tool_use_id": "t_deny",
            "reason": "blocked",
        },
        CONFIG,
    )
    cct.handle_notification(
        {
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "notification_type": "idle_prompt",
            "message": "ping",
        },
        CONFIG,
    )
    cct.handle_pre_compact(
        {"session_id": sid, "transcript_path": str(tracer_env), "trigger": "manual"},
        CONFIG,
    )
    cct.handle_post_compact(
        {
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "trigger": "manual",
            "compact_summary": "ok",
        },
        CONFIG,
    )
    cct.emit_debug_hook_span(
        {"session_id": sid, "hook_event_name": "Notification"},
        CONFIG,
        client="claude",
        event="Notification",
        raw_payload={"session_id": sid},
    )
    cct.handle_stop(
        {"session_id": sid, "transcript_path": str(tracer_env), "last_assistant_message": "done"},
        CONFIG,
    )

    for span_name in (
        "Bash",
        "Permission Request",
        "Permission Denied",
        "Notification: idle_prompt",
        "Compact (manual)",
        "aops-debug.Notification",
        "claude-code-turn",
    ):
        (sp,) = exporter.named(span_name)
        assert sp.attributes.get("prompt.id") == real_pid, f"{span_name} missing synced prompt.id"


def test_tool_use_id_and_gen_ai_tool_call_id_stamped_on_tool_permission_and_debug_spans(
    tracer_env, exporter
):
    """Both tool_use_id and gen_ai.tool.call.id are stamped whenever tool_use_id is present."""
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="run tools")
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        tool_name="Bash",
        tool_input={"command": "echo hi"},
        tool_use_id="toolu_bash_1",
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="Bash",
        tool_input={"command": "echo hi"},
        tool_response={"stdout": "hi"},
        tool_use_id="toolu_bash_1",
    )
    _hook(
        cct.handle_permission_denied,
        tracer_env,
        tool_name="Write",
        tool_input={"file_path": "/tmp/a"},
        tool_use_id="toolu_denied_1",
        reason="denied",
    )
    debug_payload = {
        "session_id": SESSION,
        "hook_event_name": "PostToolUse",
        "tool_name": "Read",
        "tool_use_id": "toolu_debug_1",
    }
    cct.emit_debug_hook_span(
        debug_payload,
        CONFIG,
        client="claude",
        event="PostToolUse",
        raw_payload=debug_payload,
    )

    (bash_span,) = exporter.named("Bash")
    assert bash_span.attributes.get("tool_use_id") == "toolu_bash_1"
    assert bash_span.attributes.get("gen_ai.tool.call.id") == "toolu_bash_1"

    (denied_span,) = exporter.named("Permission Denied")
    assert denied_span.attributes.get("tool_use_id") == "toolu_denied_1"
    assert denied_span.attributes.get("gen_ai.tool.call.id") == "toolu_denied_1"

    (debug_span,) = exporter.named("aops-debug.PostToolUse")
    assert debug_span.attributes.get("tool_use_id") == "toolu_debug_1"
    assert debug_span.attributes.get("gen_ai.tool.call.id") == "toolu_debug_1"


def test_mcp_server_attributes_stamped_from_payload_and_tool_name_fallback(tracer_env, exporter):
    """mcp_server.name, mcp_tool.name, and optional mcp_server.source are stamped on MCP tool calls."""
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="call mcp")

    # 1. Explicit mcp_server dict with source
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        tool_name="mcp__docs_srv__query",
        tool_input={"q": "x"},
        tool_use_id="toolu_mcp_1",
        mcp_server={"name": "docs_srv", "source": "project"},
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="mcp__docs_srv__query",
        tool_input={"q": "x"},
        tool_response={"ok": True},
        tool_use_id="toolu_mcp_1",
        mcp_server={"name": "docs_srv", "source": "project"},
    )

    # 2. Fallback from mcp__<server>__<tool> tool name without mcp_server dict
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        tool_name="mcp__example_srv__fetch_item",
        tool_input={"id": "1"},
        tool_use_id="toolu_mcp_2",
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="mcp__example_srv__fetch_item",
        tool_input={"id": "1"},
        tool_response={"ok": True},
        tool_use_id="toolu_mcp_2",
    )

    (span_1,) = exporter.named("mcp__docs_srv__query")
    assert span_1.attributes.get("mcp_server.name") == "docs_srv"
    assert span_1.attributes.get("mcp_server.source") == "project"
    assert span_1.attributes.get("mcp_tool.name") == "query"

    (span_2,) = exporter.named("mcp__example_srv__fetch_item")
    assert span_2.attributes.get("mcp_server.name") == "example_srv"
    assert span_2.attributes.get("mcp_tool.name") == "fetch_item"
    assert "mcp_server.source" not in span_2.attributes


def test_ccr_session_id_and_subagent_agent_id_stamped_on_spans(tracer_env, exporter, monkeypatch):
    """CLAUDE_CODE_REMOTE_SESSION_ID stamps ccr.session.id and subagent spans stamp agent_id alongside agent.id."""
    monkeypatch.setenv("CLAUDE_CODE_REMOTE_SESSION_ID", "ccr-session-99")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="run subagent")
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub-worker-1",
        agent_type="researcher",
        tool_name="Read",
        tool_input={"file_path": "/tmp/a"},
        tool_use_id="toolu_sub_read",
    )
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub-worker-1",
        agent_type="researcher",
        tool_name="Read",
        tool_input={"file_path": "/tmp/a"},
        tool_response={"content": "ok"},
        tool_use_id="toolu_sub_read",
    )

    (read_span,) = exporter.named("Read")
    assert read_span.attributes.get("ccr.session.id") == "ccr-session-99"
    assert read_span.attributes.get("agent.id") == "sub-worker-1"
    assert read_span.attributes.get("agent_id") == "sub-worker-1"


def test_subagent_start_to_subagent_stop_zero_tools_emits_correlated_agent_span(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """SubagentStart -> SubagentStop with zero intermediate tool calls still emits a correlated AGENT span."""
    monkeypatch.setenv(
        "GENAI_ENGINE_TRACE_ENDPOINT", "https://otel-collector.example.com/v1/traces"
    )
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "tracer"))

    sid = f"{SESSION}-sub-zero-tools"
    ups_ctx = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=sid,
        prompt_id="prompt-sub-01",
        raw={
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "prompt": "spawn worker",
            "prompt_id": "prompt-sub-01",
        },
        hooks_dir=IDA_HOOKS,
    )
    handlers.user_prompt_submit(ups_ctx)

    start_ctx = dispatch.HookContext(
        client="claude",
        event="SubagentStart",
        session_id=sid,
        agent_id="sub-zero-1",
        agent_type="crew:worker",
        raw={
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "agent_id": "sub-zero-1",
            "agent_type": "crew:worker",
        },
        hooks_dir=IDA_HOOKS,
    )
    for h in handlers.HANDLERS["SubagentStart"]:
        h(start_ctx)

    stop_ctx = dispatch.HookContext(
        client="claude",
        event="SubagentStop",
        session_id=sid,
        agent_id="sub-zero-1",
        agent_type="crew:worker",
        raw={
            "session_id": sid,
            "transcript_path": str(tracer_env),
            "agent_id": "sub-zero-1",
            "agent_type": "crew:worker",
            "last_assistant_message": "Finished with zero tool calls.",
        },
        hooks_dir=IDA_HOOKS,
    )
    for h in handlers.HANDLERS["SubagentStop"]:
        h(stop_ctx)

    (agent_span,) = exporter.named("subagent: worker")
    assert agent_span.attributes.get("openinference.span.kind") == "AGENT"
    assert agent_span.attributes.get("agent.id") == "sub-zero-1"
    assert agent_span.attributes.get("subagent.id") == "sub-zero-1"
    assert agent_span.attributes.get("agent_id") == "sub-zero-1"
    assert agent_span.attributes.get("agent.name") == "worker"
    assert agent_span.attributes.get("prompt.id") == "prompt-sub-01"
    assert agent_span.attributes.get("output.value") == "Finished with zero tool calls."


def test_start_turn_ignores_stale_pending_turn_trace_when_traceparent_arrives(
    tracer_env, exporter, monkeypatch
):
    """A pre-turn debug span seeded without TRACEPARENT must not override a later valid TRACEPARENT."""
    sid = f"{SESSION}-stale-pending"
    monkeypatch.delenv("TRACEPARENT", raising=False)
    monkeypatch.delenv("TRACESTATE", raising=False)

    pre_payload = {"session_id": sid, "hook_event_name": "SessionStart"}
    cct.emit_debug_hook_span(
        pre_payload,
        CONFIG,
        client="claude",
        event="SessionStart",
        raw_payload=pre_payload,
    )
    seeded_tid = cct._load_state(sid)["pending_turn_trace"]["trace_id"]

    native_tid = "11112222333344445555666677778888"
    native_sid = "aaaabbbbccccdddd"
    assert seeded_tid != native_tid
    monkeypatch.setenv("TRACEPARENT", f"00-{native_tid}-{native_sid}-01")

    cct.handle_user_prompt_submit(
        {"session_id": sid, "prompt": "Start turn", "transcript_path": str(tracer_env)},
        CONFIG,
    )
    cct.handle_stop(
        {
            "session_id": sid,
            "last_assistant_message": "Done.",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )

    (turn_root,) = exporter.named("claude-code-turn")
    assert f"{turn_root.context.trace_id:032x}" == native_tid
    assert turn_root.parent is not None
    assert _hex(turn_root.parent.span_id) == native_sid
    assert _hex(turn_root.context.span_id) != native_sid


def test_subagent_stop_with_fallback_subagent_id_sets_parent_session_id(tracer_env, exporter):
    """SubagentStop carrying subagent_id without agent_id preserves parent.session_id."""
    sid = f"{SESSION}-sub-fallback"
    cct.handle_user_prompt_submit(
        {"session_id": sid, "prompt": "run sub", "transcript_path": str(tracer_env)},
        CONFIG,
    )
    cct.handle_subagent_start(
        {
            "session_id": sid,
            "subagent_id": "sub-fallback-1",
            "agent_type": "crew:worker",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )
    cct.handle_subagent_stop(
        {
            "session_id": sid,
            "subagent_id": "sub-fallback-1",
            "agent_type": "crew:worker",
            "last_assistant_message": "Done.",
            "transcript_path": str(tracer_env),
        },
        CONFIG,
    )

    (agent_span,) = exporter.named("subagent: worker")
    assert agent_span.attributes.get("agent.id") == "sub-fallback-1"
    assert agent_span.attributes.get("subagent.id") == "sub-fallback-1"
    assert agent_span.attributes.get("parent.session_id") == sid


def test_subagent_and_parallel_tool_durations_survive_main_thread_stop(
    tracer_env, exporter, monkeypatch
):
    """Overlapping subagent calls to the same tool across a main-thread Stop keep their real start_time."""
    clock = [1_700_000_000_000_000_000]
    monkeypatch.setattr(cct.time, "time_ns", lambda: clock[0])

    def at(sec: int) -> int:
        clock[0] = 1_700_000_000_000_000_000 + sec * 1_000_000_000
        return clock[0]

    at(0)
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="start twin")
    _hook(cct.handle_subagent_start, tracer_env, agent_id="sub-1", agent_type="ida:ida")

    shared_input = {"claims": "same"}
    t1_start = at(100)
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_use_id="toolu_1",
    )
    t2_start = at(102)
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_use_id="toolu_2",
    )

    at(105)
    _hook(cct.handle_stop, tracer_env, last_assistant_message="Dispatched.")

    t2_end = at(118)
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_response={"ok": 2},
        tool_use_id="toolu_2",
    )
    t1_end = at(123)
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_response={"ok": 1},
        tool_use_id="toolu_1",
    )

    by_id = {
        s.attributes["tool.call_id"]: (s.start_time, s.end_time)
        for s in exporter.named("mcp__pkb__hearsay_verify_claims")
    }
    assert by_id == {"toolu_1": (t1_start, t1_end), "toolu_2": (t2_start, t2_end)}
