"""Tool spans are redacted and capped, turn numbers carry across a session's
turns, and permission, notification, compaction and failed-turn events reach
Phoenix as spans under the turn they happened in.

The hooks are driven the way Claude Code drives them: one call per hook
event, a fresh state load each time, exports captured by a collecting
exporter in place of OTLP.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult
from opentelemetry.trace import StatusCode

REPO_ROOT = Path(__file__).resolve().parent.parent
LIB_HOOKS = REPO_ROOT / "lib" / "hooks"
CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
# Appended, never inserted at the front: crew's handlers.py must not shadow
# the ida handlers.py other test modules import under the bare name. The
# directory is needed on the path so crew's handlers can import agy_tracer.
if str(CREW_HOOKS) not in sys.path:
    sys.path.append(str(CREW_HOOKS))

import claude_code_tracer as cct
import dispatch

# crew wires every hook event to the shared tracer.
_handlers_spec = importlib.util.spec_from_file_location(
    "tracer_events_crew_handlers", CREW_HOOKS / "handlers.py"
)
assert _handlers_spec is not None and _handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(_handlers_spec)
sys.modules["tracer_events_crew_handlers"] = handlers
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
    monkeypatch.delenv("AOPS_SESSION_ID", raising=False)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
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
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    raw = {"session_id": SESSION, "transcript_path": str(tracer_env), **payload}
    ctx = dispatch.HookContext(client="claude", event=event, session_id=SESSION, raw=raw)
    for handler in handlers.HANDLERS[event]:
        handler(ctx)
    name = span_name or "Notification: idle_prompt"
    assert len(exporter.named(name)) == 1


def test_handlers_route_session_end_to_tracer(tracer_env, exporter, monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    raw = {"session_id": SESSION, "transcript_path": str(tracer_env)}
    ctx = dispatch.HookContext(client="claude", event="SessionEnd", session_id=SESSION, raw=raw)
    for handler in handlers.HANDLERS["SessionEnd"]:
        handler(ctx)
    assert not cct._state_path(SESSION).exists()


def _load_aops_debug_handlers():
    import importlib.util

    debug_handlers_path = REPO_ROOT / "plugins" / "aops-debug" / "hooks" / "handlers.py"
    spec = importlib.util.spec_from_file_location("aops_debug_handlers", debug_handlers_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_aops_debug_emits_full_payload_in_input_value_without_raw_payload_duplication(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """aops-debug hooks send full untruncated payloads (secret-redacted) in input.value to OTel,
    do not duplicate into hook.raw_payload, and thread pre-turn, mid-turn, and post-turn debug spans
    into the turn's trace_id and root_span_id."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    monkeypatch.setenv("GH_TOKEN", SECRET)
    monkeypatch.setattr(cct, "_MAX_ATTR_BYTES", 64)
    monkeypatch.setenv("TMPDIR", str(tmp_path))

    debug_handlers = _load_aops_debug_handlers()
    large_blob = "A" * 500 + f" secret={SECRET} " + "B" * 500

    # 1. Pre-turn SessionStart fires in aops-debug before ida's UserPromptSubmit opens current_trace
    start_raw = {"session_id": SESSION, "transcript_path": str(tracer_env), "extra": large_blob}
    debug_handlers.dump_payload(
        dispatch.HookContext(
            client="claude", event="SessionStart", session_id=SESSION, raw=start_raw
        )
    )

    # 2. Turn opens in ida's tracer
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="hello")

    # 3. Mid-turn PreToolUse fires in aops-debug
    pre_raw = {
        "session_id": SESSION,
        "transcript_path": str(tracer_env),
        "tool_name": "Bash",
        "tool_use_id": "call-1",
        "payload": large_blob,
        "tool_input": {"description": "Run shell check", "command": large_blob},
    }
    debug_handlers.dump_payload(
        dispatch.HookContext(client="claude", event="PreToolUse", session_id=SESSION, raw=pre_raw)
    )

    # 4. Turn closes in ida's tracer, then aops-debug's Stop handler runs after current_trace was popped
    _hook(cct.handle_stop, tracer_env, last_assistant_message="done")
    stop_raw = {"session_id": SESSION, "transcript_path": str(tracer_env), "tail": large_blob}
    debug_handlers.dump_payload(
        dispatch.HookContext(client="claude", event="Stop", session_id=SESSION, raw=stop_raw)
    )

    (turn_root,) = exporter.named("claude-code-turn")
    (dbg_start,) = exporter.named("aops-debug.SessionStart")
    (dbg_pre,) = exporter.named("aops-debug.PreToolUse")
    (dbg_stop,) = exporter.named("aops-debug.Stop")

    for dbg_span in (dbg_start, dbg_pre, dbg_stop):
        assert dbg_span.context.trace_id == turn_root.context.trace_id
        assert dbg_span.parent is not None
        assert dbg_span.parent.span_id == turn_root.context.span_id
        assert dbg_span.attributes["session.id"] == SESSION
        assert dbg_span.attributes["hook.plugin"] == "aops-debug"
        assert "description" in dbg_span.attributes
        # Stops duplicating into hook.raw_payload
        assert "hook.raw_payload" not in dbg_span.attributes
        # Preserves full text in input.value, untruncated despite _MAX_ATTR_BYTES=64
        assert dbg_span.attributes["input.mime_type"] == "application/json"
        input_val = dbg_span.attributes["input.value"]
        assert SECRET not in input_val
        assert "<REDACTED_SECRET>" in input_val
        assert "...[truncated]" not in input_val
        assert "A" * 500 in input_val
        assert "B" * 500 in input_val

    assert dbg_pre.attributes.get("tool.name") == "Bash"
    assert dbg_pre.attributes.get("tool.type") == "Bash"
    assert dbg_pre.attributes.get("description") == "Run shell check"


def test_aops_debug_subagent_session_id_threading(tracer_env, exporter, monkeypatch):
    """When $AOPS_SESSION_ID is set (subagent spawned under root session), aops-debug stamps
    session.id = root session id and subagent.id = subagent payload session id."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    monkeypatch.setenv("AOPS_SESSION_ID", "root-session-uuid")
    sub_session = "subagent-session-uuid"

    debug_handlers = _load_aops_debug_handlers()
    raw = {"session_id": sub_session, "hook_event_name": "PreToolUse", "tool_name": "Read"}
    debug_handlers.dump_payload(
        dispatch.HookContext(client="claude", event="PreToolUse", session_id="", raw=raw)
    )

    (dbg_span,) = exporter.named("aops-debug.PreToolUse")
    assert dbg_span.attributes["session.id"] == "root-session-uuid"
    assert dbg_span.attributes["subagent.id"] == sub_session
    assert dbg_span.attributes["parent.session_id"] == "root-session-uuid"


@pytest.mark.parametrize(
    "event,raw_extra",
    [
        ("SessionStart", {"source": "startup", "substantive_payload": "SUBSTANTIVE_SESSION_START"}),
        ("Setup", {"setup_notes": "SUBSTANTIVE_SETUP_DATA"}),
        ("UserPromptSubmit", {"prompt": "SUBSTANTIVE_USER_PROMPT"}),
        ("UserPromptExpansion", {"prompt": "SUBSTANTIVE_EXPANDED_PROMPT"}),
        (
            "PreToolUse",
            {
                "tool_name": "Bash",
                "tool_use_id": "call-pre-1",
                "tool_input": {
                    "command": "echo SUBSTANTIVE_TOOL_INPUT",
                    "description": "Run shell check",
                },
            },
        ),
        (
            "PermissionRequest",
            {
                "tool_name": "Bash",
                "tool_use_id": "call-perm-1",
                "tool_input": {"command": "rm -rf SUBSTANTIVE"},
            },
        ),
        (
            "PermissionDenied",
            {
                "tool_name": "Bash",
                "tool_use_id": "call-denied-1",
                "reason": "SUBSTANTIVE_DENIAL_REASON",
            },
        ),
        (
            "PostToolUse",
            {
                "tool_name": "FileRead",
                "tool_use_id": "call-post-1",
                "tool_input": {"file_path": "/secret/path"},
                "tool_response": "SUBSTANTIVE_FILE_CONTENTS_XYZ",
            },
        ),
        (
            "PostToolUseFailure",
            {
                "tool_name": "FileRead",
                "tool_use_id": "call-post-fail-1",
                "error": "SUBSTANTIVE_FAILURE_STACK_TRACE",
            },
        ),
        (
            "PostToolBatch",
            {
                "tool_calls": [
                    {"tool_name": "Bash", "tool_input": {"command": "SUBSTANTIVE_BATCH_CMD"}},
                ]
            },
        ),
        ("Notification", {"message": "SUBSTANTIVE_NOTIFICATION_MSG", "title": "Build Failed"}),
        ("MessageDisplay", {"content": "SUBSTANTIVE_DISPLAY_CONTENT"}),
        (
            "SubagentStart",
            {"agent_type": "pauli", "subagent_id": "sub-1", "brief": "SUBSTANTIVE_BRIEF"},
        ),
        ("SubagentStop", {"subagent_id": "sub-1", "result": "SUBSTANTIVE_SUBAGENT_RESULT"}),
        ("TaskCreated", {"task": {"title": "Test task", "body": "SUBSTANTIVE_TASK_BODY"}}),
        ("TaskCompleted", {"task_id": "task-1", "notes": "SUBSTANTIVE_COMPLETION_NOTES"}),
        ("Stop", {"last_assistant_message": "SUBSTANTIVE_FINAL_REPLY"}),
        ("StopFailure", {"error": "SUBSTANTIVE_STOP_ERROR"}),
        ("TeammateIdle", {"teammate": "bob", "reason": "SUBSTANTIVE_IDLE_REASON"}),
        ("InstructionsLoaded", {"instructions": "SUBSTANTIVE_INSTRUCTIONS_BODY"}),
        ("ConfigChange", {"diff": "SUBSTANTIVE_CONFIG_DIFF"}),
        ("CwdChanged", {"new_cwd": "/substantive/new/cwd"}),
        ("DirectoryAdded", {"directory": "/substantive/added/dir"}),
        ("FileChanged", {"file_path": "/substantive/path.py", "diff": "SUBSTANTIVE_FILE_DIFF"}),
        ("WorktreeCreate", {"branch": "feat/substantive", "path": "/substantive/wt"}),
        ("WorktreeRemove", {"path": "/substantive/wt"}),
        ("PreCompact", {"raw_transcript": "SUBSTANTIVE_COMPACT_TRANSCRIPT"}),
        ("PostCompact", {"summary": "SUBSTANTIVE_COMPACT_SUMMARY"}),
        ("Elicitation", {"prompt": "SUBSTANTIVE_ELICITATION_PROMPT"}),
        ("ElicitationResult", {"response": "SUBSTANTIVE_ELICITATION_RESPONSE"}),
        ("PreModelSwitch", {"from_model": "sonnet", "to_model": "substantive-opus"}),
        ("PostModelSwitch", {"model": "substantive-opus", "reason": "SUBSTANTIVE_MODEL_SWITCH"}),
        ("SessionEnd", {"reason": "SUBSTANTIVE_END_REASON"}),
    ],
)
def test_aops_debug_claude_events_carry_full_payload_without_raw_payload_duplication(
    tracer_env, exporter, monkeypatch, event, raw_extra
):
    """Every Claude Code hook event handled by aops-debug emits a span with identifying
    metadata and full payload in input.value, without duplicating into hook.raw_payload."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")

    debug_handlers = _load_aops_debug_handlers()
    raw = {
        "session_id": SESSION,
        "transcript_path": str(tracer_env),
        "hook_event_name": event,
        **raw_extra,
    }

    debug_handlers.dump_payload(
        dispatch.HookContext(client="claude", event=event, session_id=SESSION, raw=raw)
    )

    spans = [s for s in exporter.spans if s.name == f"aops-debug.{event}"]
    assert len(spans) == 1
    span = spans[0]

    # No hook.raw_payload attribute
    assert "hook.raw_payload" not in span.attributes

    # Full payload JSON preserved in input.value
    assert span.attributes.get("input.mime_type") == "application/json"
    assert "input.value" in span.attributes
    assert "substantive" in span.attributes["input.value"].lower()

    # Identifying metadata (event, description, tool type, session)
    assert span.attributes["hook.plugin"] == "aops-debug"
    assert span.attributes["hook.client"] == "claude"
    assert span.attributes["hook.event"] == event
    assert span.attributes["session.id"] == SESSION
    assert "description" in span.attributes
    assert span.attributes["description"]

    if "tool_name" in raw_extra:
        assert span.attributes.get("tool.name") == raw_extra["tool_name"]
        assert span.attributes.get("tool.type") == raw_extra["tool_name"]


@pytest.mark.parametrize(
    "event,raw_extra",
    [
        ("SessionStart", {"modelName": "gemini-4", "substantive_payload": "SUBSTANTIVE_AGY_START"}),
        ("PreInvocation", {"modelName": "gemini-4", "prompt": "SUBSTANTIVE_AGY_PROMPT"}),
        (
            "PreToolUse",
            {
                "toolCall": {
                    "name": "invoke_subagent",
                    "args": {
                        "toolAction": "Dispatching reviewer",
                        "toolSummary": "Dispatch rbg",
                        "Subagents": [{"Prompt": "SUBSTANTIVE_PROMPT_AGENT"}],
                    },
                }
            },
        ),
        (
            "PostToolUse",
            {
                "toolCall": {
                    "name": "invoke_subagent",
                    "args": {"toolAction": "Dispatching reviewer"},
                },
                "error": "SUBSTANTIVE_AGY_ERROR",
            },
        ),
        (
            "PostInvocation",
            {"modelName": "gemini-4", "response": "SUBSTANTIVE_AGY_POST_INVOCATION"},
        ),
        ("Stop", {"lastMessage": "SUBSTANTIVE_AGY_STOP_MSG"}),
    ],
)
def test_aops_debug_agy_events_carry_full_payload_without_raw_payload_duplication(
    tracer_env, exporter, monkeypatch, event, raw_extra
):
    """Every agy hook event handled by aops-debug emits a span with identifying
    metadata and full payload in input.value, without duplicating into hook.raw_payload."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")

    debug_handlers = _load_aops_debug_handlers()
    raw = {
        "conversationId": SESSION,
        "transcriptPath": str(tracer_env),
        **raw_extra,
    }

    debug_handlers.dump_payload(
        dispatch.HookContext(client="agy", event=event, session_id=SESSION, raw=raw)
    )

    spans = [s for s in exporter.spans if s.name == f"aops-debug.{event}"]
    assert len(spans) == 1
    span = spans[0]

    # No hook.raw_payload attribute
    assert "hook.raw_payload" not in span.attributes

    # Full payload JSON preserved in input.value
    assert span.attributes.get("input.mime_type") == "application/json"
    assert "input.value" in span.attributes
    assert "substantive" in span.attributes["input.value"].lower()

    # Identifying metadata (event, description, tool type, session)
    assert span.attributes["hook.plugin"] == "aops-debug"
    assert span.attributes["hook.client"] == "agy"
    assert span.attributes["hook.event"] == event
    assert span.attributes["session.id"] == SESSION
    assert "description" in span.attributes
    assert span.attributes["description"]

    if "toolCall" in raw_extra:
        expected_tool = raw_extra["toolCall"]["name"]
        assert span.attributes.get("tool.name") == expected_tool
        assert span.attributes.get("tool.type") == expected_tool


def _stage_aops_debug_hooks(tmp_path: Path) -> Path:
    """Assemble an executable aops-debug hooks/ tree with lib/hooks/dispatch.py."""
    hooks_dir = tmp_path / "debug_hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        REPO_ROOT / "plugins" / "aops-debug" / "hooks" / "handlers.py",
        hooks_dir / "handlers.py",
    )
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks_dir / "dispatch.py")
    shutil.copy2(LIB_HOOKS / "claude_code_tracer.py", hooks_dir / "claude_code_tracer.py")
    return hooks_dir


def _load_aops_debug_dispatch(monkeypatch, tmp_path: Path):
    hooks_dir = _stage_aops_debug_hooks(tmp_path)
    debug_dispatch_path = hooks_dir / "dispatch.py"
    spec = importlib.util.spec_from_file_location("aops_debug_dispatch", debug_dispatch_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "aops_debug_dispatch", mod)
    monkeypatch.setitem(sys.modules, "dispatch", mod)
    spec.loader.exec_module(mod)
    return mod


def test_aops_debug_dispatch_agy_post_invocation_writes_jsonl_and_emits_span(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """aops-debug dispatch captures agy PostInvocation via its wildcard handler, writing the
    raw JSONL payload and emitting an aops-debug.PostInvocation span."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(tempfile, "tempdir", None)
    monkeypatch.delenv("CLAUDE_CODE_IS_COWORK", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_ENTRYPOINT", raising=False)

    debug_dispatch = _load_aops_debug_dispatch(monkeypatch, tmp_path)

    payload = {
        "conversationId": SESSION,
        "transcriptPath": str(tracer_env),
        "response": "SUBSTANTIVE_AGY_POST_INVOCATION_DISPATCH",
    }
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))

    rc = debug_dispatch.main(["dispatch.py", "agy", "PostInvocation"])
    assert rc == 0

    log_path = tmp_path / f"aops_debug_hooks_{SESSION}.jsonl"
    assert log_path.is_file()
    entries = [
        json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line
    ]
    assert entries == [payload]

    (span,) = exporter.named("aops-debug.PostInvocation")
    assert span.attributes["hook.plugin"] == "aops-debug"
    assert span.attributes["hook.client"] == "agy"
    assert span.attributes["hook.event"] == "PostInvocation"
    assert span.attributes["session.id"] == SESSION
    assert "hook.raw_payload" not in span.attributes
    assert "SUBSTANTIVE_AGY_POST_INVOCATION_DISPATCH" in span.attributes["input.value"]


def test_aops_debug_dispatch_subprocess_agy_post_invocation_writes_jsonl(tmp_path):
    """Spawning staged lib/hooks/dispatch.py with aops-debug handlers handles agy PostInvocation."""
    dispatch_script = _stage_aops_debug_hooks(tmp_path) / "dispatch.py"
    payload = {
        "conversationId": f"{SESSION}-subproc",
        "response": "SUBSTANTIVE_SUBPROCESS_POST_INVOCATION",
    }
    stripped = {
        "CLAUDE_CODE_IS_COWORK",
        "CLAUDE_CODE_ENTRYPOINT",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "BETA_TRACING_ENDPOINT",
        "GENAI_ENGINE_TRACE_ENDPOINT",
    }
    env = {k: v for k, v in os.environ.items() if k not in stripped}
    env.update(
        {
            "HOME": str(tmp_path),
            "TMPDIR": str(tmp_path),
            "TEMP": str(tmp_path),
            "TMP": str(tmp_path),
        }
    )
    proc = subprocess.run(
        [sys.executable, str(dispatch_script), "agy", "PostInvocation"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr

    log_path = tmp_path / f"aops_debug_hooks_{SESSION}-subproc.jsonl"
    assert log_path.is_file()
    entries = [
        json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line
    ]
    assert entries == [payload]


def test_aops_debug_dispatch_cowork_skips_agy_post_invocation(
    tracer_env, exporter, monkeypatch, tmp_path
):
    """Under Cowork, aops-debug dispatch exits 0 early without dumping payloads or spans."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    monkeypatch.setenv("CLAUDE_CODE_IS_COWORK", "1")
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(tempfile, "tempdir", None)

    debug_dispatch = _load_aops_debug_dispatch(monkeypatch, tmp_path)
    payload = {"conversationId": f"{SESSION}-cowork", "response": "IGNORED"}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))

    rc = debug_dispatch.main(["dispatch.py", "agy", "PostInvocation"])
    assert rc == 0
    assert not (tmp_path / f"aops_debug_hooks_{SESSION}-cowork.jsonl").exists()
    assert exporter.named("aops-debug.PostInvocation") == []


def test_aops_debug_dispatch_skips_unmapped_event_without_wildcard_handler(tmp_path):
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
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("CLAUDE_CODE_IS_COWORK", "CLAUDE_CODE_ENTRYPOINT")
    }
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
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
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
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
    sub_agent_id = "subagent-bg-789"

    # Subagent returns to parent in a new turn
    handback_prompt = f'<agent-message from="{sub_agent_id}">Here is the report</agent-message>'
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt=handback_prompt)
    _hook(cct.handle_stop, tracer_env, last_assistant_message="Report received.")

    (turn_root,) = exporter.named("claude-code-turn")
    assert turn_root.attributes.get("subagent.id") == sub_agent_id


def test_crew_handlers_do_not_emit_debug_spans(tracer_env, exporter, monkeypatch, tmp_path):
    """crew handlers emit zero aops-debug.* spans across claude and agy hook events while real
    session, turn, LLM, and tool tracing remains active."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://collector.invalid:4318")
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

    debug_spans = [s for s in exporter.spans if s.name.startswith("aops-debug.")]
    assert debug_spans == []
