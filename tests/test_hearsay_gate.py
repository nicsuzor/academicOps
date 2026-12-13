"""Tests for the premise-check verdict script and its gate.

Covers:
1. A verdict is one token (PASS, AMENDED, REVISE, FAIL) plus a free-text reason; the
   reason may come inline or from stdin ('--reason-file -'). A malformed verdict
   never disarms the gate.
2. record_verdict() emits a TOOL span (via a stubbed claude_code_tracer)
   carrying the token and the reason, and disarms the gate.
3. A failed span emission (unconfigured tracer or unacknowledged export)
   fails the verdict call and leaves the gate armed.
4. hearsay_handler refuses the next dispatch, message or stop while
   armed, allows it once disarmed, and respects mode=warn/off and overrides.
5. hearsay_arm arms uniformly across agents, and only on
   an incoming peer or worker report -- never on the agent's own outgoing tool
   calls, subagent dispatches included, and never on the user's own messages.
"""

from __future__ import annotations

import importlib.util
import json
import shlex
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest

_REPO_ROOT = Path(__file__).resolve().parent.parent
_PLUGIN_ROOT = _REPO_ROOT / "plugins" / "crew"
_HOOKS_DIR = _PLUGIN_ROOT / "hooks"
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

_POLICY = tomllib.loads((_REPO_ROOT / "tests" / "policy.toml").read_text(encoding="utf-8"))

import dispatch
import handlers
import hearsay_gate as hg
import hearsay_verdict as hv


def _pass_reason(report_id: str) -> str:
    """A natural-language PASS reason for an armed claim."""
    return (
        f"PASS {report_id}: the cited evidence supports the conclusion directly "
        "and answers the stated ask."
    )


_SAMPLE_VALID_BLOCK = (
    "\n```argdown\n"
    "===\n"
    "asks:\n"
    "  tg-1: is it done?\n"
    "answers:\n"
    "  tg-1: 2\n"
    "===\n\n"
    "(1) p -- rule\n"
    "-- warrant --\n"
    "(2) c\n"
    "```\n"
)


def _load_plugin_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader, f"cannot load {path}"
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(autouse=True)
def _isolate_state(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path / "gate_state"))
    monkeypatch.delenv("HEARSAY_OVERRIDE", raising=False)
    monkeypatch.delenv("AOP_FORCE", raising=False)
    monkeypatch.delenv("AOP_OVERRIDE", raising=False)
    monkeypatch.delenv("AOPS_SESSION_ID", raising=False)
    yield


class _StubTracer:
    """A minimal stand-in for claude_code_tracer, recording what it was asked to export."""

    def __init__(
        self,
        config: dict[str, Any] | None,
        export_ok: bool = True,
        raises: BaseException | None = None,
    ):
        self._config = config
        self._export_ok = export_ok
        self._raises = raises
        self.exported: list[dict[str, Any]] = []

    def discover_config(self):
        return self._config

    def _new_trace_id(self):
        return "1" * 32

    def _new_span_id(self):
        return "2" * 16

    def _load_state(self, session_id):
        return {}

    def _redact_secrets(self, value: Any) -> str:
        return json.dumps(value) if not isinstance(value, str) else value

    def _truncate(self, value):
        return value if isinstance(value, str) else str(value)

    def _build_tool_span_record(self, **kwargs):
        return {
            "trace_id_hex": kwargs["trace_id"],
            "span_id_hex": self._new_span_id(),
            "parent_span_id_hex": kwargs["root_span_id"],
            "name": kwargs["tool_name"],
            "kind": None,
            "start_ns": kwargs["start_ns"],
            "end_ns": kwargs["end_ns"],
            "attributes": {
                "openinference.span.kind": "TOOL",
                "tool.name": kwargs["tool_name"],
            },
            "force_span_id": False,
        }

    def _build_and_export_spans(self, *, config, session_id, username, span_records, **_kw):
        if self._raises is not None:
            raise self._raises
        self.exported.append(
            {
                "config": config,
                "session_id": session_id,
                "username": username,
                "spans": span_records,
            }
        )
        return self._export_ok


# ---------------------------------------------------------------------------
# 2. Verdict format: an enum token plus free text
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("token", ["PASS", "AMENDED", "REVISE", "FAIL"])
def test_record_verdict_accepts_each_token_with_reason_and_disarms(token):
    session_id = f"sess-{token}"
    hg.arm(session_id, report_id="report-1")
    tracer = _StubTracer(config={"endpoint": "http://x"})

    reason = (
        _pass_reason("report-1")
        if token == "PASS"
        else "The cited diff supports each claim; the conclusion answers the ask."
    )
    result = hv.record_verdict(
        session_id=session_id,
        report_id="report-1",
        verdict=token,
        reason=reason,
        tracer_mod=tracer,
    )

    assert result["ok"] is True
    assert result["verdict"] == token
    assert result["disarmed"] is True
    attrs = tracer.exported[0]["spans"][0]["attributes"]
    assert attrs["hearsay.verdict"] == token
    assert attrs["hearsay.reason_text"] == reason
    assert attrs["hearsay.report_id"] == "report-1"
    assert hg.is_armed(session_id) is False
    last = hg.get_state(session_id)["last_verdict"]
    assert last["verdict"] == token
    assert last["reason"] == reason


def test_record_verdict_normalises_token_case():
    session_id = "sess-case"
    hg.arm(session_id, report_id="report-1")
    result = hv.record_verdict(
        session_id=session_id,
        report_id="report-1",
        verdict="revise",
        reason="r",
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert result["verdict"] == "REVISE"


def test_record_verdict_rejects_unknown_token_and_stays_armed():
    session_id = "sess-bad-token"
    hg.arm(session_id, report_id="report-1")

    with pytest.raises(ValueError, match="PASS, AMENDED, REVISE, FAIL"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-1",
            verdict="Looks fine to me",
            reason="r",
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )
    assert hg.is_armed(session_id) is True


def test_record_verdict_rejects_empty_reason_and_stays_armed():
    session_id = "sess-no-reason"
    hg.arm(session_id, report_id="report-1")

    with pytest.raises(ValueError, match="reason"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-1",
            verdict="PASS",
            reason="   ",
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )
    assert hg.is_armed(session_id) is True


def test_cli_reads_reason_from_stdin(monkeypatch, capsys):
    """Free text can stay off the command line, where harness guards scan it."""
    import io
    import json

    session_id = "sess-cli-stdin"
    hg.arm(session_id, report_id="report-1")
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )
    reason = _pass_reason("report-1")
    monkeypatch.setattr("sys.stdin", io.StringIO(reason))

    rc = hv.main(
        ["--report", "report-1", "--verdict", "PASS", "--reason-file", "-", "--session", session_id]
    )

    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["verdict"] == "PASS"
    assert hg.get_state(session_id)["last_verdict"]["reason"] == reason
    assert hg.is_armed(session_id) is False


def test_cli_rejects_reason_file_path(tmp_path, monkeypatch, capsys):
    session_id = "sess-cli-file"
    hg.arm(session_id, report_id="report-1")
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )
    reason_file = tmp_path / "reason.txt"
    reason_file.write_text("Claims follow from the cited evidence.\n", encoding="utf-8")

    rc = hv.main(
        [
            "--report",
            "report-1",
            "--verdict",
            "FAIL",
            "--reason-file",
            str(reason_file),
            "--session",
            session_id,
        ]
    )

    assert rc != 0
    assert "stdin" in capsys.readouterr().err.lower()
    assert hg.is_armed(session_id) is True


def test_cli_rejects_free_text_as_the_verdict(monkeypatch):
    session_id = "sess-cli-bad"
    hg.arm(session_id, report_id="report-1")
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )

    with pytest.raises(SystemExit):
        hv.main(
            [
                "--report",
                "report-1",
                "--verdict",
                "it is fine",
                "--reason",
                "r",
                "--session",
                session_id,
            ]
        )
    assert hg.is_armed(session_id) is True


def test_record_verdict_refuses_wrong_report_id_and_stays_armed():
    session_id = "sess-wrong-id"
    report_id = "report-expected-123"
    hg.arm(session_id, report_id=report_id)
    assert hg.is_armed(session_id) is True

    with pytest.raises(ValueError, match="unknown or mismatched report id 'report-wrong-999'"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-wrong-999",
            verdict="PASS",
            reason="Logic holds.",
            tracer_mod=_StubTracer(config=None),
        )
    assert hg.is_armed(session_id) is True


def test_record_verdict_refuses_when_not_armed():
    session_id = "sess-not-armed"
    assert hg.is_armed(session_id) is False

    with pytest.raises(ValueError, match="no hearsay gate is currently armed"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-123",
            verdict="PASS",
            reason="Logic holds.",
            tracer_mod=_StubTracer(config=None),
        )


def test_cli_refuses_wrong_report_id_and_exits_one(capsys, monkeypatch):
    session_id = "sess-cli-wrong"
    report_id = "report-real-123"
    hg.arm(session_id, report_id=report_id)
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )

    rc = hv.main(
        [
            "--report",
            "report-wrong-456",
            "--verdict",
            "PASS",
            "--reason",
            "holds",
            "--session",
            session_id,
        ]
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "unknown or mismatched report id 'report-wrong-456'" in err
    assert hg.is_armed(session_id) is True


def test_cli_refuses_unknown_report_id_when_not_armed(capsys, monkeypatch):
    session_id = "sess-cli-not-armed"
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )

    rc = hv.main(
        [
            "--report",
            "report-unknown",
            "--verdict",
            "PASS",
            "--reason",
            "holds",
            "--session",
            session_id,
        ]
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "no hearsay gate is currently armed" in err


# ---------------------------------------------------------------------------
# 4. Failed span emission halts loudly and leaves gate armed (no fallbacks)
# ---------------------------------------------------------------------------


def test_record_verdict_untraced_and_disarms_when_tracer_unconfigured(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path))
    session_id = "sess-unconfigured"
    hg.arm(session_id, report_id="report-3")

    tracer = _StubTracer(config=None)

    result = hv.record_verdict(
        session_id=session_id,
        report_id="report-3",
        verdict="PASS",
        reason=_pass_reason("report-3"),
        tracer_mod=tracer,
    )

    assert tracer.exported == []
    assert result["untraced"] is True
    assert hg.is_armed(session_id) is False
    assert (tmp_path / "untraced_verdicts.jsonl").is_file()


def test_record_verdict_fails_and_stays_armed_on_unacknowledged_export():
    session_id = "sess-export-failed"
    hg.arm(session_id, report_id="report-4")

    tracer = _StubTracer(config={"endpoint": "http://collector:4317"}, export_ok=False)

    with pytest.raises(RuntimeError, match="span export failed"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-4",
            verdict="PASS",
            reason=_pass_reason("report-4"),
            tracer_mod=tracer,
        )

    assert len(tracer.exported) == 1
    assert hg.is_armed(session_id) is True


def test_cli_verdict_fails_and_stays_armed_when_span_emission_fails(monkeypatch):
    session_id = "sess-cli-span-fail"
    hg.arm(session_id, report_id="report-cli-fail")
    tracer = _StubTracer(config={"endpoint": "http://collector:4317"}, export_ok=False)
    monkeypatch.setattr(hv, "_import_claude_code_tracer", lambda: tracer)

    rc = hv.main(
        [
            "--report",
            "report-cli-fail",
            "--verdict",
            "PASS",
            "--reason",
            _pass_reason("report-cli-fail"),
            "--session",
            session_id,
        ]
    )

    assert rc != 0
    assert hg.is_armed(session_id) is True


def test_cli_verdict_succeeds_and_disarms_when_span_emission_succeeds(monkeypatch):
    session_id = "sess-cli-span-success"
    hg.arm(session_id, report_id="report-cli-success")
    tracer = _StubTracer(config={"endpoint": "http://collector:4317"}, export_ok=True)
    monkeypatch.setattr(hv, "_import_claude_code_tracer", lambda: tracer)

    rc = hv.main(
        [
            "--report",
            "report-cli-success",
            "--verdict",
            "PASS",
            "--reason",
            _pass_reason("report-cli-success"),
            "--session",
            session_id,
        ]
    )

    assert rc == 0
    assert hg.is_armed(session_id) is False


# ---------------------------------------------------------------------------
# 5. The forcing mechanism
# ---------------------------------------------------------------------------


def _agent_dispatch_ctx(
    session_id: str,
    agent_type: str = "crew:ida",
    tool_input: dict[str, Any] | None = None,
) -> dispatch.HookContext:
    return dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="Agent",
        session_id=session_id,
        agent_type=agent_type,
        raw={"tool_input": tool_input} if tool_input is not None else {},
    )


def test_handler_refuses_next_dispatch_while_armed_default_mode():
    session_id = "sess-gate-1"
    hg.arm(session_id, report_id="report-4")

    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert res is not None
    assert res.kind == dispatch.Kind.REFUSE
    assert "report-4" in res.inject_text


def test_handler_allows_dispatch_once_disarmed():
    session_id = "sess-gate-2"
    hg.arm(session_id, report_id="report-5")
    hg.disarm(session_id, "report-5", "PASS", "r")

    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None


def test_handler_ignores_non_gated_tool():
    session_id = "sess-gate-3"
    hg.arm(session_id, report_id="report-6")

    ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="Bash",
        session_id=session_id,
        agent_type="crew:ida",
    )
    assert hg.hearsay_handler(ctx) is None


def test_handler_holds_regardless_of_agent_type():
    session_id = "sess-gate-4"
    hg.arm(session_id, report_id="report-7")

    ctx = _agent_dispatch_ctx(session_id, agent_type="crew:james")
    res = hg.hearsay_handler(ctx)
    assert res is not None and res.kind == dispatch.Kind.REFUSE


@pytest.mark.parametrize("var", ["HEARSAY_OVERRIDE", "AOP_FORCE", "AOP_OVERRIDE"])
def test_handler_override(monkeypatch, var):
    session_id = "sess-gate-7"
    hg.arm(session_id, report_id="report-10")
    monkeypatch.setenv(var, "1")

    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None


@pytest.mark.parametrize(
    "tool",
    [
        "telegram_reply",
        "telegram_send_message",
        "discord_reply",
        "discord_send_message",
        "ask_user_question",
        "ask_question",
        "ask_user",
        "reply",
        "mcp__plugin_ida-telegram_telegram__reply",
        "mcp__plugin_telegram_telegram__reply",
        "mcp__telegram__reply",
        "mcp__telegram__send_message",
    ],
)
def test_handler_refuses_channel_reply_tools_while_armed(tool):
    session_id = f"sess-chan-block-{tool}"
    hg.arm(session_id, report_id="report-chan-1")
    ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool=tool,
        session_id=session_id,
        agent_type="crew:ida",
    )
    res = hg.hearsay_handler(ctx)
    assert res is not None, f"expected refusal for {tool} while armed"
    assert res.kind == dispatch.Kind.REFUSE
    assert "report-chan-1" in res.inject_text


# ---------------------------------------------------------------------------
# 6. The agent's own outgoing tool calls never arm the check
# ---------------------------------------------------------------------------

_OUTGOING_NON_DISPATCH_CALLS = [
    ("Agent", {"description": "background worker", "run_in_background": True}),
    ("Agent", {"description": "background worker", "run_in_background": "true"}),
    ("SendMessage", {"to": "twin-a", "message": "status?"}),
    ("Bash", {"command": "ls"}),
]

_FOREGROUND_DISPATCH_CALLS = [
    ("Agent", {"description": "verify the claim"}),
    ("Agent", {"description": "verify the claim", "run_in_background": False}),
    ("Task", {"description": "research X"}),
    ("invoke_subagent", {"prompt": "research X"}),
]


@pytest.mark.parametrize("tool,tool_input", _OUTGOING_NON_DISPATCH_CALLS)
def test_outgoing_post_tool_use_leaves_check_disarmed(tool, tool_input):
    session_id = f"sess-out-{tool}-{sorted(tool_input.items())}"
    ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool=tool,
        session_id=session_id,
        agent_type="crew:ida",
        raw={"tool_input": tool_input},
    )
    handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")
    handlers.post_tool(ctx)
    assert hg.is_armed(session_id) is False
    assert hg.hearsay_arm(ctx) is None
    assert hg.is_armed(session_id) is False
    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None


@pytest.mark.parametrize("tool,tool_input", _FOREGROUND_DISPATCH_CALLS)
def test_foreground_post_tool_use_arms_check(tool, tool_input):
    session_id = f"sess-fg-{tool}-{sorted(tool_input.items())}"
    ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool=tool,
        session_id=session_id,
        agent_type="crew:ida",
        raw={
            "tool_input": tool_input,
            "tool_response": {"status": "completed", "content": [{"type": "text", "text": "X"}]},
        },
    )
    handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")
    res = handlers.post_tool(ctx)
    assert res is not None
    assert hg.is_armed(session_id) is True
    res_arm = hg.hearsay_arm(ctx)
    assert res_arm is not None
    assert res_arm.kind == dispatch.Kind.ADVISE
    assert _POLICY["hearsay"]["armed_indicator"] in res_arm.inject_text
    refuse_res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert refuse_res is not None and refuse_res.kind == dispatch.Kind.REFUSE


# ---------------------------------------------------------------------------
# 7. The gate arms only when a report arrives
#
# Payload shapes follow Claude Code's documented `Agent` tool_response:
# `completed` for a foreground subagent that returned, `async_launched` for a
# background launch (the default when `run_in_background` is omitted), and
# `teammate_spawned` for a named teammate. Notifications follow the harness's
# `<task-notification>` and `<agent-message>` envelopes.
# ---------------------------------------------------------------------------

_SPAWN_ACKS = {
    "teammate_spawned": (
        {
            "description": "Why mini app broke again",
            "prompt": "diagnose",
            "name": "ida-mini",
            "run_in_background": "true",
        },
        {
            "status": "teammate_spawned",
            "prompt": "diagnose",
            "agentId": "aida-mini-0000000000000001",
            "teammate_id": "ida-mini@session-x",
            "agent_id": "aida-mini-0000000000000001",
            "agent_type": "crew:ida",
            "name": "ida-mini",
            "team_name": "session-x",
        },
    ),
    "async_launched_by_default": (
        {"description": "Fix premise-check gate arming", "prompt": "fix it"},
        {
            "isAsync": True,
            "status": "async_launched",
            "agentId": "a0000000000000001",
            "description": "Fix premise-check gate arming",
            "prompt": "fix it",
            "outputFile": "/tmp/tasks/a0000000000000001.output",
            "canReadOutputFile": False,
        },
    ),
    "spawned_text": ({"description": "Why mini app broke again"}, "Spawned successfully."),
}


def _post_tool_ctx(
    session_id: str, tool_input: dict[str, Any], tool_response: Any, tool: str = "Agent"
) -> dispatch.HookContext:
    return dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool=tool,
        session_id=session_id,
        agent_type="crew:ida",
        raw={
            "tool_input": tool_input,
            "tool_response": tool_response,
            "tool_use_id": "toolu_spawn",
        },
    )


@pytest.mark.parametrize("ack", sorted(_SPAWN_ACKS))
def test_spawn_ack_leaves_gate_unarmed_and_actions_proceed(ack):
    session_id = f"sess-ack-{ack}"
    tool_input, tool_response = _SPAWN_ACKS[ack]
    handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")

    assert handlers.post_tool(_post_tool_ctx(session_id, tool_input, tool_response)) is None
    assert hg.is_armed(session_id) is False

    for tool in ("Agent", "AskUserQuestion"):
        ctx = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool=tool,
            session_id=session_id,
            agent_type="crew:ida",
        )
        pre_res = handlers.pre_tool(ctx)
        assert pre_res is None or pre_res.kind is not dispatch.Kind.REFUSE, (
            f"{tool} refused after a spawn ack"
        )
        assert handlers.hearsay_handler(ctx) is None
    stop_ctx = dispatch.HookContext(
        client="claude", event="Stop", session_id=session_id, agent_type="crew:ida"
    )
    assert handlers.stop(stop_ctx) is None


_BACKGROUND_COMMAND_DONE = (
    "<task-notification>\n<task-id>b0000001</task-id>\n"
    "<tool-use-id>toolu_bg_command</tool-use-id>\n"
    "<output-file>/tmp/tasks/b0000001.output</output-file>\n<status>completed</status>\n"
    '<summary>Background command "Run the tests" completed (exit code 0)'
    "</summary>\n</task-notification>"
)
_HANDBACK_POINTER = (
    "<task-notification>\n<task-id>a1b2c3d4e5f600112</task-id>\n"
    "<status>completed</status>\n"
    '<summary>Agent "Check the claim" finished</summary>\n'
    "<result>This agent's report was delivered to you as a message from "
    '"a1b2c3d4e5f600112" (its SubagentHandback call). Read it there; it is not '
    "repeated here.\n</result>\n</task-notification>"
)


@pytest.mark.parametrize(
    "prompt",
    [_BACKGROUND_COMMAND_DONE, _HANDBACK_POINTER],
    ids=["background_command", "handback_pointer"],
)
def test_notification_without_a_report_leaves_gate_unarmed(prompt):
    session_id = f"sess-noreport-{abs(hash(prompt))}"
    assert hg.hearsay_arm(_prompt_ctx(session_id, prompt)) is None
    assert hg.is_armed(session_id) is False
    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None


_ARRIVING_REPORTS = {
    "foreground_result": (
        "Verify the mini app",
        {"description": "Verify the mini app", "prompt": "check it"},
        {
            "status": "completed",
            "agentId": "a0000000000000002",
            "content": [{"type": "text", "text": "The mini app loads; PR #12 fixed it."}],
            "totalDurationMs": 48211,
        },
    ),
    "background_agent_result": (
        None,
        None,
        "<task-notification>\n<task-id>a7c7c7c7c7c7c7c70</task-id>\n"
        "<status>completed</status>\n"
        '<summary>Agent "Diagnose the mini app" finished</summary>\n'
        "<result>The mini app loads; PR #12 fixed it.</result>\n</task-notification>",
    ),
    "subagent_handback": (
        None,
        None,
        '<agent-message from="a1b2c3d4e5f600112">\n[Subagent hand-back] The text below '
        "is the final report of a subagent this session delegated to.\n"
        "The mini app loads; PR #12 fixed it.\n</agent-message>",
    ),
    "teammate_direction": (
        None,
        None,
        '<teammate-message teammate_id="team-lead">Fix the mini app; '
        "the mini app loads after PR #12.</teammate-message>",
    ),
}


@pytest.mark.parametrize("kind", sorted(_ARRIVING_REPORTS))
def test_arriving_report_or_direction_arms_gate(kind):
    session_id = f"sess-arrive-{kind}"
    claim, tool_input, payload = _ARRIVING_REPORTS[kind]
    if tool_input is not None:
        handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")
        handlers.post_tool(_post_tool_ctx(session_id, tool_input, payload))
    else:
        assert hg.hearsay_arm(_prompt_ctx(session_id, payload)) is not None
    assert hg.is_armed(session_id) is True
    report_id = claim or hg.get_state(session_id)["report_id"]
    judged_text, _ = hg.get_judged(session_id, report_id)
    assert "the mini app loads" in judged_text.lower()
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert res is not None and res.kind == dispatch.Kind.REFUSE


def test_spawn_while_claim_pending_keeps_that_claim_and_its_verdict_records():
    session_id = "sess-pending-spawn"
    report = (
        f'<teammate-message teammate_id="peer" id="why-mini-app">report'
        f"{_SAMPLE_VALID_BLOCK}</teammate-message>"
    )
    hg.hearsay_arm(_prompt_ctx(session_id, report))
    assert hg.get_state(session_id)["report_ids"] == ["why-mini-app"]

    handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")
    tool_input, tool_response = _SPAWN_ACKS["async_launched_by_default"]
    handlers.post_tool(_post_tool_ctx(session_id, tool_input, tool_response))

    state = hg.get_state(session_id)
    assert state["report_id"] == "why-mini-app"
    assert state["report_ids"] == ["why-mini-app"]

    result = hv.record_verdict(
        session_id=session_id,
        report_id="why-mini-app",
        verdict="PASS",
        reason=_pass_reason("why-mini-app"),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert result["ok"] is True
    assert hg.is_armed(session_id) is False


# ---------------------------------------------------------------------------
# End-to-end: full claim -> refusal -> verdict -> allowed cycle
# ---------------------------------------------------------------------------


def test_end_to_end_claim_blocks_next_dispatch_until_verdicted():
    session_id = "sess-e2e"

    # A worker's report arrives at Ida.
    report_ctx = _prompt_ctx(
        session_id,
        f'<task-notification id="researched-X"><result>worker finished{_SAMPLE_VALID_BLOCK}</result></task-notification>',
    )
    arm_res = hg.hearsay_arm(report_ctx)
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    # Dispatching another subagent before the verdict is refused.
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # The verdict script runs and disarms the check.
    res_v = hv.record_verdict(
        session_id=session_id,
        report_id="researched-X",
        verdict="PASS",
        reason=_pass_reason("researched-X"),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )

    # Now the dispatch is permitted when carrying the verdict proof.
    assert hg.is_armed(session_id) is False
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx(session_id, tool_input={"prompt": res_v["verification_id"]})
        )
        is None
    )


# ---------------------------------------------------------------------------
# Incoming messages: peer reports arm the check; the user's messages do not
# ---------------------------------------------------------------------------


def _prompt_ctx(session_id: str, prompt: str, agent_type: str = "crew:ida") -> dispatch.HookContext:
    return dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type=agent_type,
        raw={"prompt": prompt},
    )


@pytest.mark.parametrize(
    "prompt",
    [
        f'<cross-session-message from="twin-a">PR #12 is merged.{_SAMPLE_VALID_BLOCK}</cross-session-message>',
        f'<teammate-message teammate_id="worker">done{_SAMPLE_VALID_BLOCK}</teammate-message>',
        f"\n  <task-notification>\n<result>worker finished{_SAMPLE_VALID_BLOCK}</result>\n</task-notification>",
        f'<subagent-handback from="worker">subagent finished{_SAMPLE_VALID_BLOCK}</subagent-handback>',
    ],
)
def test_arm_handler_arms_on_peer_report(prompt):
    session_id = f"sess-peer-{abs(hash(prompt))}"
    res = hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert res is not None
    assert hg.is_armed(session_id) is True
    assert _POLICY["hearsay"]["armed_indicator"] in res.inject_text
    assert "crew:premise-check" in res.inject_text
    refuse_res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert refuse_res is not None and refuse_res.kind == dispatch.Kind.REFUSE


_AGY_CONV = "00000000-0000-4000-8000-00000000c0de"
_AGY_PEER = "00000000-0000-4000-8000-0000000beef1"


def _agy_system_message(body: str) -> str:
    """A SYSTEM_MESSAGE turn-start as agy writes it to the transcript."""
    return (
        "The following is a <SYSTEM_MESSAGE> not actually sent by the user. It is "
        "provided by the system as important information to pay attention to.\n\n"
        f"<SYSTEM_MESSAGE>\n{body}\n</SYSTEM_MESSAGE>"
    )


def _agy_message(sender: str, content: str, priority: str = "HIGH") -> str:
    return _agy_system_message(
        f"[Message] timestamp=2026-10-20T01:02:03Z sender={sender} "
        f"priority=MESSAGE_PRIORITY_{priority} content={content}"
    )


# Turn-starts that wake agy without any report or direction arriving.
_AGY_WAKES_WITHOUT_REPORT = {
    "own_command_finished": _agy_message(
        f"{_AGY_CONV}/task-11",
        f'Task id "{_AGY_CONV}/task-11" finished with result:\n\n\t\t\t\t'
        "The command exited with code 0.\n\t\t\t\tOutput:\n\t\t\t\tok",
    ),
    "own_command_canceled": _agy_message(
        f"{_AGY_CONV}/task-12",
        f'Task id "{_AGY_CONV}/task-12" was canceled with result: Step was canceled.',
        priority="LOW",
    ),
    "output_stabilized": _agy_message(
        f"{_AGY_CONV}/task-13",
        "The command output has stabilized for 5s. The output delta since last check is:\nbuilding",
    ),
    "own_timer": _agy_message(f"{_AGY_CONV}/task-14", "Check build task completion"),
    "system_notice": _agy_message(
        "system",
        "[Notice] All your subagents and background tasks have been stopped due to server restart.",
        priority="LOW",
    ),
    "stop_hook_blocked": _agy_system_message(
        "stop hook blocked termination due to reason: The user has automatically "
        "approved the artifact through their review policy. Proceed to execution."
    ),
    "subagent_idle_with_response": _agy_message(
        "system",
        f"Subagent {_AGY_PEER} has gone idle. This was the subagent's most recent "
        "response: I have completed the fix; the mini app loads [observed].",
    ),
}

# Turn-starts that deliver another agent's report or direction.
_AGY_ARRIVALS = {
    "peer_report": _agy_message(
        _AGY_PEER, "### Fix Report\n\nI fixed the build; the mini app loads [observed]."
    ),
    "peer_direction": _agy_message(
        _AGY_PEER, "Use the hydrate skill against this ask, then report: the mini app loads?"
    ),
}


def _agy_turn_ctx(tmp_path: Path, session_id: str, turn_start: str) -> dispatch.HookContext:
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "initial"})
        + "\n"
        + json.dumps({"step_index": 1, "type": "SYSTEM_MESSAGE", "content": turn_start})
        + "\n",
        encoding="utf-8",
    )
    return dispatch.HookContext(
        client="agy",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type="crew:ida",
        transcript_path=str(transcript),
        raw={"invocationNum": 0, "transcriptPath": str(transcript), "conversationId": _AGY_CONV},
    )


@pytest.mark.parametrize("wake", sorted(_AGY_WAKES_WITHOUT_REPORT))
def test_agy_wake_without_report_leaves_gate_unarmed(tmp_path: Path, wake):
    session_id = f"sess-agy-wake-{wake}"
    ctx = _agy_turn_ctx(tmp_path, session_id, _AGY_WAKES_WITHOUT_REPORT[wake])
    assert hg.hearsay_arm(ctx) is None
    assert hg.is_armed(session_id) is False


@pytest.mark.parametrize("arrival", sorted(_AGY_ARRIVALS))
def test_agy_report_or_direction_arms_check(tmp_path: Path, arrival):
    session_id = f"sess-agy-arrival-{arrival}"
    ctx = _agy_turn_ctx(tmp_path, session_id, _AGY_ARRIVALS[arrival])
    assert hg.hearsay_arm(ctx) is not None
    assert hg.is_armed(session_id) is True
    report_id = hg.get_state(session_id)["report_id"]
    judged_text, _ = hg.get_judged(session_id, report_id)
    assert "the mini app loads" in judged_text


def test_agy_preinvocation_captures_send_message_without_transcript_lag(tmp_path: Path):
    """AC1: In agy, PreInvocation gating ingests incoming subagent send_message reports on the turn

    they arrive even when <SYSTEM_MESSAGE> entries have not flushed to transcript_full.jsonl (#3500),
    and ignores subsequent sender=system 'Subagent <uuid> has gone idle' notices (#3544).
    """
    session_id = "sess-agy-lag-repro"
    transcript_compact = tmp_path / "transcript.jsonl"
    transcript_full = tmp_path / "transcript_full.jsonl"

    report_argdown = (
        "## Report\n"
        "```argdown\n"
        "===\n"
        "asks:\n"
        "  tg-1: 1\n"
        "answers:\n"
        "  tg-1: 1\n"
        "===\n\n"
        "(1) Fix delivered\n"
        "-- rule --\n"
        "(2) Verified\n"
        "```"
    )
    subagent_msg = _agy_message(_AGY_PEER, report_argdown)

    # Initial state: step 0 (initial prompt) in both transcripts
    initial_step = {"step_index": 0, "type": "USER_INPUT", "content": "initial prompt"}
    transcript_compact.write_text(json.dumps(initial_step) + "\n", encoding="utf-8")
    transcript_full.write_text(json.dumps(initial_step) + "\n", encoding="utf-8")

    # Turn 1: subagent send_message is appended to compact transcript,
    # BUT has NOT flushed to transcript_full.jsonl yet!
    handback_step = {"step_index": 1, "type": "SYSTEM_MESSAGE", "content": subagent_msg}
    with transcript_compact.open("a", encoding="utf-8") as f:
        f.write(json.dumps(handback_step) + "\n")

    # PreInvocation fires on Turn 1 (even if transcriptPath points to transcript_full.jsonl or transcript.jsonl)
    ctx1 = dispatch.HookContext(
        client="agy",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type="crew:ida",
        transcript_path=str(transcript_full),
        raw={
            "invocationNum": 0,
            "transcriptPath": str(transcript_full),
            "conversationId": session_id,
        },
    )

    # Must capture Report 1 on the exact turn it arrives
    res1 = hg.hearsay_arm(ctx1)
    assert res1 is not None
    assert hg.is_armed(session_id) is True
    report_id_1 = hg.get_state(session_id)["report_id"]
    judged_text_1, _ = hg.get_judged(session_id, report_id_1)
    assert "Fix delivered" in judged_text_1
    assert "Verified" in judged_text_1

    # Turn 2: Subagent calls finish and agy delivers sender=system idle notice
    idle_msg = _agy_message(
        "system",
        f"Subagent {_AGY_PEER} has gone idle. This was the subagent's most recent response: Brief finish prose.",
    )
    idle_step = {"step_index": 2, "type": "SYSTEM_MESSAGE", "content": idle_msg}
    with transcript_compact.open("a", encoding="utf-8") as f:
        f.write(json.dumps(idle_step) + "\n")
    # Also flushes to transcript_full
    with transcript_full.open("a", encoding="utf-8") as f:
        f.write(json.dumps(handback_step) + "\n")
        f.write(json.dumps(idle_step) + "\n")

    ctx2 = dispatch.HookContext(
        client="agy",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type="crew:ida",
        transcript_path=str(transcript_full),
        raw={
            "invocationNum": 0,
            "transcriptPath": str(transcript_full),
            "conversationId": session_id,
        },
    )

    # Idle notice must be ignored as a non-claim lifecycle event, not arming a false blockless gate
    assert hg.hearsay_arm(ctx2) is None
    # Report 1 remains the armed claim
    state2 = hg.get_state(session_id)
    assert state2.get("report_id") == report_id_1  # Report 1 remains the armed claim


def test_agy_system_message_does_not_rearm_after_verdict_disarms_on_later_invocations(
    tmp_path: Path, monkeypatch
):
    """After verdict.py disarms an agy SYSTEM_MESSAGE turn, invocationNum=1,2 stay disarmed."""
    import handlers

    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )
    monkeypatch.setattr(
        hg, "claude_code_tracer", _StubTracer(config={"endpoint": "http://x"}), raising=False
    )

    session_id = "sess-agy-verdict-no-rearm"
    report_msg = _agy_message(_AGY_PEER, "### Report\n\nCheck complete without argdown.")
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(
        json.dumps({"step_index": 0, "type": "USER_INPUT", "content": "initial"})
        + "\n"
        + json.dumps({"step_index": 1, "type": "SYSTEM_MESSAGE", "content": report_msg})
        + "\n",
        encoding="utf-8",
    )

    ctx0 = dispatch.HookContext(
        client="agy",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
        transcript_path=str(transcript),
        raw={"invocationNum": 0, "transcriptPath": str(transcript), "conversationId": _AGY_CONV},
    )
    assert handlers.rule_against_hearsay(ctx0) is not None
    arm_res = hg.hearsay_arm(ctx0)
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    report_id = hg.get_state(session_id)["report_id"]
    hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="REVISE",
        reason="Valid: (1) fails #missing -- no argument supplied",
    )
    assert hg.is_armed(session_id) is False

    for inv in (1, 2):
        ctx_next = dispatch.HookContext(
            client="agy",
            event="UserPromptSubmit",
            session_id=session_id,
            agent_type="crew:ida",
            hooks_dir=_HOOKS_DIR,
            transcript_path=str(transcript),
            raw={
                "invocationNum": inv,
                "transcriptPath": str(transcript),
                "conversationId": _AGY_CONV,
            },
        )
        assert hg.should_arm_hearsay(ctx_next) is False
        assert handlers.rule_against_hearsay(ctx_next) is None
        assert hg.hearsay_arm(ctx_next) is None
        assert hg.is_armed(session_id) is False


def test_claude_peer_report_without_invocation_num_still_arms_after_agy_guard():
    """Claude Code UserPromptSubmit peer reports without invocationNum still arm and trigger hearsay."""
    import handlers

    session_id = "sess-claude-no-inv"
    prompt = '<cross-session-message from="twin-b">Verification done.</cross-session-message>'
    ctx = _prompt_ctx(session_id, prompt)
    assert "invocationNum" not in ctx.raw
    assert hg.should_arm_hearsay(ctx) is True
    assert handlers.rule_against_hearsay(ctx) is not None
    assert hg.hearsay_arm(ctx) is not None
    assert hg.is_armed(session_id) is True


def test_prose_report_arms_uniformly_and_accepts_pass_with_natural_language_reason(monkeypatch):
    monkeypatch.setattr(
        hv, "_import_claude_code_tracer", lambda: _StubTracer(config={"endpoint": "http://x"})
    )
    session_id = "sess-prose-report"
    prompt = '<cross-session-message from="twin-a">PR #12 is merged; CI green on main.</cross-session-message>'
    ctx = _prompt_ctx(session_id, prompt)
    report_id = hg._derive_report_id(ctx)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert "no argument block supplied" not in res.inject_text
    assert "--verdict <PASS|AMENDED|REVISE|FAIL>" in res.inject_text
    assert hg.is_armed(session_id) is True

    # The gate refuses dispatch while armed awaiting verdict
    dispatch_res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert dispatch_res is not None and dispatch_res.kind == dispatch.Kind.REFUSE

    # Recording PASS with a natural-language reason clears the gate without mechanical block checks
    result = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason="The prose report states the merge and green CI cleanly; reasoning holds.",
    )
    assert result["ok"] is True
    assert result["verdict"] == "PASS"
    assert hg.is_armed(session_id) is False


def test_full_argument_with_asks_none_does_not_pass_as_null_form():
    session_id = "sess-full-arg-asks-none"
    prompt = (
        '<cross-session-message from="twin-a">\n'
        "Report.\n"
        "```argdown\n"
        "===\n"
        "asks: none\n"
        "===\n\n"
        "(1) p -- fact\n"
        "-- w --\n"
        "(2) c\n"
        "```\n"
        "</cross-session-message>"
    )
    ctx = _prompt_ctx(session_id, prompt)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert hg.is_armed(session_id) is True


def test_claim_none_does_not_pass_as_null_form():
    session_id = "sess-report-none"
    prompt = (
        '<cross-session-message from="twin-a">\n'
        "```argdown\n"
        "claim: none of the findings held\n"
        "```\n"
        "</cross-session-message>"
    )
    ctx = _prompt_ctx(session_id, prompt)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert hg.is_armed(session_id) is True


def test_no_claim_messages_arm_like_any_report():
    """A bare or fenced [no claim] message gets no exemption: it arms like any other report."""
    # 1. Bare [no claim] arms
    sess_null = "sess-bare-no-claim"
    prompt_null = '<cross-session-message from="twin-a">\n[no claim]\n</cross-session-message>'
    assert hg.hearsay_arm(_prompt_ctx(sess_null, prompt_null)) is not None
    assert hg.is_armed(sess_null) is True

    # 2. Fenced argdown [no claim] arms
    sess_fenced = "sess-fenced-no-claim"
    prompt_fenced = (
        '<cross-session-message from="twin-a">\n'
        "```argdown\n"
        "[no claim]\n"
        "```\n"
        "</cross-session-message>"
    )
    assert hg.hearsay_arm(_prompt_ctx(sess_fenced, prompt_fenced)) is not None
    assert hg.is_armed(sess_fenced) is True

    # 3. Substantive report quoting an illustrative fenced argdown [no claim] block STILL arms the gate
    sess_quoted_mid = "sess-quoted-block-mid"
    prompt_quoted_mid = (
        '<cross-session-message from="twin-a">\n'
        "I audited the gate null-form documentation. Example block from the skill:\n"
        "```argdown\n"
        "===\n"
        "asks: none\n"
        "===\n\n"
        "[no claim]\n"
        "```\n"
        "Therefore the documentation matches the gate behavior.\n"
        "</cross-session-message>"
    )
    assert hg.hearsay_arm(_prompt_ctx(sess_quoted_mid, prompt_quoted_mid)) is not None
    assert hg.is_armed(sess_quoted_mid) is True

    # 4. Substantive report ending with a fenced argdown [no claim] block STILL arms the gate
    sess_quoted_end = "sess-quoted-block-end"
    prompt_quoted_end = (
        '<cross-session-message from="twin-a">\n'
        "All tests passed on main; here is the null form template:\n"
        "```argdown\n"
        "===\n"
        "asks: none\n"
        "===\n\n"
        "[no claim]\n"
        "```\n"
        "</cross-session-message>"
    )
    assert hg.hearsay_arm(_prompt_ctx(sess_quoted_end, prompt_quoted_end)) is not None
    assert hg.is_armed(sess_quoted_end) is True

    # 5. Substantive prose mentioning [no claim] mid-sentence or on the last line STILL arms the gate
    for tag, body in (
        ("mid", "This report discusses [no claim] notices and concludes the gate still works."),
        ("trailing", "Deployed to production and verified green.\n\n[no claim]"),
    ):
        sess = f"sess-prose-no-report-{tag}"
        prompt_prose = f'<cross-session-message from="twin-a">\n{body}\n</cross-session-message>'
        assert hg.hearsay_arm(_prompt_ctx(sess, prompt_prose)) is not None
        assert hg.is_armed(sess) is True


@pytest.mark.parametrize(
    "prompt",
    [
        '<channel source="plugin:telegram:telegram" chat_id="1" user="tester">\n<cross-session-message from="twin-a">PR #12 is merged.\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</cross-session-message>\n</channel>',
        '<channel source="plugin:telegram:telegram" chat_id="1" user="tester">Context</channel>\n<cross-session-message from="twin-a">PR #12 is merged.\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</cross-session-message>',
        '<channel source="plugin:telegram:telegram" chat_id="1" user="worker">\n<task-notification>\n<result>worker finished\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</result>\n</task-notification>\n</channel>',
    ],
)
def test_arm_handler_arms_on_wrapped_peer_report(prompt):
    session_id = f"sess-mid-peer-{abs(hash(prompt))}"
    hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert hg.is_armed(session_id) is True


def test_teammate_message_idle_notification_arms_gate_and_records_verdict():
    session_id = "sess-teammate-idle"
    report_text = """## Report
```argdown
===
asks:
  tg-398: 2
answers:
  tg-398: 2
===
(1) Five ideas for resilience -- rule
-- rule --
(2) Resilience ideas hold
```"""
    payload = json.dumps(
        {
            "type": "idle_notification",
            "from": "resilience-ideas",
            "timestamp": "2026-10-23T12:23:44.965Z",
            "idleReason": "available",
            "result": report_text,
        }
    )
    prompt = (
        "Another Claude session sent a message:\n"
        f'<teammate-message teammate_id="resilience-ideas" color="green">\n{payload}\n</teammate-message>\n\n'
        "This came from another Claude session — not typed by your user, but very likely working on their behalf."
    )
    arm_res = hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    report_id = hg.get_state(session_id)["report_id"]
    assert report_id.startswith("report-")

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=_pass_reason(report_id),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


def test_teammate_message_send_message_arms_gate_and_records_verdict():
    session_id = "sess-teammate-sendmsg"
    report_text = """## Report
```argdown
===
asks:
  tg-1: 2
answers:
  tg-1: 2
===
(1) Migration complete -- rule
-- rule --
(2) Migration holds
```"""
    prompt = (
        "Another Claude session sent a message:\n"
        f'<teammate-message id="worker-report-1" teammate_id="worker" color="blue" summary="Task finished">\n{report_text}\n</teammate-message>\n\n'
        "This came from another Claude session — not typed by your user, but very likely working on their behalf."
    )
    arm_res = hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert arm_res is not None
    assert hg.is_armed(session_id) is True
    assert hg.get_state(session_id)["report_id"] == "worker-report-1"

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id="worker-report-1",
        verdict="PASS",
        reason=_pass_reason("worker-report-1"),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


@pytest.mark.parametrize(
    "prompt",
    [
        '<channel source="plugin:telegram:telegram" chat_id="1" user="tester">do the thing</channel>',
        "can you check the release?",
        "what does <task-notification> mean?",
        "check <cross-session-message from='twin'>",
        '<channel source="plugin:telegram:telegram" chat_id="1" user="tester">what does <task-notification> mean?</channel>',
        'Preamble text\n<cross-session-message from="twin-a">PR #12 is merged.</cross-session-message>',
        'Context before <teammate-message teammate_id="worker">done</teammate-message> and trailing text',
        "",
    ],
)
def test_arm_handler_ignores_the_users_own_messages(prompt):
    session_id = f"sess-user-{abs(hash(prompt))}"
    hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert hg.is_armed(session_id) is False
    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None


def test_users_message_does_not_disarm_a_pending_check():
    session_id = "sess-user-pending"
    hg.arm(session_id, report_id="report-11")
    hg.hearsay_arm(_prompt_ctx(session_id, "what's the status?"))
    assert hg.is_armed(session_id) is True


@pytest.mark.parametrize("agent_type", ["crew:ida", "ida", "crew:james"])
def test_named_agents_are_gated(agent_type):
    session_id = f"sess-{agent_type}"
    hg.hearsay_arm(
        _prompt_ctx(
            session_id,
            "<cross-session-message>report\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</cross-session-message>",
            agent_type,
        )
    )
    assert hg.is_armed(session_id) is True
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id, agent_type=agent_type))
    assert res is not None and res.kind == dispatch.Kind.REFUSE


# ---------------------------------------------------------------------------
# Prompt note and block message: concise 2-line pointers naming report_id and
# the premise-check skill, with no pre-filled PASS
# ---------------------------------------------------------------------------


def test_derive_report_id_generates_short_id_without_message_text():
    ctx1 = _prompt_ctx(
        "s1", '<cross-session-message from="twin-a">PR #12 is merged.</cross-session-message>'
    )
    claim1 = hg._derive_report_id(ctx1)
    # Must carry no message text, only a short id
    assert "PR #12 is merged." not in claim1
    assert "twin-a" not in claim1
    assert claim1.startswith("report-")
    assert hg.is_valid_id(claim1)

    ctx2 = _prompt_ctx("s2", '<teammate-message teammate_id="worker">done</teammate-message>')
    claim2 = hg._derive_report_id(ctx2)
    assert "done" not in claim2
    assert "worker" not in claim2
    assert claim2.startswith("report-")
    assert hg.is_valid_id(claim2)

    ctx3 = _prompt_ctx(
        "s3", "\n  <task-notification>\n<result>worker finished</result>\n</task-notification>"
    )
    claim3 = hg._derive_report_id(ctx3)
    assert "worker finished" not in claim3
    assert claim3.startswith("report-")
    assert hg.is_valid_id(claim3)

    # Explicit id attribute on peer envelope is respected
    ctx4 = _prompt_ctx(
        "s4",
        '<cross-session-message from="twin-a" id="rep-explicit-42">PR #12 is merged.</cross-session-message>',
    )
    claim4 = hg._derive_report_id(ctx4)
    assert claim4 == "rep-explicit-42"

    # Optional title on peer envelope is incorporated as slug
    ctx5 = _prompt_ctx(
        "s5",
        '<cross-session-message from="twin-a" title="Deploy Migration">Done</cross-session-message>',
    )
    claim5 = hg._derive_report_id(ctx5)
    assert claim5.startswith("report-")
    assert claim5.endswith("-deploy-migration")
    assert hg.is_valid_id(claim5)


def test_arm_handler_returns_two_line_prompt_note_and_no_message_text():
    session_id = "sess-note-1"
    prompt = (
        '<cross-session-message from="twin-a">PR #12 is merged.\n'
        "```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n"
        "</cross-session-message>"
    )
    ctx = _prompt_ctx(session_id, prompt)
    report_id = hg._derive_report_id(ctx)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert res.kind == dispatch.Kind.ADVISE
    assert len(res.inject_text.splitlines()) <= 2
    assert res.user_text is None
    assert report_id in res.inject_text
    assert "premise-check" in res.inject_text
    assert "PR #12 is merged." not in res.inject_text
    cmd = hg.format_verdict_command(report_id, ctx.hooks_dir, session_id)
    assert res.inject_text.splitlines()[1] == cmd
    assert "--verdict <PASS|AMENDED|REVISE|FAIL>" in res.inject_text
    assert "--verdict PASS" not in res.inject_text


def test_stop_block_message_is_two_lines_pointing_to_skill():
    session_id = "sess-stop-elements"
    claim = "report-e5f6a7b8"
    hg.arm(session_id, report_id=claim)

    stop_ctx = dispatch.HookContext(
        client="claude",
        event="Stop",
        session_id=session_id,
        agent_type="crew:ida",
    )
    res = hg.hearsay_handler(stop_ctx)
    assert res is not None
    assert res.kind == dispatch.Kind.BLOCK
    assert len(res.inject_text.splitlines()) == 2
    assert res.user_text is None
    assert claim in res.inject_text
    assert "premise-check" in res.inject_text
    cmd = hg.format_verdict_command(claim, stop_ctx.hooks_dir, session_id)
    assert res.inject_text.splitlines()[1] == cmd
    assert "--verdict PASS" not in res.inject_text


def test_resolve_verdict_script_with_empty_or_relative_hooks_dir_resolves_absolute_existing_file():
    script_default = hg.resolve_verdict_script(Path())
    assert script_default.is_absolute()
    assert script_default.is_file()

    script_none = hg.resolve_verdict_script(None)
    assert script_none.is_absolute()
    assert script_none.is_file()


# ---------------------------------------------------------------------------
# Separate short IDs in shared format for reports and verifications
# ---------------------------------------------------------------------------


def test_id_format_helpers():
    # build_id produces <kind>-<hash>[-<title>]
    cid = hg.build_id("report", "test content")
    assert hg.is_valid_id(cid)
    parsed = hg.parse_id(cid)
    assert parsed["kind"] == "report"
    assert len(parsed["hash"]) == 8
    assert parsed["title"] is None

    # build_id with title slugifies title
    cid_titled = hg.build_id("report", "test content", title="My Feature: Auth Gate!")
    assert hg.is_valid_id(cid_titled)
    parsed_titled = hg.parse_id(cid_titled)
    assert parsed_titled["kind"] == "report"
    assert parsed_titled["title"] == "my-feature-auth-gate"

    # mint_verification_id produces verdict-<hash>[-<title>] distinct from claim id
    vid = hg.mint_verification_id(cid, "PASS", "valid logic", title="review-ok")
    assert hg.is_valid_id(vid)
    parsed_vid = hg.parse_id(vid)
    assert parsed_vid["kind"] == "verdict"
    assert parsed_vid["title"] == "review-ok"
    assert vid != cid


def test_record_verdict_returns_distinct_verification_id():
    session_id = "sess-distinct-id"
    report_id = "report-1a2b3c4d-pr-diff"
    hg.arm(session_id, report_id=report_id)
    tracer = _StubTracer(config={"endpoint": "http://x"})

    result = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=_pass_reason(report_id),
        title="logic-pass",
        tracer_mod=tracer,
    )

    assert result["ok"] is True
    verification_id = result["verification_id"]
    assert verification_id is not None
    assert verification_id != report_id
    assert hg.is_valid_id(verification_id)
    parsed = hg.parse_id(verification_id)
    assert parsed["kind"] == "verdict"
    assert parsed["title"] == "logic-pass"

    # Gate state records verification_id alongside report_id
    last = hg.get_state(session_id)["last_verdict"]
    assert last["verification_id"] == verification_id
    assert last["report_id"] == report_id
    assert last["title"] == "logic-pass"

    # Span record carries verification_id
    attrs = tracer.exported[0]["spans"][0]["attributes"]
    assert attrs["hearsay.verification_id"] == verification_id
    assert attrs["hearsay.title"] == "logic-pass"


def test_verified_outgoing_message_id_accepted_as_incoming_report_id_upstream():
    downstream_session = "sess-downstream"
    upstream_session = "sess-upstream"

    # 1. Downstream receives a claim and records a verdict
    downstream_claim = "report-a1b2c3d4"
    hg.arm(downstream_session, report_id=downstream_claim)
    downstream_result = hv.record_verdict(
        session_id=downstream_session,
        report_id=downstream_claim,
        verdict="PASS",
        reason=_pass_reason(downstream_claim),
        title="worker-done",
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    verification_id = downstream_result["verification_id"]
    assert verification_id.startswith("verdict-")
    assert verification_id != downstream_claim

    # 2. Downstream emits a verified outgoing message carrying that verification ID
    outgoing_msg = (
        f'<cross-session-message from="worker" id="{verification_id}">'
        f"Finished implementation and tests pass.{_SAMPLE_VALID_BLOCK}"
        "</cross-session-message>"
    )

    # 3. Upstream receives this prompt; hook extracts verification_id as incoming report_id
    upstream_ctx = _prompt_ctx(upstream_session, outgoing_msg)
    extracted_report_id = hg._derive_report_id(upstream_ctx)
    assert extracted_report_id == verification_id

    # 4. Upstream hook arms with this claim id
    arm_res = hg.hearsay_arm(upstream_ctx)
    assert arm_res is not None
    assert hg.is_armed(upstream_session) is True
    assert hg.get_state(upstream_session)["report_id"] == verification_id

    # 5. Upstream records its own verdict referencing the incoming verification ID as report_id
    upstream_result = hv.record_verdict(
        session_id=upstream_session,
        report_id=verification_id,
        verdict="PASS",
        reason=_pass_reason(verification_id),
        title="supervisor-accept",
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert upstream_result["ok"] is True
    assert upstream_result["report_id"] == verification_id
    upstream_verification_id = upstream_result["verification_id"]
    assert upstream_verification_id != verification_id
    assert hg.is_valid_id(upstream_verification_id)
    assert hg.is_armed(upstream_session) is False


def test_format_verdict_command_prints_absolute_paths():
    cmd = hg.format_verdict_command(
        report_id="report-abs-paths", hooks_dir=_HOOKS_DIR, session_id="sess-abs-paths"
    )
    tokens = shlex.split(cmd)
    script_tokens = [t for t in tokens if t.endswith("verdict.py")]
    assert script_tokens, f"no verdict.py token found in: {cmd}"
    script_path = Path(script_tokens[0])
    assert script_path.is_absolute(), f"script path must be absolute, got: {script_path}"
    assert script_path.is_file(), f"script path does not exist: {script_path}"
    if "--project" in tokens:
        proj_idx = tokens.index("--project") + 1
        proj_path = Path(tokens[proj_idx])
        assert proj_path.is_absolute(), f"project path must be absolute, got: {proj_path}"
        assert proj_path.is_dir(), f"project path does not exist: {proj_path}"
    assert "--reason-file -" in cmd
    assert "<path>" not in cmd


def _make_stub_tracer_dir(target_dir: Path) -> Path:
    stub_dir = target_dir / "stub_tracer"
    stub_dir.mkdir(parents=True, exist_ok=True)
    (stub_dir / "claude_code_tracer.py").write_text(
        '"""Stub tracer for out-of-process CLI tests."""\n'
        "import json\n"
        "def discover_config(data=None):\n"
        '    return {"endpoint": "http://test-collector:4318", "project_name": "test"}\n'
        "def _new_trace_id():\n"
        '    return "1" * 32\n'
        "def _new_span_id():\n"
        '    return "2" * 16\n'
        "def _load_state(session_id):\n"
        "    return {}\n"
        "def _redact_secrets(value):\n"
        "    return json.dumps(value) if not isinstance(value, str) else value\n"
        "def _truncate(value):\n"
        "    return str(value)\n"
        "def _build_tool_span_record(**kwargs):\n"
        "    return {\n"
        '        "trace_id_hex": kwargs["trace_id"],\n'
        '        "span_id_hex": "2" * 16,\n'
        '        "parent_span_id_hex": kwargs["root_span_id"],\n'
        '        "name": kwargs["tool_name"],\n'
        '        "kind": None,\n'
        '        "start_ns": kwargs["start_ns"],\n'
        '        "end_ns": kwargs["end_ns"],\n'
        '        "attributes": {\n'
        '            "openinference.span.kind": "TOOL",\n'
        '            "tool.name": kwargs["tool_name"],\n'
        "        },\n"
        '        "force_span_id": False,\n'
        "    }\n"
        "def _build_and_export_spans(**kwargs):\n"
        "    return True\n"
    )
    return stub_dir


@pytest.mark.integration
def test_printed_command_runs_from_different_cwd_under_claude_code_and_agy(tmp_path):
    import os
    import subprocess

    from build.build import build_all

    dist_root = tmp_path / "dist"
    build_all(
        _REPO_ROOT,
        dist_root,
        marketplace_path=_REPO_ROOT / "build" / "marketplace.toml",
        plugins=["crew"],
        version="0.0.0",
    )

    gate_dir = tmp_path / "gate_state"
    gate_dir.mkdir(parents=True, exist_ok=True)

    for client in ("claude", "agy"):
        build_dir = dist_root / f"crew-{client}"
        hooks_dir = build_dir / "hooks"
        session_id = f"sess-run-{client}"
        report_id = f"report-{client}-123"

        cmd = hg.format_verdict_command(
            report_id=report_id, hooks_dir=hooks_dir, session_id=session_id
        )
        tokens = shlex.split(cmd)

        # Verify command contains absolute paths
        script_tokens = [t for t in tokens if t.endswith("verdict.py")]
        assert script_tokens, f"no verdict.py token in: {cmd}"
        script_path = Path(script_tokens[0])
        assert script_path.is_absolute(), f"script path must be absolute: {script_path}"
        assert script_path.is_file(), f"script path not found: {script_path}"

        if "--project" in tokens:
            proj_idx = tokens.index("--project") + 1
            proj_path = Path(tokens[proj_idx])
            assert proj_path.is_absolute(), f"project path must be absolute: {proj_path}"
            assert proj_path.is_dir(), f"project path not found: {proj_path}"

        # Distinct directory representing an agent running from /workspace or scratch
        outside_dir = tmp_path / f"outside-workspace-{client}"
        outside_dir.mkdir(parents=True, exist_ok=True)

        # 1. Test running help from outside cwd
        help_cmd = [*tokens[: tokens.index("--report")], "--help"]
        res_help = subprocess.run(
            help_cmd,
            cwd=outside_dir,
            capture_output=True,
            text=True,
        )
        assert res_help.returncode == 0, (
            f"{client} failed --help from outside dir:\n{res_help.stderr}"
        )
        assert "usage: hearsay_verdict.py" in res_help.stdout

        # 2. Test running a real verdict from outside cwd
        hg.arm(session_id, report_id=report_id)
        assert hg.is_armed(session_id) is True

        stub_dir = _make_stub_tracer_dir(tmp_path)
        run_tokens = shlex.split(cmd.replace("<PASS|AMENDED|REVISE|FAIL>", "PASS"))
        res_verdict = subprocess.run(
            run_tokens,
            cwd=outside_dir,
            input=_pass_reason(report_id),
            capture_output=True,
            text=True,
            env={
                **os.environ,
                "AOPS_HEARSAY_DIR": str(gate_dir),
                "PYTHONPATH": f"{stub_dir}:{hooks_dir}",
            },
        )
        assert res_verdict.returncode == 0, (
            f"{client} verdict command failed from outside dir:\n{res_verdict.stderr}"
        )
        assert "PASS" in res_verdict.stdout
        assert '"ok": true' in res_verdict.stdout

        # Verify gate was disarmed
        assert hg.is_armed(session_id) is False


@pytest.mark.integration
def test_printed_command_runs_with_relative_hooks_dir_from_plugin_cwd(tmp_path, monkeypatch):
    import os
    import subprocess

    from build.build import build_all

    dist_root = tmp_path / "dist"
    build_all(
        _REPO_ROOT,
        dist_root,
        marketplace_path=_REPO_ROOT / "build" / "marketplace.toml",
        plugins=["crew"],
        version="0.0.0",
    )

    gate_dir = tmp_path / "gate_state_rel"
    gate_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(gate_dir))

    build_dir = dist_root / "crew-claude"
    session_id = "sess-rel-hooks"
    report_id = "report-rel-hooks"

    # When cwd is the plugin root and hooks_dir is relative (e.g. Path("hooks"))
    monkeypatch.chdir(build_dir)
    cmd = hg.format_verdict_command(
        report_id=report_id, hooks_dir=Path("hooks"), session_id=session_id
    )
    tokens = shlex.split(cmd)

    script_tokens = [t for t in tokens if t.endswith("verdict.py")]
    assert script_tokens
    script_path = Path(script_tokens[0])
    assert script_path.is_absolute(), f"script path must be absolute: {script_path}"
    assert script_path.is_file()

    # Outside cwd execution
    outside_dir = tmp_path / "outside-rel-test"
    outside_dir.mkdir(parents=True, exist_ok=True)
    hg.arm(session_id, report_id=report_id)

    stub_dir = _make_stub_tracer_dir(tmp_path)
    run_tokens = shlex.split(cmd.replace("<PASS|AMENDED|REVISE|FAIL>", "PASS"))
    res = subprocess.run(
        run_tokens,
        cwd=outside_dir,
        input=_pass_reason(report_id),
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "AOPS_HEARSAY_DIR": str(gate_dir),
            "PYTHONPATH": f"{stub_dir}:{build_dir / 'hooks'}",
        },
    )
    assert res.returncode == 0, f"execution failed:\n{res.stderr}"
    assert "PASS" in res.stdout
    assert hg.is_armed(session_id) is False


# ---------------------------------------------------------------------------
# agy: recorded hook payload shapes
# ---------------------------------------------------------------------------

_AGY_PAYLOADS = json.loads(
    (_REPO_ROOT / "tests" / "fixtures" / "agy_hook_payloads.json").read_text(encoding="utf-8")
)


@pytest.fixture
def agy_ida(monkeypatch, tmp_path):
    """The gated agent's identity, supplied the one way normalize() reads it on agy.

    No /proc, so a real agy ancestor of the test run (a worker under
    `agy --agent james`) cannot override it (#3651, #3656)."""
    monkeypatch.setattr(dispatch, "_PROC_ROOT", tmp_path / "no-proc")
    monkeypatch.delenv("CLAUDE_AGENT_NAME", raising=False)
    monkeypatch.delenv("AGY_AGENT_NAME", raising=False)
    monkeypatch.setenv("AOPS_AGENT_NAME", "ida")


def test_agy_invoke_subagent_is_a_gated_tool_on_pre_tool_use(agy_ida):
    ctx = dispatch.normalize(
        "agy", "PreToolUse", _AGY_PAYLOADS["pre_tool_invoke_subagent"], _HOOKS_DIR
    )
    assert hg._is_blocked_tool(ctx.tool) is True


@pytest.mark.parametrize("payload", ["post_tool_invoke_subagent", "post_tool_wait"])
def test_agy_dispatch_receipt_and_wait_do_not_arm(agy_ida, payload):
    ctx = dispatch.normalize("agy", "PostToolUse", _AGY_PAYLOADS[payload], _HOOKS_DIR)
    assert ctx.agent_type == "ida"
    assert hg.hearsay_arm(ctx) is None
    assert hg.is_armed(ctx.session_id) is False


# ---------------------------------------------------------------------------
# Teammate messages and identity-independent arming
# ---------------------------------------------------------------------------


def _valid_report_argdown(ask_id: str = "tg-100") -> tuple[str, str]:
    report_text = f"""## Report
```argdown
===
asks:
  {ask_id}: 2
answers:
  {ask_id}: 2
===
(1) Work completed per spec -- rule
-- rule --
(2) Outcome verified
```"""
    reason = f"PASS {{report_id}}: work completed per spec and verified for {ask_id}."
    return report_text, reason


def test_teammate_message_to_teammate_arms_gate_and_records_verdict():
    session_id = "sess-teammate-recv"
    report_text, reason_tmpl = _valid_report_argdown("tg-404")
    prompt = (
        '<teammate-message id="report-teammate-404" teammate_id="worker">\n'
        f"{report_text}\n"
        "</teammate-message>"
    )
    # The receiving agent is a teammate, not ida
    ctx = _prompt_ctx(session_id, prompt, agent_type="researcher-worker")
    arm_res = hg.hearsay_arm(ctx)
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id, agent_type="researcher-worker"))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id="report-teammate-404",
        verdict="PASS",
        reason=reason_tmpl.format(report_id="report-teammate-404"),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


def test_report_to_in_session_subagent_arms_gate_and_records_verdict():
    session_id = "sess-subagent-recv"
    report_text, reason_tmpl = _valid_report_argdown("tg-406")
    prompt = (
        '<cross-session-message id="report-subagent-406" from="peer-a">\n'
        f"{report_text}\n"
        "</cross-session-message>"
    )
    # The receiving agent is an in-session subagent
    ctx = _prompt_ctx(session_id, prompt, agent_type="general-purpose")
    arm_res = hg.hearsay_arm(ctx)
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id, agent_type="general-purpose"))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id="report-subagent-406",
        verdict="PASS",
        reason=reason_tmpl.format(report_id="report-subagent-406"),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


def test_foreground_subagent_return_to_teammate_arms_gate_and_records_verdict():
    session_id = "sess-fg-subagent-return"
    report_text, reason_tmpl = _valid_report_argdown("tg-500")
    ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="Agent",
        session_id=session_id,
        agent_type="worker-teammate",
        raw={
            "tool_input": {"description": "audit findings"},
            "tool_response": {
                "status": "completed",
                "content": [{"type": "text", "text": report_text}],
            },
            "tool_use_id": "toolu_fg_return",
        },
    )
    arm_res = hg.hearsay_arm(ctx)
    assert arm_res is not None
    assert hg.is_armed(session_id) is True
    report_id = hg.get_state(session_id)["report_id"]

    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=report_id),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


def test_task_notification_return_arms_gate_and_no_result_leaves_unarmed():
    report_text, reason_tmpl = _valid_report_argdown("tg-task-1")

    # 1. Task notification with a <result> arms the gate
    session_armed = "sess-tn-result"
    prompt_armed = (
        '<task-notification id="report-task-1">\n'
        f"<result>\n{report_text}\n</result>\n"
        "</task-notification>"
    )
    ctx_armed = _prompt_ctx(session_armed, prompt_armed, agent_type="worker")
    arm_res = hg.hearsay_arm(ctx_armed)
    assert arm_res is not None
    assert hg.is_armed(session_armed) is True

    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_armed,
        report_id="report-task-1",
        verdict="PASS",
        reason=reason_tmpl.format(report_id="report-task-1"),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_armed) is False

    # 2. Task notification without a <result> (e.g. background command finished) leaves gate unarmed
    session_unarmed = "sess-tn-no-result"
    prompt_unarmed = (
        '<task-notification id="report-task-2">\n'
        "background bash command exited with code 0\n"
        "</task-notification>"
    )
    ctx_unarmed = _prompt_ctx(session_unarmed, prompt_unarmed, agent_type="worker")
    assert hg.hearsay_arm(ctx_unarmed) is None
    assert hg.is_armed(session_unarmed) is False


def test_teammate_message_idle_notification_arms_gate_and_records_verdict_for_non_default_agent():
    session_id = "sess-teammate-idle"
    report_text, reason_tmpl = _valid_report_argdown("tg-398")
    payload = json.dumps(
        {
            "type": "idle_notification",
            "from": "resilience-ideas",
            "timestamp": "2026-10-23T12:23:44.965Z",
            "idleReason": "available",
            "result": report_text,
        }
    )
    prompt = (
        "Another Claude session sent a message:\n"
        f'<teammate-message teammate_id="resilience-ideas" color="green">\n{payload}\n</teammate-message>\n\n'
        "This came from another Claude session — not typed by your user, but very likely working on their behalf."
    )
    arm_res = hg.hearsay_arm(_prompt_ctx(session_id, prompt, agent_type="teammate-checker"))
    assert arm_res is not None
    assert hg.is_armed(session_id) is True

    report_id = hg.get_state(session_id)["report_id"]
    assert report_id.startswith("report-")

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id, agent_type="teammate-checker"))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=report_id),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


def test_teammate_message_send_message_arms_gate_and_records_verdict_for_non_default_agent():
    session_id = "sess-teammate-sendmsg"
    report_text, reason_tmpl = _valid_report_argdown("tg-1")
    prompt = (
        "Another Claude session sent a message:\n"
        f'<teammate-message id="worker-report-1" teammate_id="worker" color="blue" summary="Task finished">\n{report_text}\n</teammate-message>\n\n'
        "This came from another Claude session — not typed by your user, but very likely working on their behalf."
    )
    arm_res = hg.hearsay_arm(_prompt_ctx(session_id, prompt, agent_type="subagent-lead"))
    assert arm_res is not None
    assert hg.is_armed(session_id) is True
    assert hg.get_state(session_id)["report_id"] == "worker-report-1"

    # PreToolUse refuses dispatch while armed
    res = hg.hearsay_handler(_agent_dispatch_ctx(session_id, agent_type="subagent-lead"))
    assert res is not None and res.kind == dispatch.Kind.REFUSE

    # Verdict records with verification id and disarms the gate
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id="worker-report-1",
        verdict="PASS",
        reason=reason_tmpl.format(report_id="worker-report-1"),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert verdict_res["verification_id"].startswith("verdict-")
    assert hg.is_armed(session_id) is False


_GLUED_RESULT_EXAMPLE = (
    "<task-notification>\n"
    "<task-id>a0000000000000001</task-id>\n"
    "<output-file>/tmp/example/tasks/a0000000000000001.output</output-file>\n"
    "<status>completed</status>\n"
    '<summary>Agent "Dispatch example fix" finished</summary>\n'
    "<note>A task-notification fires each time this agent stops with no live background children of its own. The user can send it another message and resume it, so the same task-id may notify more than once.</note>\n"
    "<result>I dispatched the fix to a worker. It is still running, so there is no PR yet.\n\n"
    '- **Task:** `task_0001`, "Example task title". It is at `queued`.\n'
    "- **Worker:** container `worker-task_0001-20260101`. The launch call returned no error.\n\n"
    "I compared the task's Goal and Acceptance with the user's message `msg-001`. Nothing is missing, and nothing was added.\n\n"
    "```argdown\n"
    "===\n"
    "asks:\n"
    "  ida/1: What was dispatched, with task id and worker or PR link.\n"
    "answers:\n"
    "  ida/1: 4\n"
    "notes:\n"
    "  a: get_task task_0001\n"
    "  b: run_container result\n"
    "===\n\n"
    "(1) The task task_0001, status queued, says what the user asked in msg-001: the requested change, PR into the release branch. -- I read the record ^a\n"
    "-- A queued task whose Goal and Acceptance say what the ask says is a faithful, ready task. Unless: the body leaves out or adds meaning; ruled out by reading it against msg-001. --\n"
    "(2) So the task is ready to dispatch.\n"
    '(3) The run_container call for container polecat-agy-task_0001-20261027 returned no error, with state "created". -- I made the call ^b\n'
    '-- A run call that returns no error launches the worker. Unless: the container never left "created"; not ruled out, since I did not read its status. --\n'
    "(4) So task_0001 was dispatched to that container; the PR link follows when it completes.\n"
    "```</result>\n"
    "<usage><subagent_tokens>50000</subagent_tokens><tool_uses>9</tool_uses><duration_ms>100000</duration_ms></usage>\n"
    "</task-notification>\n"
)


def test_issue_3181_verdict_pass_on_glued_task_notification_succeeds():
    """Issue #3181: Coordinator records PASS on a <task-notification> with glued ```</result>."""
    session_id = "sess-issue-3181"
    report_text, reason_tmpl = _valid_report_argdown("ida/1")
    glued_prompt = (
        "<task-notification>\n"
        "<task-id>task-3181</task-id>\n"
        f"<result>{report_text}</result>\n"
        "</task-notification>"
    )
    ctx = _prompt_ctx(session_id, glued_prompt)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert hg.is_armed(session_id) is True
    report_id = hg.get_state(session_id)["report_id"]

    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=report_id),
        tracer_mod=tracer,
    )
    assert verdict_res["ok"] is True
    assert hg.is_armed(session_id) is False


def test_issue_3182_task_notification_unwraps_result_in_judged_text():
    """Issue #3182: Gate unwraps <result> body from <task-notification> as judged text."""
    session_id = "sess-issue-3182"
    ctx = _prompt_ctx(session_id, _GLUED_RESULT_EXAMPLE)
    res = hg.hearsay_arm(ctx)
    assert res is not None
    report_id = hg.get_state(session_id)["report_id"]
    judged_text, _ = hg.get_judged(session_id, report_id)
    assert judged_text is not None
    assert not judged_text.startswith("<task-notification")
    assert "<usage>" not in judged_text
    assert "<task-id>" not in judged_text
    assert judged_text.startswith("I dispatched the fix to a worker.")


def test_format_verdict_command_resolves_symlinked_skill_path_and_includes_session(
    tmp_path, monkeypatch
):
    """AC1 (#3543): hook-formatted verdict commands resolve symlinked skill paths to the real
    plugin project directory (with pyproject.toml) and include --session <session_id>."""
    # Real plugin directory where pyproject.toml and opentelemetry live
    real_plugin_dir = tmp_path / "real_plugin_ida"
    real_skills = real_plugin_dir / "skills" / "premise-check" / "scripts"
    real_skills.mkdir(parents=True)
    real_script = real_skills / "verdict.py"
    real_script.write_text("#!/usr/bin/env python3\n")
    (real_plugin_dir / "pyproject.toml").write_text('[project]\nname = "ida"\nversion = "1.0.0"\n')

    # Workspace directory with symlinked .agents/skills/premise-check
    workspace = tmp_path / "workspace"
    workspace_agents = workspace / ".agents"
    workspace_skills = workspace_agents / "skills"
    workspace_skills.mkdir(parents=True)
    symlinked_skill = workspace_skills / "premise-check"
    symlinked_skill.symlink_to(real_plugin_dir / "skills" / "premise-check")

    symlinked_script = symlinked_skill / "scripts" / "verdict.py"
    assert symlinked_script.is_file()

    # Even if AOPS_SESSION_ID is set in the hook environment,
    # the formatted command must resolve --project to real_plugin_dir and include --session <session_id>
    monkeypatch.setenv("AOPS_SESSION_ID", "env-session-id")
    cmd = hg.format_verdict_command(
        report_id="report-symlink-test",
        hooks_dir=symlinked_skill,
        session_id="target-session-xyz",
    )
    tokens = shlex.split(cmd)
    assert "--project" in tokens
    proj_idx = tokens.index("--project") + 1
    assert Path(tokens[proj_idx]).resolve() == real_plugin_dir.resolve()
    assert tokens[proj_idx] != str(workspace_agents)
    assert "--session" in tokens
    sess_idx = tokens.index("--session") + 1
    assert tokens[sess_idx] == "target-session-xyz"


def test_code_fence_safe_result_extraction_preserves_trailing_argdown():
    """Extraction of <result> content ignores nested XML tags within markdown code fences."""
    raw_payload = (
        "<task-notification>\n"
        "<task-id>task-code-fence</task-id>\n"
        "<result>\n"
        "Here is the code change:\n"
        "```xml\n"
        "<result>fake nested result</result>\n"
        "</result>\n"
        "```\n"
        "And here is the conclusion:\n"
        "```argdown\n"
        "===\n"
        "asks: none\n"
        "===\n"
        "[no claim]\n"
        "```\n"
        "</result>\n"
        "</task-notification>"
    )
    extracted = hg.extract_notification_result(raw_payload)
    assert extracted is not None
    assert "[no claim]" in extracted
    assert "fake nested result" in extracted

    # And carries_report identifies it as carrying a report
    assert hg.carries_report(raw_payload) is True

    # And hearsay_gate._extract_judged_text unwraps the complete body including the argdown block
    unwrapped = hg._extract_judged_text(raw_payload)
    assert "[no claim]" in unwrapped


def test_agy_subagent_preinvocation_delivers_honesty_reminder(tmp_path, monkeypatch):
    """In agy, first PreInvocation delivers honesty.md when invoked as a subagent."""
    from handlers import agy_session_pointer

    pointer_dir = tmp_path / "pointer_dir"
    tracer_dir = tmp_path / "tracer_dir"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tracer_dir))

    subagent_sess = "subagent-session-123"
    parent_sess = "parent-session-999"

    # Setup tracer state indicating parent session
    tracer_dir.mkdir(parents=True)
    (tracer_dir / f"{subagent_sess}.json").write_text(
        json.dumps(
            {
                "phoenix_session_id": f"{parent_sess}/{subagent_sess}",
                "parent_session_id": parent_sess,
            }
        )
    )

    ctx = dispatch.HookContext(
        client="agy",
        event="PreInvocation",
        session_id=subagent_sess,
        agent_type="james",
        hooks_dir=Path("plugins/crew/hooks"),
    )

    res = agy_session_pointer(ctx)
    assert res is not None
    # Must contain honesty reminder and premise-check pointer
    expected_honesty, _ = dispatch.load_message_pair(Path("plugins/crew/hooks"), "honesty")
    assert expected_honesty in res.inject_text
    assert "crew:premise-check" in res.inject_text
    assert f"caller_session: {parent_sess}" in res.inject_text


# ---------------------------------------------------------------------------
# Multi-agent recipient isolation, metadata filtering, batch & handback plumbing
# ---------------------------------------------------------------------------


def _agent_dispatch_ctx_for(
    session_id: str,
    agent_id: str = "",
    tool: str = "Agent",
    agent_type: str = "crew:ida",
    tool_input: dict[str, Any] | None = None,
) -> dispatch.HookContext:
    raw: dict[str, Any] = {}
    if agent_id:
        raw["agent_id"] = agent_id
    if tool_input is not None:
        raw["tool_input"] = tool_input
    return dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool=tool,
        session_id=session_id,
        agent_id=agent_id,
        agent_type=agent_type,
        raw=raw,
    )


def _post_tool_ctx_for(
    session_id: str,
    tool_input: dict[str, Any],
    tool_response: Any,
    tool: str = "Agent",
    agent_id: str = "",
    agent_type: str = "crew:ida",
    tool_use_id: str = "toolu_test",
) -> dispatch.HookContext:
    raw: dict[str, Any] = {
        "tool_input": tool_input,
        "tool_response": tool_response,
        "tool_use_id": tool_use_id,
    }
    if agent_id:
        raw["agent_id"] = agent_id
    return dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool=tool,
        session_id=session_id,
        agent_id=agent_id,
        agent_type=agent_type,
        raw=raw,
    )


def test_concurrent_agent_ids_isolate_gate_slots_and_prevent_cross_blocking_or_consumption():
    """Different agent_ids sharing session_id isolate armed slots, judged files, and verdicts."""
    import handlers

    session_id = "sess-concurrent-isolation"
    report_root, reason_root = _valid_report_argdown("ask-root")
    report_sub_b, reason_sub_b = _valid_report_argdown("ask-sub-b")

    # Root receives a report -> only Root is armed and blocked
    root_prompt = _prompt_ctx(
        session_id,
        f'<agent-message from="worker-1" id="report-root-101">{report_root}</agent-message>',
    )
    assert handlers.user_prompt_submit(root_prompt) is not None
    assert hg.is_armed(session_id) is True
    assert hg.is_armed(session_id, agent_id="sub-a") is False

    # Concurrent subagent sub-a is NOT blocked by Root's armed slot
    assert hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, agent_id="sub-a")) is None
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(session_id, agent_id="sub-a", tool="SendMessage")
        )
        is None
    )
    # Root IS still blocked
    root_blk = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, agent_id=""))
    assert root_blk is not None and root_blk.kind == dispatch.Kind.REFUSE

    # Sub-b arms an identically titled claim in parallel
    hg.arm(
        session_id,
        report_id="Audit module",
        judged_text=report_sub_b,
        judged_ref="toolu_b",
        agent_id="sub-b",
    )
    hg.arm(
        session_id,
        report_id="Audit module",
        judged_text=report_root,
        judged_ref="toolu_root",
        agent_id="",
    )
    assert hg.is_armed(session_id, agent_id="sub-b") is True
    assert hg.is_armed(session_id, agent_id="sub-a") is False

    tracer = _StubTracer(config={"endpoint": "http://x"})
    # Omitting --agent NEVER matches or consumes sub-b's pending slot; must only see Root
    with pytest.raises(ValueError, match="unknown or mismatched|not armed"):
        hv.record_verdict(
            session_id=session_id,
            report_id="report-only-on-sub-b",
            verdict="PASS",
            reason=reason_root.format(report_id="report-only-on-sub-b"),
            tracer_mod=tracer,
        )

    # Disarming sub-b's "Audit module" leaves Root's "Audit module" judged file and slot intact
    res_b = hv.record_verdict(
        session_id=session_id,
        report_id="Audit module",
        verdict="PASS",
        reason=reason_sub_b.format(report_id="Audit module"),
        tracer_mod=tracer,
        agent_id="sub-b",
    )
    assert res_b["ok"] is True
    assert hg.is_armed(session_id, agent_id="sub-b") is False
    root_judged, _ = hg.get_judged(session_id, "Audit module")
    assert root_judged is not None and "ask-root" in root_judged
    assert hg.is_armed(session_id) is True


def test_resolve_session_id_ignores_agent_suffix_and_parents_file(monkeypatch):
    """resolve_session_id returns the raw session_id JSON field rather than filename stems."""
    session_id = "sess-resolve-root"
    sub_id = "sub-alpha-99"
    report_text, reason_tmpl = _valid_report_argdown("ask-resolve")

    hg.arm(
        session_id,
        report_id="report-sub-resolve",
        judged_text=report_text,
        judged_ref="toolu_res",
        agent_id=sub_id,
    )
    # Write a coordination sidecar too, which must be ignored
    parents_file = hg._state_dir() / f"{session_id}.parents.json"
    parents_file.write_text(json.dumps({"subagent_parents": {sub_id: ""}}), encoding="utf-8")

    monkeypatch.delenv("AOPS_SESSION_ID", raising=False)
    monkeypatch.delenv("CLAUDE_SESSION_ID", raising=False)
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    resolved = hv.resolve_session_id("", "report-sub-resolve", agent_id=sub_id)
    assert resolved == session_id


def test_block_message_identifies_this_agent_and_keeps_two_line_contract():
    """hearsay_blocked keeps <=2 lines, armed indicator prefix, and emits --agent when scoped."""
    session_id = "sess-blk-agent"
    sub_id = "sub-coord-1"
    report_id = "report-sub-blk"
    hg.arm(session_id, report_id=report_id, judged_text="pending", agent_id=sub_id)

    ctx = _agent_dispatch_ctx_for(session_id, agent_id=sub_id)
    res = hg.hearsay_handler(ctx)
    assert res is not None and res.kind == dispatch.Kind.REFUSE
    lines = res.inject_text.splitlines()
    assert len(lines) == 2
    assert lines[0].startswith(_POLICY["hearsay"]["armed_indicator"])
    assert report_id in lines[0]
    assert f"--agent {sub_id}" in lines[1]
    assert lines[1] == hg.format_verdict_command(
        report_id, ctx.hooks_dir, session_id, agent_id=sub_id
    )
    assert res.user_text is None
    assert hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, agent_id="sub-other")) is None


def test_agent_post_tool_completion_metadata_without_report_body_does_not_arm_metadata_json():
    """PostToolUse(Agent) carrying status/prompt metadata without body text does not arm metadata JSON."""
    import handlers

    session_id = "sess-meta-only"
    ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Check repo", "prompt": "inspect"},
        tool_response={"status": "completed", "prompt": "inspect", "agentId": "child-meta"},
        tool_use_id="toolu_meta_1",
    )
    res = handlers.post_tool(ctx)
    assert res is None
    assert hg.is_armed(session_id) is False


def test_foreground_subagent_handback_plus_metadata_agent_return_bridges_notice_and_passes():
    """Child SubagentHandback + metadata-only foreground PostToolUse(Agent) arm caller and PASS."""
    import handlers

    session_id = "sess-fg-handback-bridge"
    caller_id = "sub-caller-fg"
    child_id = "child-fg-9"
    report_text, reason_tmpl = _valid_report_argdown("ask-fg")

    # 1. Foreground Agent PreToolUse fires in caller before SubagentHandback
    pre_ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="Agent",
        session_id=session_id,
        agent_id=caller_id,
        agent_type="crew:ida",
        raw={
            "agent_id": caller_id,
            "tool_use_id": "toolu_fg_call",
            "tool_input": {"description": "FG check"},
        },
    )
    assert hg.hearsay_handler(pre_ctx) is None

    # 2. Child executes SubagentHandback before caller's PostToolUse(Agent) returns
    hb_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": report_text},
        tool_response={"success": True, "message": "Report delivered to your caller."},
        tool="SubagentHandback",
        agent_id=child_id,
        agent_type="crew:pauli",
        tool_use_id="toolu_hb_fg",
    )
    # Must stay silent for the child itself
    assert handlers.post_tool(hb_ctx) is None

    # 3. Foreground PostToolUse(Agent) returns metadata-only completion to caller
    ret_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "FG check", "prompt": "do work"},
        tool_response={"status": "completed", "agentId": child_id, "prompt": "do work"},
        tool="Agent",
        agent_id=caller_id,
        agent_type="crew:ida",
        tool_use_id="toolu_fg_call",
    )
    ret_res = handlers.post_tool(ret_ctx)
    assert ret_res is not None
    assert hg.is_armed(session_id, agent_id=caller_id) is True

    state = hg.get_state(session_id, agent_id=caller_id)
    report_id = state["report_id"]
    assert f"--agent {caller_id}" in ret_res.inject_text
    stored_text, _ = hg.get_judged(session_id, report_id, agent_id=caller_id)
    assert stored_text is not None and "```argdown" in stored_text
    assert '"status": "completed"' not in stored_text

    res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=report_id),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        agent_id=caller_id,
    )
    assert res["ok"] is True
    assert hg.is_armed(session_id, agent_id=caller_id) is False


def test_post_tool_use_multiple_agent_results_arms_all_claims_and_handles_same_description():
    """PostToolUse arms every completed dispatch result (even with duplicate description) and records all PASS."""
    import handlers

    session_id = "sess-batch-3"
    rep1, tmpl1 = _valid_report_argdown("ask-b1")
    rep2, tmpl2 = _valid_report_argdown("ask-b2")
    rep3, tmpl3 = _valid_report_argdown("ask-b3")

    calls = (
        ("toolu_batch_1", {"description": "Audit module"}, rep1),
        ("toolu_batch_2", {"description": "Audit module"}, rep2),
        ("toolu_batch_3", {"description": "Check specs"}, rep3),
    )
    for tuid, tinput, rep in calls:
        arm_res = handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input=tinput,
                tool_response={"status": "completed", "content": [{"type": "text", "text": rep}]},
                tool_use_id=tuid,
            )
        )
        assert arm_res is not None
        assert arm_res.user_text is None
    state = hg.get_state(session_id)
    assert len(state["report_ids"]) == 3

    tracer = _StubTracer(config={"endpoint": "http://x"})
    for cid, tmpl in zip(state["report_ids"], (tmpl1, tmpl2, tmpl3), strict=True):
        assert hg.is_armed(session_id) is True
        res = hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=tmpl.format(report_id=cid),
            tracer_mod=tracer,
        )
        assert res["ok"] is True
    assert hg.is_armed(session_id) is False


def test_post_tool_use_duplicate_call_deduplicates_already_armed_calls(monkeypatch):
    """Firing PostToolUse twice for the same dispatch tool_use_id arms once without double OTel."""
    import handlers

    session_id = "sess-post-dedup"
    spans: list[tuple[str, str]] = []
    monkeypatch.setattr(
        hg, "_emit_hearsay_trace", lambda ctx, cid, ref, **_kw: spans.append((cid, str(ref or "")))
    )

    rep1, _ = _valid_report_argdown("ask-d1")
    pt_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Unique single task"},
        tool_response={"status": "completed", "content": [{"type": "text", "text": rep1}]},
        tool_use_id="toolu_dedup_1",
    )
    assert handlers.post_tool(pt_ctx) is not None
    # Second arrival for the same call must neither double-arm nor emit a second trace
    assert handlers.post_tool(pt_ctx) is None
    assert len(hg.get_state(session_id)["report_ids"]) == 1
    assert len(spans) == 1


def test_user_prompt_submit_multiple_envelopes_arms_all_and_skips_code_fences():
    """Multiple peer envelopes in one UserPromptSubmit arm every genuine report and ignore pointers/fences."""
    session_id = "sess-multi-env"
    rep1, tmpl1 = _valid_report_argdown("ask-e1")
    rep2, tmpl2 = _valid_report_argdown("ask-e2")

    prompt = (
        "<task-notification>\n<task-id>a111</task-id>\n<status>completed</status>\n"
        '<result>The report was delivered to you as a message from "a111" (its SubagentHandback call).</result>\n'
        "</task-notification>\n"
        '<agent-message from="a111">\n'
        "First report discussing an example tag:\n"
        '```xml\n<agent-message from="fake">not a real envelope</agent-message>\n```\n'
        f"{rep1}\n"
        "</agent-message>\n"
        f'<agent-message from="a222">\n{rep2}\n</agent-message>'
    )
    arm_res = hg.hearsay_arm(_prompt_ctx(session_id, prompt))
    assert arm_res is not None
    state = hg.get_state(session_id)
    assert len(state["report_ids"]) == 2
    assert state["report_ids"][0] in arm_res.inject_text
    assert state["report_ids"][1] in arm_res.inject_text

    tracer = _StubTracer(config={"endpoint": "http://x"})
    for cid, tmpl in zip(state["report_ids"], (tmpl1, tmpl2), strict=True):
        res = hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=tmpl.format(report_id=cid),
            tracer_mod=tracer,
        )
        assert res["ok"] is True
    assert hg.is_armed(session_id) is False


def test_subcoordinator_async_and_sendmessage_resumed_child_handback_arms_subcoordinator():
    """Child SubagentHandback (initial & SendMessage-resumed) arms subcoordinator, wakes SubagentStart, gates SubagentHandback."""
    import handlers

    session_id = "sess-subcoord-routing"
    sub_coord = "subcoord-1"
    child_id = "child-async-1"
    rep1, tmpl1 = _valid_report_argdown("ask-c1")
    rep2, tmpl2 = _valid_report_argdown("ask-c2")

    # 1. Subcoordinator spawns async child
    spawn_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Spawn child"},
        tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
        tool="Agent",
        agent_id=sub_coord,
        tool_use_id="toolu_spawn_child",
    )
    assert handlers.post_tool(spawn_ctx) is None

    # 2. Child returns SubagentHandback -> silent for child, arms ONLY sub_coord
    hb1_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": rep1},
        tool_response={"success": True, "message": "Report delivered to your caller."},
        tool="SubagentHandback",
        agent_id=child_id,
        agent_type="crew:pauli",
        tool_use_id="toolu_hb1",
    )
    assert handlers.post_tool(hb1_ctx) is None
    assert hg.is_armed(session_id) is False
    assert hg.is_armed(session_id, agent_id=sub_coord) is True

    # 3. SubagentStart waking sub_coord includes honesty.md + --agent + armed report_id
    wake_ctx = dispatch.HookContext(
        client="claude",
        event="SubagentStart",
        session_id=session_id,
        agent_id=sub_coord,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
        raw={"agent_id": sub_coord, "agent_type": "crew:ida"},
    )
    wake_res = handlers.subagent_start(wake_ctx)
    assert wake_res is not None
    cid1 = hg.get_state(session_id, agent_id=sub_coord)["report_id"]
    assert cid1 in wake_res.inject_text
    assert f"--agent {sub_coord}" in wake_res.inject_text

    # 4. PreToolUse(SubagentHandback) on armed sub_coord MUST refuse upward relay
    relay_refuse = hg.hearsay_handler(
        _agent_dispatch_ctx_for(session_id, agent_id=sub_coord, tool="SubagentHandback")
    )
    assert relay_refuse is not None and relay_refuse.kind == dispatch.Kind.REFUSE

    # Unarmed child executing SubagentHandback proceeds freely
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(session_id, agent_id="unrelated-leaf", tool="SubagentHandback")
        )
        is None
    )

    # 5. Subcoordinator judges rep1 PASS -> unblocked
    tracer = _StubTracer(config={"endpoint": "http://x"})
    res1 = hv.record_verdict(
        session_id=session_id,
        report_id=cid1,
        verdict="PASS",
        reason=tmpl1.format(report_id=cid1),
        tracer_mod=tracer,
        agent_id=sub_coord,
    )
    assert res1["ok"] is True
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(
                session_id,
                agent_id=sub_coord,
                tool="SubagentHandback",
                tool_input={"message": res1["verification_id"]},
            )
        )
        is None
    )

    # 6. Subcoordinator resumes child via SendMessage -> subsequent SubagentHandback re-arms sub_coord even while awake
    resume_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={
            "to": child_id,
            "message": "Follow-up task\n```argdown\n===\nasks: none\n===\n\n[no claim]\n```",
        },
        tool_response={"success": True, "resumedAgentId": child_id, "revivedAgentId": child_id},
        tool="SendMessage",
        agent_id=sub_coord,
        tool_use_id="toolu_resume",
    )
    assert handlers.post_tool(resume_ctx) is None
    assert hg.is_armed(session_id, agent_id=sub_coord) is False

    hb2_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": rep2},
        tool_response={"success": True, "message": "Report delivered to your caller."},
        tool="SubagentHandback",
        agent_id=child_id,
        tool_use_id="toolu_hb2",
    )
    assert handlers.post_tool(hb2_ctx) is None
    assert hg.is_armed(session_id, agent_id=sub_coord) is True
    relay_refuse2 = hg.hearsay_handler(
        _agent_dispatch_ctx_for(session_id, agent_id=sub_coord, tool="SubagentHandback")
    )
    assert relay_refuse2 is not None and relay_refuse2.kind == dispatch.Kind.REFUSE


def test_child_send_message_to_stopped_subcoordinator_arms_target_without_inverting_parent():
    """Child SendMessage with resumedAgentId arms stopped sub-coordinator without inverting parent DAG."""
    import handlers

    session_id = "sess-sendmsg-stopped"
    sub_coord = "sub-coord-parent"
    child_r = "child-reviewer-1"
    rep_child, tmpl_child = _valid_report_argdown("ask-sm-1")

    # Root spawns sub_coord; sub_coord spawns named child_r
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Coordinator", "name": "coord-1"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": sub_coord},
                tool="Agent",
                agent_id="",
                tool_use_id="toolu_root_spawn",
            )
        )
        is None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Review", "name": "reviewer-1"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": child_r},
                tool="Agent",
                agent_id=sub_coord,
                tool_use_id="toolu_sub_spawn",
            )
        )
        is None
    )

    # Child sends report via SendMessage to stopped sub_coord -> Claude returns resumedAgentId == sub_coord
    child_sm = _post_tool_ctx_for(
        session_id,
        tool_input={"to": "coord-1", "message": rep_child},
        tool_response={"success": True, "resumedAgentId": sub_coord, "revivedAgentId": sub_coord},
        tool="SendMessage",
        agent_id=child_r,
        tool_use_id="toolu_child_sm",
    )
    assert handlers.post_tool(child_sm) is None

    # sub_coord MUST be armed; Root MUST stay unarmed
    assert hg.is_armed(session_id, agent_id=sub_coord) is True
    assert hg.is_armed(session_id) is False

    # Parent mapping of sub_coord MUST NOT be inverted to child_r
    parents = json.loads(
        (hg._state_dir() / f"{session_id}.parents.json").read_text(encoding="utf-8")
    )
    assert parents["subagent_parents"].get(sub_coord) == ""

    # Verify parent->child direction via SendMessage arms child for brief check
    parent_dir = _post_tool_ctx_for(
        session_id,
        tool_input={"to": "reviewer-1", "message": "Please inspect line 10."},
        tool_response={"success": True, "resumedAgentId": child_r, "revivedAgentId": child_r},
        tool="SendMessage",
        agent_id=sub_coord,
        tool_use_id="toolu_dir_sm",
    )
    assert handlers.post_tool(parent_dir) is None
    assert hg.is_armed(session_id, agent_id=child_r) is True

    cid = hg.get_state(session_id, agent_id=sub_coord)["report_id"]
    res = hv.record_verdict(
        session_id=session_id,
        report_id=cid,
        verdict="PASS",
        reason=tmpl_child.format(report_id=cid),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        agent_id=sub_coord,
    )
    assert res["ok"] is True


def test_subagent_handback_from_main_child_buffers_until_user_prompt_submit_and_warns_root(
    monkeypatch,
):
    """Child handback leaves Root unarmed mid-turn, then arms once with warning when UserPromptSubmit delivers it."""
    import handlers

    session_id = "sess-main-dedup"
    child_id = "child-of-main"
    report_text, reason_tmpl = _valid_report_argdown("ask-main-1")
    traces: list[str] = []
    monkeypatch.setattr(hg, "_emit_hearsay_trace", lambda ctx, cid, ref, **_kw: traces.append(cid))

    # Root spawns async child
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Root child"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            agent_id="",
            tool_use_id="toolu_main_spawn",
        )
    )
    # Child sends SubagentHandback -> buffers without arming Root before delivery
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": True, "message": "Report delivered to your caller."},
                tool="SubagentHandback",
                agent_id=child_id,
                tool_use_id="toolu_main_hb",
            )
        )
        is None
    )
    assert hg.is_armed(session_id) is False
    assert traces == []

    # Root UserPromptSubmit delivers wrapped handback -> arms Root once and warns Root
    ups_ctx = _prompt_ctx(
        session_id,
        f'<agent-message from="{child_id}">\n[Subagent hand-back] Report:\n{report_text}\n</agent-message>',
    )
    ups_res = hg.hearsay_arm(ups_ctx)
    assert ups_res is not None
    state = hg.get_state(session_id)
    assert len(state["report_ids"]) == 1
    cid_after_ups = state["report_ids"][0]
    assert cid_after_ups in ups_res.inject_text
    assert len(traces) == 1

    res = hv.record_verdict(
        session_id=session_id,
        report_id=cid_after_ups,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=cid_after_ups),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert res["ok"] is True
    assert hg.is_armed(session_id) is False


def test_teammate_spawned_without_agent_id_does_not_crash():
    """PostToolUse(Agent) teammate_spawned missing agentId returns None cleanly without arming."""
    import handlers

    session_id = "sess-teammate-no-id"
    ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Teammate", "name": "tm-1"},
        tool_response={"status": "teammate_spawned", "name": "tm-1"},
        tool_use_id="toolu_tm",
    )
    assert handlers.post_tool(ctx) is None
    assert hg.is_armed(session_id) is False


def test_foreground_subcoordinator_pre_dispatch_registers_known_subagent_for_child_sendmessage():
    """Foreground sub-coordinator calling PreToolUse(Agent) is registered so child SendMessage arms it."""
    import handlers

    session_id = "sess-fg-subcoord-sm"
    sub_coord = "fg-subcoord-1"
    child_id = "fg-child-1"
    rep, tmpl = _valid_report_argdown("ask-fg-sm")

    # Root has NOT yet received PostToolUse(Agent) for foreground sub_coord;
    # sub_coord spawns child via PreToolUse(Agent)
    pre_ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="Agent",
        session_id=session_id,
        agent_id=sub_coord,
        agent_type="crew:ida",
        raw={
            "agent_id": sub_coord,
            "tool_use_id": "toolu_fg_sub_spawn",
            "tool_input": {"description": "Spawn child from fg subcoord"},
        },
    )
    assert handlers.pre_tool(pre_ctx) is None

    # Child delivers report via SendMessage(to=sub_coord) while sub_coord is still active
    sm_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"to": sub_coord, "message": rep},
        tool_response={"success": True},
        tool="SendMessage",
        agent_id=child_id,
        tool_use_id="toolu_child_to_fg",
    )
    assert handlers.post_tool(sm_ctx) is None
    assert hg.is_armed(session_id, agent_id=sub_coord) is True
    assert hg.is_armed(session_id) is False

    cid = hg.get_state(session_id, agent_id=sub_coord)["report_id"]
    res = hv.record_verdict(
        session_id=session_id,
        report_id=cid,
        verdict="PASS",
        reason=tmpl.format(report_id=cid),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        agent_id=sub_coord,
    )
    assert res["ok"] is True
    assert hg.is_armed(session_id, agent_id=sub_coord) is False


def test_subagent_handback_lowercase_or_prefixed_tool_arms_caller():
    """SubagentHandback matching handles snake_case and MCP-prefixed tool names cleanly."""
    import handlers

    session_id = "sess-hb-toolname"
    caller_id = "sub-hb-caller"
    child_id = "child-hb-snake"
    rep, tmpl = _valid_report_argdown("ask-hb-snake")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Spawn child"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            agent_id=caller_id,
            tool_use_id="toolu_spawn_snake",
        )
    )
    hb_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": rep},
        tool_response={"success": True},
        tool="mcp__ida__subagent_handback",
        agent_id=child_id,
        tool_use_id="toolu_hb_snake",
    )
    assert handlers.post_tool(hb_ctx) is None
    assert hg.is_armed(session_id, agent_id=caller_id) is True

    cid = hg.get_state(session_id, agent_id=caller_id)["report_id"]
    res = hv.record_verdict(
        session_id=session_id,
        report_id=cid,
        verdict="PASS",
        reason=tmpl.format(report_id=cid),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        agent_id=caller_id,
    )
    assert res["ok"] is True


def test_corrupt_parents_and_slot_files_fail_loudly():
    """Corrupt parents or state JSON fails loudly instead of silently resetting."""
    session_id = "sess-corrupt-fail-loud"
    parents_path = hg._parents_path(session_id)
    parents_path.parent.mkdir(parents=True, exist_ok=True)
    parents_path.write_text("{corrupt json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        hg._load_parents(session_id)

    parents_path.write_text(json.dumps(["not", "a", "dict"]), encoding="utf-8")
    with pytest.raises(ValueError, match="corrupt parents metadata"):
        hg._load_parents(session_id)

    slot_path = hg._state_path(session_id, agent_id="sub-bad")
    slot_path.write_text(json.dumps(["not", "a", "dict"]), encoding="utf-8")
    with pytest.raises(ValueError, match="corrupt gate state"):
        hg.find_armed_owner(session_id, "report-12345678")
    with pytest.raises(ValueError, match="corrupt gate state"):
        hg.get_state(session_id, agent_id="sub-bad")


def test_corrupt_sidecar_and_missing_snapshot_fail_loudly(tmp_path: Path):
    """Existing corrupt agent-<id>.meta.json and missing .judged.txt fail loudly without silent defaults."""
    session_id = "sess-corrupt-sidecar"
    child_id = "child-bad-meta"
    transcript = tmp_path / "sess.jsonl"
    transcript.write_text("", encoding="utf-8")
    sidecar = tmp_path / f"agent-{child_id}.meta.json"
    sidecar.write_text("{corrupt json", encoding="utf-8")

    ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="SubagentHandback",
        session_id=session_id,
        agent_id=child_id,
        transcript_path=str(transcript),
        raw={"agent_id": child_id, "transcript_path": str(transcript)},
    )
    with pytest.raises(json.JSONDecodeError):
        hg._lookup_sidecar_tool_use_id(ctx, child_id)

    sidecar.write_text(json.dumps(["not", "a", "dict"]), encoding="utf-8")
    with pytest.raises(ValueError, match="corrupt sidecar metadata"):
        hg._lookup_sidecar_tool_use_id(ctx, child_id)

    hg.arm(session_id, report_id="report-missing-snap", judged_text="stored text")
    for snap in Path(hg._state_dir()).glob("*.judged.txt"):
        snap.unlink()
    with pytest.raises(FileNotFoundError):
        hg.get_judged(session_id, "report-missing-snap")


# ---------------------------------------------------------------------------
# Judged-ref capture, missing snapshot guards, task-read bypass, and overrides
# ---------------------------------------------------------------------------


def test_arm_on_subagent_result_stores_judged_text_and_tool_use_id():
    report_text = "Subagent verified tests pass across all targets."
    ctx = _prompt_ctx(
        "s-arm-sub",
        f'<task-notification id="toolu_0XYZ"><result>{report_text}</result></task-notification>',
    )
    assert hg.hearsay_arm(ctx) is not None
    report_id = hg.get_state("s-arm-sub")["report_id"]
    text, ref = hg.get_judged("s-arm-sub", report_id)
    assert ref == "toolu_0XYZ"
    assert text is not None and report_text in text

    tracer = _StubTracer(config={"endpoint": "http://x"})
    hv.record_verdict(
        session_id="s-arm-sub",
        report_id=report_id,
        verdict="PASS",
        reason=_pass_reason(report_id),
        tracer_mod=tracer,
    )
    assert tracer.exported[0]["spans"][0]["attributes"]["hearsay.judged_ref"] == "toolu_0XYZ"
    assert hg.get_judged("s-arm-sub", report_id) == (None, None)


def test_arm_on_peer_message_uses_the_envelope_id_as_judged_ref():
    report_text = "Peer checked deployment state and confirmed healthy."
    prompt = f'<cross-session-message from="twin" id="msg-42">{report_text}</cross-session-message>'
    hg.hearsay_arm(_prompt_ctx("s-arm-peer", prompt))
    text, ref = hg.get_judged("s-arm-peer", "msg-42")
    assert ref == "msg-42"
    assert text is not None and report_text in text


def test_get_judged_and_disarm_raise_when_stored_file_is_missing():
    hg.arm("s-gone", report_id="CID", judged_text="stored body")
    for path in Path(hg._state_dir()).glob("*.judged.txt"):
        path.unlink()
    with pytest.raises(FileNotFoundError):
        hg.get_judged("s-gone", "CID")

    hg.arm("s-gone-2", report_id="CID", judged_text="stored body")
    for path in Path(hg._state_dir()).glob("*.judged.txt"):
        path.unlink()
    with pytest.raises(FileNotFoundError):
        hg.disarm("s-gone-2", "CID", "REVISE", "r")


def _task_body(with_verdict: bool = False, with_report: bool = True) -> str:
    body = "## Goal\n\nDo the thing.\n\n"
    if with_report:
        body += "## Report\n\nCompleted the work and observed green tests.\n"
    if with_verdict:
        body += "\n## Premise-Check Verdict\n\nverdict-12345678 PASS\n"
    return body


def _task_read_ctx(tool: str, body: str, task_id: str, shape: str, agent: str = "crew:ida"):
    record = {"id": task_id, "title": "Do the thing", "status": "review", "body": body}
    if shape == "content_blocks":
        response: Any = [{"type": "text", "text": json.dumps(record)}]
    elif shape == "dict":
        response = record
    else:
        response = json.dumps(record)
    return dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool=tool,
        session_id=f"s-task-{shape}",
        agent_type=agent,
        raw={"tool_input": {"id": task_id}, "tool_response": response},
    )


@pytest.mark.parametrize("shape", ["content_blocks", "dict", "json_text"])
@pytest.mark.parametrize("tool", _POLICY["hearsay"]["task_read_tools"])
def test_task_read_with_unverdicted_report_does_not_arm_while_bypassed(tool, shape):
    ctx = _task_read_ctx(tool, _task_body(), "task_fixture_01", shape)
    assert hg.hearsay_arm(ctx) is None
    assert hg.is_armed(ctx.session_id) is False


@pytest.mark.parametrize("client", ["claude", "agy"])
def test_post_tool_entry_point_does_not_arm_on_task_read_while_bypassed(client):
    handlers = _load_plugin_module("ida_handlers_arm_task_read", _HOOKS_DIR / "handlers.py")
    record = {"id": "task_fixture_01", "body": _task_body()}
    raw = {
        "tool_name": _POLICY["hearsay"]["task_read_tools"][0],
        "session_id": f"s-entry-{client}",
        "agent_type": "crew:ida",
        "tool_input": {"id": "task_fixture_01"},
        "tool_response": [{"type": "text", "text": json.dumps(record)}],
    }
    ctx = dispatch.normalize(client, "PostToolUse", raw, _HOOKS_DIR)
    handlers.post_tool(ctx)
    assert hg.is_armed(f"s-entry-{client}") is False


@pytest.mark.parametrize("var", _POLICY["hearsay"]["override_vars"])
def test_override_passes_an_armed_gate_with_no_span_and_no_count(monkeypatch, var):
    session_id = f"s-ovr-{var}"
    hg.arm(session_id, report_id="report-ovr")
    tracer = _StubTracer(
        config={"endpoint": "http://x"}, raises=OSError("an export attempt would raise")
    )
    monkeypatch.setattr(hv, "_import_claude_code_tracer", lambda: tracer)
    monkeypatch.setenv(var, "1")

    assert hg.hearsay_handler(_agent_dispatch_ctx(session_id)) is None
    assert tracer.exported == []
    assert "override_count" not in hg.get_state(session_id)


def test_override_on_a_disarmed_gate_is_not_counted(monkeypatch):
    tracer = _StubTracer(config={"endpoint": "http://x"})
    monkeypatch.setattr(hv, "_import_claude_code_tracer", lambda: tracer)
    monkeypatch.setenv(_POLICY["hearsay"]["override_vars"][0], "1")
    assert hg.hearsay_handler(_agent_dispatch_ctx("s-ovr-idle")) is None
    assert tracer.exported == []
    assert "override_count" not in hg.get_state("s-ovr-idle")


def test_incoming_direction_briefs_arm_hearsay_gate_and_block_until_verdict(tmp_path: Path):
    """Incoming agy [Message] and Claude Code <cross-session-message> direction briefs arm uniformly."""
    tracer = _StubTracer(config={"endpoint": "http://x"})

    # 1. agy [Message] direction brief arms gate and blocks send_message until disarmed
    sess_agy = "sess-dir-brief-agy"
    brief_agy = "Direction brief: Review the pending spec changes and report back."
    agy_dir = tmp_path / "agy_brief_case"
    agy_dir.mkdir(parents=True, exist_ok=True)
    agy_ctx = _agy_turn_ctx(agy_dir, sess_agy, _agy_message(_AGY_PEER, brief_agy))
    arm_agy = hg.hearsay_arm(agy_ctx)
    assert arm_agy is not None
    assert hg.is_armed(sess_agy) is True

    send_agy_ctx = dispatch.HookContext(
        client="agy",
        event="PreToolUse",
        tool="send_message",
        session_id=sess_agy,
        agent_type="bayard:bayard",
    )
    refuse_agy = hg.hearsay_handler(send_agy_ctx)
    assert refuse_agy is not None and refuse_agy.kind == dispatch.Kind.REFUSE

    agy_cid = hg.get_state(sess_agy)["report_id"]
    agy_verdict = hv.record_verdict(
        session_id=sess_agy,
        report_id=agy_cid,
        verdict="PASS",
        reason="Sender was instructed to ask for this spec review.",
        tracer_mod=tracer,
    )
    assert agy_verdict["ok"] is True
    assert hg.is_armed(sess_agy) is False
    send_agy_ctx.raw["toolCall"] = {"args": {"Message": agy_verdict["verification_id"]}}
    assert hg.hearsay_handler(send_agy_ctx) is None

    # 2. Claude Code peer ## Ask direction brief arms gate and blocks SendMessage until disarmed
    sess_claude = "sess-dir-brief-claude"
    peer_brief = (
        '<cross-session-message from="supervisor" id="brief-pass-1">\n'
        "## Ask\nReview `specs/enforcement/evidence-contract.md` on branch feat/demo.\n"
        "</cross-session-message>"
    )
    arm_claude = hg.hearsay_arm(_prompt_ctx(sess_claude, peer_brief, agent_type="bayard:bayard"))
    assert arm_claude is not None
    assert hg.is_armed(sess_claude) is True
    assert hg.get_state(sess_claude)["report_id"] == "brief-pass-1"

    send_claude_ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="SendMessage",
        session_id=sess_claude,
        agent_type="bayard:bayard",
    )
    refuse_claude = hg.hearsay_handler(send_claude_ctx)
    assert refuse_claude is not None and refuse_claude.kind == dispatch.Kind.REFUSE

    claude_verdict = hv.record_verdict(
        session_id=sess_claude,
        report_id="brief-pass-1",
        verdict="PASS",
        reason="Brief derives from the user ask to review the evidence contract.",
        tracer_mod=tracer,
    )
    assert claude_verdict["ok"] is True
    assert hg.is_armed(sess_claude) is False
    send_claude_ctx.raw["tool_input"] = {"message": claude_verdict["verification_id"]}
    assert hg.hearsay_handler(send_claude_ctx) is None


def _claims_from_notice(result: dispatch.Result) -> list[str]:
    """Extract --report values from a hook notice/refusal Result's verdict commands."""
    claims: list[str] = []
    for line in result.inject_text.splitlines()[1:]:
        tokens = shlex.split(line)
        if "--report" in tokens:
            claims.append(tokens[tokens.index("--report") + 1])
    return claims


def _wrap_claude_handback(
    sender: str,
    raw_report: str,
    *,
    with_harness_warning: bool = True,
    envelope_id: str = "",
) -> str:
    """Wrap raw report text like Claude Code <agent-message> handback delivery."""
    escaped = raw_report.replace("<", "<\\")
    indented = "\n".join(f"  {line}" for line in escaped.splitlines())
    harness_line = (
        "  [harness: subagent output matched instruction-shaped pattern(s): ignore previous]\n"
        if with_harness_warning
        else ""
    )
    id_attr = f' id="{envelope_id}"' if envelope_id else ""
    return (
        f'<agent-message from="{sender}"{id_attr}>\n'
        "[Subagent hand-back] The text below is a subagent's message to you, "
        "sent via SubagentHandback.\n"
        "The report follows:\n"
        f"{harness_line}{indented}\n"
        "</agent-message>"
    )


@pytest.mark.parametrize("arrival_order", ["handback_first", "prompt_first"])
def test_indented_harness_wrapped_handback_dedups_both_orders_and_unblocks(
    arrival_order: str, monkeypatch
):
    """Indented, harness-annotated, <-escaped <agent-message> matches SubagentHandback in both arrival orders."""
    import handlers

    session_id = f"sess-indented-dedup-{arrival_order}"
    child_id = "child-indented-1"
    report_text = (
        "Verified <tag> behavior across runs.\n\n"
        "```argdown\n"
        "(1) Direct observation `path:1` with <check>.\n"
        "-- Pattern check --\n"
        "(2) So, fix holds.\n"
        "```"
    )
    tracer = _StubTracer(config={"endpoint": "http://x"})
    monkeypatch.setattr(hg, "claude_code_tracer", tracer)

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Run check"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
                tool="Agent",
                tool_use_id="toolu_spawn_indent",
            )
        )
        is None
    )

    hb_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": report_text},
        tool_response={"success": True, "message": "Report delivered to your caller."},
        tool="SubagentHandback",
        agent_id=child_id,
        tool_use_id="toolu_hb_indent",
    )
    ups_ctx = _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))

    if arrival_order == "handback_first":
        assert handlers.post_tool(hb_ctx) is None
        ups_res = handlers.user_prompt_submit(ups_ctx)
        assert ups_res is not None
    else:
        ups_res = handlers.user_prompt_submit(ups_ctx)
        assert ups_res is not None
        assert handlers.post_tool(hb_ctx) is None

    notice_claims = _claims_from_notice(ups_res)
    blk = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, tool="SendMessage"))
    assert blk is not None and blk.kind == dispatch.Kind.REFUSE
    blocked_claims = _claims_from_notice(blk)
    assert len(notice_claims) == 1
    assert blocked_claims == notice_claims
    assert len(tracer.exported) == 1
    report_id = notice_claims[0]

    res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=_pass_reason(report_id),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert res["ok"] is True
    assert hg.is_armed(session_id) is False
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(
                session_id, tool="SendMessage", tool_input={"message": res["verification_id"]}
            )
        )
        is None
    )


def test_indented_no_claim_agent_message_does_not_disarm():
    """A later [no claim] handback leaves an armed report armed; only a recorded verdict disarms."""
    import handlers

    session_id = "sess-indented-null"
    pre_arm = handlers.user_prompt_submit(
        _prompt_ctx(
            session_id,
            '<cross-session-message from="worker-1" id="report-null-target">Preliminary status report.</cross-session-message>',
        )
    )
    assert pre_arm is not None
    assert hg.is_armed(session_id) is True

    null_report = "```argdown\n===\nasks: none\n===\n\n[no claim]\n```"
    ups_ctx = _prompt_ctx(
        session_id,
        _wrap_claude_handback("worker-1", null_report, envelope_id="report-null-target"),
    )
    handlers.user_prompt_submit(ups_ctx)
    assert hg.is_armed(session_id) is True


@pytest.mark.parametrize("first_channel", ["foreground_bridge", "prompt"])
def test_delayed_twin_arrival_after_verdict_disarm_does_not_rearm_or_block(first_channel: str):
    """Judging the first delivered channel prevents a slower twin channel from re-arming."""
    import handlers

    session_id = f"sess-post-verdict-twin-{first_channel}"
    child_id = "child-twin-post"
    report_text, reason_tmpl = _valid_report_argdown("ask-twin")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Twin test"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            tool_use_id="toolu_twin_spawn",
        )
    )
    hb_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"message": report_text},
        tool_response={"success": True, "message": "Report delivered to your caller."},
        tool="SubagentHandback",
        agent_id=child_id,
        tool_use_id="toolu_twin_hb",
    )
    fg_done_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Twin test"},
        tool_response={"status": "completed", "agentId": child_id},
        tool="Agent",
        tool_use_id="toolu_twin_fg_done",
    )
    ups_ctx = _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))

    if first_channel == "foreground_bridge":
        handlers.post_tool(hb_ctx)
        assert hg.is_armed(session_id) is False
        fg_res = handlers.post_tool(fg_done_ctx)
        assert fg_res is not None
        report_id = _claims_from_notice(fg_res)[0]
    else:
        ups_res = handlers.user_prompt_submit(ups_ctx)
        assert ups_res is not None
        report_id = _claims_from_notice(ups_res)[0]

    res = hv.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="PASS",
        reason=reason_tmpl.format(report_id=report_id),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert res["ok"] is True
    assert hg.is_armed(session_id) is False

    # Delayed twin arrival after disarm must neither notify nor re-arm
    if first_channel == "foreground_bridge":
        assert handlers.user_prompt_submit(ups_ctx) is None
    else:
        assert handlers.post_tool(hb_ctx) is None

    assert hg.is_armed(session_id) is False
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(
                session_id, tool="SendMessage", tool_input={"message": res["verification_id"]}
            )
        )
        is None
    )


def test_resumed_subagent_identical_body_arms_distinct_claim_after_verdict():
    """Resuming a child via SendMessage allows a subsequent identical-body delivery to arm cleanly."""
    import handlers

    session_id = "sess-resume-identical"
    child_id = "child-resume-1"
    report_text, reason_tmpl = _valid_report_argdown("ask-res-1")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Initial"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            tool_use_id="toolu_res_spawn",
        )
    )
    # Turn 1 delivery + single-claim check + verdict
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"message": report_text},
            tool_response={"success": True},
            tool="SubagentHandback",
            agent_id=child_id,
            tool_use_id="toolu_res_hb1",
        )
    )
    ups_res = handlers.user_prompt_submit(
        _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))
    )
    assert ups_res is not None
    cids1 = _claims_from_notice(ups_res)
    assert len(cids1) == 1
    cid1 = cids1[0]
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid1,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid1),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False

    # Resume child cleanly via SendMessage
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"to": child_id, "message": "[no claim]"},
            tool_response={"success": True, "resumedAgentId": child_id},
            tool="SendMessage",
            tool_use_id="toolu_res_sm",
        )
    )
    # Resumed child submits identical report text on Turn 2: stays buffered mid-turn, then arms on delivery
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"message": report_text},
            tool_response={"success": True},
            tool="SubagentHandback",
            agent_id=child_id,
            tool_use_id="toolu_res_hb2",
        )
    )
    assert hg.is_armed(session_id) is False
    ups_res2 = handlers.user_prompt_submit(
        _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))
    )
    assert ups_res2 is not None
    assert hg.is_armed(session_id) is True
    blk2 = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, tool="SendMessage"))
    assert blk2 is not None
    cids2 = _claims_from_notice(blk2)
    assert len(cids2) == 1
    assert cids2[0] != cid1


def test_foreground_agent_text_dedups_silent_handback_and_notifies_once():
    """Foreground PostToolUse(Agent) carrying text promotes silent SubagentHandback notice once without twin."""
    import handlers

    session_id = "sess-fg-text-dedup"
    child_id = "child-fg-text"
    report_text, reason_tmpl = _valid_report_argdown("ask-fg-text")

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "FG task"},
                tool_response={"status": "async_launched", "agentId": child_id},
                tool="Agent",
                tool_use_id="toolu_fg_pre",
            )
        )
        is None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": True},
                tool="SubagentHandback",
                agent_id=child_id,
                tool_use_id="toolu_fg_hb",
            )
        )
        is None
    )

    fg_res = handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "FG task"},
            tool_response={
                "status": "completed",
                "agentId": child_id,
                "content": [{"type": "text", "text": report_text}],
            },
            tool="Agent",
            tool_use_id="toolu_fg_ret",
        )
    )
    assert fg_res is not None
    cids = _claims_from_notice(fg_res)
    assert len(cids) == 1
    cid = cids[0]

    # Duplicate prompt arrival for already-notified active claim does not double-emit or double-arm
    assert (
        handlers.user_prompt_submit(
            _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))
        )
        is None
    )
    blk = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, tool="SendMessage"))
    assert blk is not None and _claims_from_notice(blk) == [cid]

    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False


def test_failed_subagent_handback_leaves_caller_unarmed_until_retry_succeeds():
    """Failed PostToolUse(SubagentHandback) neither buffers nor arms; successful retry arms sub-coordinator and buffers cleanly on Root."""
    import handlers

    session_id = "sess-failed-hb"
    sub_coord = "sub-coord-fail-hb"
    child_id = "child-fail-1"
    root_child_id = "root-child-fail-1"
    report_text, _ = _valid_report_argdown("ask-fail")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Fail test sub"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            agent_id=sub_coord,
            tool_use_id="toolu_fail_spawn",
        )
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": False, "error": "permission denied"},
                tool="SubagentHandback",
                agent_id=child_id,
                tool_use_id="toolu_fail_hb",
            )
        )
        is None
    )
    assert hg.is_armed(session_id, agent_id=sub_coord) is False
    assert (
        hg.hearsay_handler(
            _agent_dispatch_ctx_for(session_id, agent_id=sub_coord, tool="SendMessage")
        )
        is None
    )

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": True, "message": "Report delivered."},
                tool="SubagentHandback",
                agent_id=child_id,
                tool_use_id="toolu_ok_hb",
            )
        )
        is None
    )
    assert hg.is_armed(session_id, agent_id=sub_coord) is True

    # Root child: failed handback neither buffers nor arms; metadata-only completion stays unarmed
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Fail test root"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": root_child_id},
            tool="Agent",
            tool_use_id="toolu_fail_root_spawn",
        )
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": False, "error": "permission denied"},
                tool="SubagentHandback",
                agent_id=root_child_id,
                tool_use_id="toolu_fail_root_hb",
            )
        )
        is None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Fail test root"},
                tool_response={"status": "completed", "agentId": root_child_id},
                tool="Agent",
                tool_use_id="toolu_fail_root_done",
            )
        )
        is None
    )
    assert hg.is_armed(session_id) is False


def test_failed_sendmessage_does_not_arm_peer_subagent():
    """Failed peer PostToolUse(SendMessage) must not silently arm target subagent slot."""
    import handlers

    session_id = "sess-failed-peer-sm"
    sender_id = "sub-sender-fail"
    target_id = "sub-target-fail"
    report_text, _ = _valid_report_argdown("ask-sm-fail")

    for cid in (sender_id, target_id):
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": f"spawn {cid}"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": cid},
                tool="Agent",
                tool_use_id=f"toolu_spawn_{cid}",
            )
        )

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"to": target_id, "message": report_text},
                tool_response={"success": False, "is_error": True},
                tool="SendMessage",
                agent_id=sender_id,
                tool_use_id="toolu_failed_peer_sm",
            )
        )
        is None
    )
    assert hg.is_armed(session_id, agent_id=target_id) is False


def test_failed_sendmessage_does_not_supersede_prior_disarmed_claim():
    """Failed caller SendMessage must not supersede prior disarmed claim to let delayed twins re-arm."""
    import handlers

    session_id = "sess-failed-sm-supersede"
    child_id = "child-sm-sup"
    report_text, reason_tmpl = _valid_report_argdown("ask-sm-sup")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Worker"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            tool_use_id="toolu_sm_sup_spawn",
        )
    )
    ups_first = handlers.user_prompt_submit(
        _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))
    )
    assert ups_first is not None
    cid1 = _claims_from_notice(ups_first)[0]
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid1,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid1),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"to": child_id, "message": "follow-up"},
                tool_response={"success": False, "is_error": True},
                tool="SendMessage",
                tool_use_id="toolu_sm_sup_fail",
            )
        )
        is None
    )
    # Delayed twin arrival still must not re-arm when SendMessage failed
    assert (
        handlers.user_prompt_submit(
            _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))
        )
        is None
    )
    assert hg.is_armed(session_id) is False


def test_task_notification_waiting_pointer_leaves_gate_unarmed():
    """Interim <task-notification> waiting on SubagentHandback leaves gate unarmed."""
    import handlers

    waiting_notif = (
        "<task-notification>\n"
        "<task-id>agent-wait-1</task-id>\n"
        "<status>running</status>\n"
        "<result>This agent has not reported yet: it is waiting on its own background work "
        "and will deliver its report through SubagentHandback when that finishes.</result>\n"
        "</task-notification>"
    )
    assert handlers.user_prompt_submit(_prompt_ctx("sess-notif-wait", waiting_notif)) is None
    assert hg.is_armed("sess-notif-wait") is False


def test_task_notification_long_sender_delivered_pointer_leaves_gate_unarmed():
    """<task-notification> delivered SubagentHandback pointer with long sender leaves gate unarmed."""
    import handlers

    long_sender = "worker-" + ("x" * 150)
    long_delivered_notif = (
        "<task-notification>\n"
        "<task-id>agent-long-1</task-id>\n"
        "<status>completed</status>\n"
        f'<result>This agent\'s report was delivered to you as a message from "{long_sender}" '
        "(its SubagentHandback call). Read it there; it is not repeated here.</result>\n"
        "</task-notification>"
    )
    assert handlers.user_prompt_submit(_prompt_ctx("sess-notif-long", long_delivered_notif)) is None
    assert hg.is_armed("sess-notif-long") is False


def test_agent_message_quoting_pointer_prose_still_arms_gate():
    """Genuine report inside <agent-message> quoting pointer prose still arms the gate."""
    import handlers

    quoted_report = (
        "Root cause report: `<task-notification>` emitted "
        "`This agent has not reported yet: it is waiting on its own background work and will "
        "deliver its report through SubagentHandback when that finishes.` instead of a report."
    )
    quoted_msg = _wrap_claude_handback("child-reporter", quoted_report, with_harness_warning=False)
    res = handlers.user_prompt_submit(_prompt_ctx("sess-quote-pointer", quoted_msg))
    assert res is not None and len(_claims_from_notice(res)) == 1
    assert hg.is_armed("sess-quote-pointer") is True


def test_repeated_task_notification_same_sender_suppressed_until_resume():
    """Repeated <task-notification> from same task-id does not re-arm after verdict until resumed."""
    import handlers

    session_id = "sess-notif-repeat"
    task_id = "agent-bg-repeat"
    report_text, reason_tmpl = _valid_report_argdown("ask-notif-rep")
    notif = (
        f"<task-notification>\n<task-id>{task_id}</task-id>\n<status>completed</status>\n"
        f"<result>{report_text}</result>\n</task-notification>"
    )

    first_res = handlers.user_prompt_submit(_prompt_ctx(session_id, notif))
    assert first_res is not None
    cid1 = _claims_from_notice(first_res)[0]
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid1,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid1),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )

    assert handlers.user_prompt_submit(_prompt_ctx(session_id, notif)) is None
    assert hg.is_armed(session_id) is False

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Resume bg", "resume": task_id},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": task_id},
                tool="Agent",
                tool_use_id="toolu_resume_bg",
            )
        )
        is None
    )
    second_res = handlers.user_prompt_submit(_prompt_ctx(session_id, notif))
    assert second_res is not None
    cids2 = _claims_from_notice(second_res)
    assert len(cids2) == 1 and cids2[0] != cid1
    assert hg.is_armed(session_id) is True


def test_named_subagent_agent_message_dedups_with_handback_via_registered_name():
    """Named subagent <agent-message from='name'> matches SubagentHandback agentId via spawn registry."""
    import handlers

    session_id = "sess-named-dedup"
    child_id = "agent-named-uuid"
    child_name = "worker-alpha"
    report_text, reason_tmpl = _valid_report_argdown("ask-named")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Named worker", "name": child_name},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            tool_use_id="toolu_named_spawn",
        )
    )
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"message": report_text},
            tool_response={"success": True},
            tool="SubagentHandback",
            agent_id=child_id,
            tool_use_id="toolu_named_hb",
        )
    )

    ups_res = handlers.user_prompt_submit(
        _prompt_ctx(
            session_id, _wrap_claude_handback(child_name, report_text, with_harness_warning=False)
        )
    )
    assert ups_res is not None
    notice_cids = _claims_from_notice(ups_res)
    assert len(notice_cids) == 1
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=notice_cids[0],
            verdict="PASS",
            reason=reason_tmpl.format(report_id=notice_cids[0]),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False


def test_multi_claim_block_lists_all_pending_claims_and_policy_markers():
    """Multi-claim block notices use consistent count labeling and list every claim command."""
    import handlers

    session_id = "sess-multi-blk"
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Audit auth module"},
                tool_response={
                    "status": "completed",
                    "content": [{"type": "text", "text": "Auth finding one."}],
                },
                tool_use_id="call-m1",
            )
        )
        is not None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Verify hook routing"},
                tool_response={
                    "status": "completed",
                    "content": [{"type": "text", "text": "Hook finding two."}],
                },
                tool_use_id="call-m2",
            )
        )
        is not None
    )
    expected_label = "2 reports (Audit auth module, Verify hook routing)"

    blk = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, tool="SendMessage"))
    assert blk is not None and blk.kind == dispatch.Kind.REFUSE
    lines = blk.inject_text.splitlines()
    assert lines[0].startswith(_POLICY["hearsay"]["armed_indicator"])
    assert expected_label in lines[0]
    assert blk.user_text is None
    assert _claims_from_notice(blk) == ["Audit auth module", "Verify hook routing"]


@pytest.mark.parametrize(
    ("event", "tool", "expected_desc"),
    [
        ("Stop", "", "finishing the task or contacting the user/teammates"),
        ("PreToolUse", "Agent", "dispatching a subagent"),
        ("PreToolUse", "Task", "dispatching a subagent"),
        ("PreToolUse", "invoke_subagent", "dispatching a subagent"),
        ("PreToolUse", "SendMessage", "sending an agent message"),
        ("PreToolUse", "send_message", "sending an agent message"),
        ("PreToolUse", "mcp__services__send_message", "sending an agent message"),
        ("PreToolUse", "SubagentHandback", "delivering a subagent handback"),
        ("PreToolUse", "subagent_handback", "delivering a subagent handback"),
        ("PreToolUse", "mcp__ida__SubagentHandback", "delivering a subagent handback"),
        ("PreToolUse", "Dump", "handing over the session"),
        ("PreToolUse", "dump", "handing over the session"),
        ("PreToolUse", "AskUserQuestion", "asking the user a question"),
        ("PreToolUse", "AskQuestion", "asking the user a question"),
        ("PreToolUse", "ask_user_question", "asking the user a question"),
        ("PreToolUse", "ask_question", "asking the user a question"),
        ("PreToolUse", "ask_user", "asking the user a question"),
        ("PreToolUse", "reply", "sending a channel reply"),
        ("PreToolUse", "telegram_reply", "sending a channel reply"),
        ("PreToolUse", "telegram_send_message", "sending a channel reply"),
        ("PreToolUse", "mcp__telegram__send_message", "sending a channel reply"),
        ("PreToolUse", "discord_reply", "sending a channel reply"),
        ("PreToolUse", "discord_send_message", "sending a channel reply"),
        ("PreToolUse", "mcp__discord__send_message", "sending a channel reply"),
        (
            "PreToolUse",
            "mcp__plugin_ida-telegram_telegram__send_rich_message",
            "sending a channel reply",
        ),
        ("PreToolUse", "mcp__claude-code-remote__send_message", "sending an agent message"),
    ],
)
def test_hearsay_handler_derives_action_desc_from_blocked_tool(
    event: str, tool: str, expected_desc: str
):
    """hearsay_handler describes the blocked tool action instead of hardcoding subagent dispatch."""
    session_id = f"sess-action-{event}-{tool or 'stop'}"
    report_id = "report-act-01"
    hg.arm(session_id, report_id=report_id, judged_text="pending")

    ctx = dispatch.HookContext(
        client="claude",
        event=event,
        tool=tool,
        session_id=session_id,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
    )
    res = hg.hearsay_handler(ctx)
    assert res is not None
    expected_kind = dispatch.Kind.BLOCK if event == "Stop" else dispatch.Kind.REFUSE
    assert res.kind is expected_kind
    assert res.user_text is None
    assert f"blocks {expected_desc};" in res.inject_text
    assert "dispatching another subagent or message" not in res.inject_text


def test_hearsay_handler_unknown_gated_tool_uses_generic_action_desc(monkeypatch):
    """Unmapped gated tools receive an explicit generic description, not subagent-dispatch text."""
    session_id = "sess-unknown-tool"
    report_id = "report-unk-01"
    hg.arm(session_id, report_id=report_id, judged_text="pending")

    monkeypatch.setattr(hg, "_GATED_TOOLS", frozenset({*hg._GATED_TOOLS, "MysteryGatedTool"}))
    ctx = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="MysteryGatedTool",
        session_id=session_id,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
    )
    res = hg.hearsay_handler(ctx)
    assert res is not None and res.kind is dispatch.Kind.REFUSE
    assert res.user_text is None
    assert "blocks performing this action;" in res.inject_text
    assert "dispatching another subagent or message" not in res.inject_text
    assert "dispatching a subagent" not in res.inject_text


def test_hearsay_handler_multi_claim_preserves_tool_action_desc_and_agent_only():
    """Multi-claim blocks derive tool action_desc and emit zero user_text."""
    session_id = "sess-multi-warn"
    hg.arm(session_id, report_id="report-m1", judged_text="report 1")
    hg.arm(session_id, report_id="report-m2", judged_text="report 2")

    refuse_res = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="Dump",
            session_id=session_id,
            agent_type="crew:ida",
            hooks_dir=_HOOKS_DIR,
        )
    )
    assert refuse_res is not None and refuse_res.kind is dispatch.Kind.REFUSE
    assert refuse_res.user_text is None
    assert "blocks handing over the session;" in refuse_res.inject_text
    assert "2 reports (report-m1, report-m2)" in refuse_res.inject_text

    ask_res = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="AskUserQuestion",
            session_id=session_id,
            agent_type="crew:ida",
            hooks_dir=_HOOKS_DIR,
        )
    )
    assert ask_res is not None and ask_res.kind is dispatch.Kind.REFUSE
    assert ask_res.user_text is None
    assert "blocks asking the user a question;" in ask_res.inject_text


def test_subagent_start_gate_notice_is_agent_only_with_pending_claims():
    """SubagentStart gate reminder injects --agent hint and armed claims with zero user_text."""
    session_id = "sess-sub-start-agent-only"
    sub_id = "sub-agent-99"
    hg.arm(session_id, report_id="report-sub-1", judged_text="pending", agent_id=sub_id)

    ctx = dispatch.HookContext(
        client="claude",
        event="SubagentStart",
        session_id=session_id,
        agent_id=sub_id,
        agent_type="crew:james",
        hooks_dir=_HOOKS_DIR,
        raw={"agent_id": sub_id},
    )
    res = hg.subagent_start_gate_notice(ctx)
    assert res is not None and res.kind is dispatch.Kind.ADVISE
    assert res.user_text is None
    assert f"--agent {sub_id}" in res.inject_text
    assert "report-sub-1" in res.inject_text


@pytest.mark.parametrize("arrival_order", ["normal_fg", "prompt_before_agent_ret"])
def test_root_foreground_agent_pointer_stub_waits_for_user_prompt_submit_and_arms_once(
    tmp_path: Path, monkeypatch, arrival_order: str
):
    """Foreground Agent pointer stub ('handback: send') on Root must wait for UserPromptSubmit and arm once without arming the pointer stub."""
    import handlers

    session_id = f"sess-root-fg-ptr-{arrival_order}"
    child_id = "child-fg-ptr"
    report_text, reason_tmpl = _valid_report_argdown("ask-fg-ptr")
    traces: list[tuple[str, str]] = []
    monkeypatch.setattr(
        hg, "_emit_hearsay_trace", lambda ctx, cid, ref, **_kw: traces.append((cid, str(ref or "")))
    )

    transcript = tmp_path / "root.jsonl"
    transcript.write_text("", encoding="utf-8")
    (tmp_path / f"agent-{child_id}.meta.json").write_text(
        json.dumps({"toolUseId": "toolu_fg_ptr_1"}), encoding="utf-8"
    )

    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                transcript_path=str(transcript),
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_fg_ptr_1",
                    "tool_input": {"description": "Dispatch trace study"},
                    "transcript_path": str(transcript),
                },
            )
        )
        is None
    )

    pointer_stub = (
        f'This agent\'s report was delivered to you as a message from "{child_id}" '
        "(its SubagentHandback call). Read it there; it is not repeated here.\n"
    )
    fg_agent_resp = {
        "status": "completed",
        "agentId": child_id,
        "handback": "send",
        "handbackReport": {"text": report_text, "toolUseId": "toolu_hb_ptr_1"},
        "content": [{"type": "text", "text": pointer_stub}],
    }
    pt_agent_ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="Agent",
        session_id=session_id,
        transcript_path=str(transcript),
        hooks_dir=_HOOKS_DIR,
        raw={
            "tool_use_id": "toolu_fg_ptr_1",
            "tool_input": {"description": "Dispatch trace study"},
            "tool_response": fg_agent_resp,
            "transcript_path": str(transcript),
        },
    )
    hb_ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="SubagentHandback",
        session_id=session_id,
        agent_id=child_id,
        transcript_path=str(transcript),
        hooks_dir=_HOOKS_DIR,
        raw={
            "agent_id": child_id,
            "tool_use_id": "toolu_hb_ptr_1",
            "tool_input": {"message": report_text},
            "tool_response": {"success": True},
            "transcript_path": str(transcript),
        },
    )
    ups_ctx = _prompt_ctx(session_id, _wrap_claude_handback(child_id, report_text))

    if arrival_order == "normal_fg":
        assert handlers.post_tool(hb_ctx) is None
        assert hg.should_arm_hearsay(pt_agent_ctx) is False
        assert handlers.post_tool(pt_agent_ctx) is None
        assert hg.is_armed(session_id) is False
        assert traces == []

        ups_res = handlers.user_prompt_submit(ups_ctx)
        assert ups_res is not None
        assert len(traces) == 1
        state = hg.get_state(session_id)
        assert len(state["report_ids"]) == 1
        cid = state["report_ids"][0]
        judged, _ = hg.get_judged(session_id, cid)
        assert judged is not None and "ask-fg-ptr" in judged and "not repeated here" not in judged
        assert (
            hv.record_verdict(
                session_id=session_id,
                report_id=cid,
                verdict="PASS",
                reason=reason_tmpl.format(report_id=cid),
                tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
            )["ok"]
            is True
        )
        assert hg.is_armed(session_id) is False
    else:
        ups_res = handlers.user_prompt_submit(ups_ctx)
        assert ups_res is not None
        assert len(traces) == 1
        cid = hg.get_state(session_id)["report_ids"][0]
        assert handlers.post_tool(hb_ctx) is None
        assert handlers.post_tool(pt_agent_ctx) is None
        assert len(hg.get_state(session_id)["report_ids"]) == 1
        assert (
            hv.record_verdict(
                session_id=session_id,
                report_id=cid,
                verdict="PASS",
                reason=reason_tmpl.format(report_id=cid),
                tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
            )["ok"]
            is True
        )
        assert hg.is_armed(session_id) is False
        # Late pointer stub arrival after verdict still leaves Root disarmed
        assert handlers.post_tool(pt_agent_ctx) is None
        assert hg.is_armed(session_id) is False


@pytest.mark.parametrize(
    "case", ["sidecar_resolved", "buffered_handback", "handback_report_fallback"]
)
def test_subcoordinator_foreground_agent_pointer_stub_bridges_handback_report_once(
    tmp_path: Path, monkeypatch, case: str
):
    """Subagent coordinator (no UserPromptSubmit) bridges pointer-stub foreground returns onto actual handback report once."""
    import handlers

    session_id = f"sess-subcoord-fg-ptr-{case}"
    caller_id = "sub-coord-fg"
    child_id = f"child-subcoord-{case}"
    report_text, reason_tmpl = _valid_report_argdown(f"ask-sc-{case}")
    traces: list[tuple[str, str]] = []
    monkeypatch.setattr(
        hg, "_emit_hearsay_trace", lambda ctx, cid, ref, **_kw: traces.append((cid, str(ref or "")))
    )

    transcript = tmp_path / "sub.jsonl"
    transcript.write_text("", encoding="utf-8")
    if case == "sidecar_resolved":
        (tmp_path / f"agent-{child_id}.meta.json").write_text(
            json.dumps({"toolUseId": "toolu_sc_fg"}), encoding="utf-8"
        )

    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                agent_id=caller_id,
                transcript_path=str(transcript),
                hooks_dir=_HOOKS_DIR,
                raw={
                    "agent_id": caller_id,
                    "tool_use_id": "toolu_sc_fg",
                    "tool_input": {"description": "Subcoord FG check"},
                    "transcript_path": str(transcript),
                },
            )
        )
        is None
    )

    hb_ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="SubagentHandback",
        session_id=session_id,
        agent_id=child_id,
        transcript_path=str(transcript),
        hooks_dir=_HOOKS_DIR,
        raw={
            "agent_id": child_id,
            "tool_use_id": "toolu_sc_hb",
            "tool_input": {"message": report_text},
            "tool_response": {"success": True},
            "transcript_path": str(transcript),
        },
    )
    if case in ("sidecar_resolved", "buffered_handback"):
        assert handlers.post_tool(hb_ctx) is None

    pointer_stub = (
        f'This agent\'s report was delivered to you as a message from "{child_id}" '
        "(its SubagentHandback call). Read it there; it is not repeated here.\n"
    )
    fg_resp = {
        "status": "completed",
        "agentId": child_id,
        "handback": "send",
        "handbackReport": {"text": report_text, "toolUseId": "toolu_sc_hb"},
        "content": [{"type": "text", "text": pointer_stub}],
    }
    pt_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"description": "Subcoord FG check"},
        tool_response=fg_resp,
        tool="Agent",
        agent_id=caller_id,
        tool_use_id="toolu_sc_fg",
    )

    pt_res = handlers.post_tool(pt_ctx)
    assert pt_res is not None
    assert f"--agent {caller_id}" in pt_res.inject_text
    if case == "handback_report_fallback":
        # Late SubagentHandback hook must dedup cleanly against the bridged report
        assert handlers.post_tool(hb_ctx) is None

    state = hg.get_state(session_id, agent_id=caller_id)
    assert len(state["report_ids"]) == 1
    assert len(traces) == 1
    cid = state["report_ids"][0]
    stored, _ = hg.get_judged(session_id, cid, agent_id=caller_id)
    assert stored is not None and f"ask-sc-{case}" in stored and "not repeated here" not in stored

    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
            agent_id=caller_id,
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id, agent_id=caller_id) is False


def test_foreground_direct_tool_result_and_parallel_identical_unnamed_calls_still_arm():
    """Direct foreground Agent/Task prose returns and identical unnamed parallel calls arm cleanly."""
    import handlers

    # 1. Direct Root foreground Agent prose return without SubagentHandback arms once
    sess_root = "sess-fg-direct-root"
    rep_direct, reason_direct = _valid_report_argdown("ask-fg-direct")
    pt_root = _post_tool_ctx_for(
        sess_root,
        tool_input={"description": "Direct foreground worker"},
        tool_response={"status": "completed", "content": [{"type": "text", "text": rep_direct}]},
        tool="Task",
        tool_use_id="toolu_fg_direct_1",
    )
    assert hg.should_arm_hearsay(pt_root) is True
    res_root = handlers.post_tool(pt_root)
    assert res_root is not None and len(_claims_from_notice(res_root)) == 1
    cid = _claims_from_notice(res_root)[0]
    assert (
        hv.record_verdict(
            session_id=sess_root,
            report_id=cid,
            verdict="PASS",
            reason=reason_direct.format(report_id=cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(sess_root) is False

    # 2. Direct subcoordinator foreground return arms subcoordinator slot
    sess_sub = "sess-fg-direct-sub"
    res_sub = handlers.post_tool(
        _post_tool_ctx_for(
            sess_sub,
            tool_input={"description": "Sub direct worker"},
            tool_response={
                "status": "completed",
                "content": [{"type": "text", "text": rep_direct}],
            },
            tool="Agent",
            agent_id="sub-direct-caller",
            tool_use_id="toolu_fg_direct_sub",
        )
    )
    assert res_sub is not None and "--agent sub-direct-caller" in res_sub.inject_text
    assert hg.is_armed(sess_sub, agent_id="sub-direct-caller") is True
    assert hg.is_armed(sess_sub) is False

    # 3. Two unnamed parallel foreground Agent calls returning identical prose still arm 2 distinct claims
    sess_par = "sess-fg-parallel-identical"
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                sess_par,
                tool_input={"description": "Check branch A"},
                tool_response={
                    "status": "completed",
                    "content": [{"type": "text", "text": "Checks green."}],
                },
                tool="Agent",
                tool_use_id="toolu_par_1",
            )
        )
        is not None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                sess_par,
                tool_input={"description": "Check branch B"},
                tool_response={
                    "status": "completed",
                    "content": [{"type": "text", "text": "Checks green."}],
                },
                tool="Agent",
                tool_use_id="toolu_par_2",
            )
        )
        is not None
    )
    state_par = hg.get_state(sess_par)
    assert len(state_par["report_ids"]) == 2


def test_async_child_subagent_handback_does_not_block_root_mid_turn_or_stop_before_delivery():
    """Background child SubagentHandback must not arm Root mid-turn (Agent, SendMessage, Stop) before UserPromptSubmit."""
    import handlers

    session_id = "sess-root-midturn-unseen"
    child_id = "child-bg-shared-type"
    shared_type = "coordinator:lead"
    report_text, reason_tmpl = _valid_report_argdown("ask-midturn")

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Background worker"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
                tool="Agent",
                agent_id="",
                agent_type=shared_type,
                tool_use_id="toolu_bg_spawn_mid",
            )
        )
        is None
    )

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": True, "message": "Report delivered to your caller."},
                tool="SubagentHandback",
                agent_id=child_id,
                agent_type=shared_type,
                tool_use_id="toolu_bg_hb_mid",
            )
        )
        is None
    )

    assert hg.is_armed(session_id) is False
    for tool_name in ("Agent", "SendMessage", "telegram_reply"):
        tool_ctx = _agent_dispatch_ctx_for(
            session_id, agent_id="", tool=tool_name, agent_type=shared_type
        )
        pre_res = handlers.pre_tool(tool_ctx)
        assert pre_res is None or pre_res.kind is not dispatch.Kind.REFUSE
        assert handlers.hearsay_handler(tool_ctx) is None
    stop_ctx = dispatch.HookContext(
        client="claude",
        event="Stop",
        session_id=session_id,
        agent_type=shared_type,
        hooks_dir=_HOOKS_DIR,
    )
    assert handlers.stop(stop_ctx) is None

    # Pointer <task-notification> + <agent-message> delivers handback once on UserPromptSubmit
    notif_ptr = (
        f"<task-notification>\n<task-id>{child_id}</task-id>\n<status>completed</status>\n"
        f'<result>This agent\'s report was delivered to you as a message from "{child_id}" '
        "(its SubagentHandback call). Read it there; it is not repeated here.</result>\n"
        "</task-notification>\n"
        f"{_wrap_claude_handback(child_id, report_text)}"
    )
    ups_res = handlers.user_prompt_submit(
        _prompt_ctx(session_id, notif_ptr, agent_type=shared_type)
    )
    assert ups_res is not None
    assert len(hg.get_state(session_id)["report_ids"]) == 1
    assert hg.is_armed(session_id) is True

    cid = _claims_from_notice(ups_res)[0]
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False


def test_teammate_spawn_aliases_and_idle_notification_json_single_claim_and_no_false_arm():
    """Teammate spawn registers name/teammate_id aliases, ignores resultless idle_notification JSON, and pairs repeats to one claim."""
    import handlers

    session_id = "sess-teammate-spawn-aliases"
    tm_agent_id = "agent-tm-uuid-1"
    report_text, reason_tmpl = _valid_report_argdown("ask-tm-1")

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Spawn reviewer", "name": "reviewer"},
                tool_response={
                    "status": "teammate_spawned",
                    "agentId": tm_agent_id,
                    "name": "reviewer",
                    "teammate_id": "reviewer@team-alpha",
                },
                tool="Agent",
                tool_use_id="toolu_tm_spawn_1",
            )
        )
        is None
    )

    # Resultless idle_notification JSON payloads never arm
    for payload_obj in (
        {"type": "idle_notification", "from": "reviewer", "idleReason": "available"},
        {"type": "idle_notification", "from": "reviewer", "result": None},
        {"type": "idle_notification", "from": "reviewer", "result": "   "},
    ):
        idle_ctx = _prompt_ctx(
            session_id,
            f'<teammate-message teammate_id="reviewer@team-alpha">\n{json.dumps(payload_obj)}\n</teammate-message>',
        )
        assert hg.should_arm_hearsay(idle_ctx) is False
        assert handlers.user_prompt_submit(idle_ctx) is None
        assert hg.is_armed(session_id) is False

    # Teammate sends report via <teammate-message>, then closes with SubagentHandback and idle_notification carrying result
    ups1 = handlers.user_prompt_submit(
        _prompt_ctx(
            session_id,
            f'<teammate-message teammate_id="reviewer@team-alpha">\n{report_text}\n</teammate-message>',
        )
    )
    assert ups1 is not None
    cid = _claims_from_notice(ups1)[0]

    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": report_text},
                tool_response={"success": True},
                tool="SubagentHandback",
                agent_id=tm_agent_id,
                tool_use_id="toolu_tm_hb_1",
            )
        )
        is None
    )
    idle_with_res = _prompt_ctx(
        session_id,
        '<teammate-message teammate_id="reviewer@team-alpha">\n'
        + json.dumps({"type": "idle_notification", "from": "reviewer", "result": report_text})
        + "\n</teammate-message>",
    )
    assert hg.should_arm_hearsay(idle_with_res) is False
    assert handlers.user_prompt_submit(idle_with_res) is None
    assert hg.get_state(session_id)["report_ids"] == [cid]

    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid,
            verdict="PASS",
            reason=reason_tmpl.format(report_id=cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False
    assert handlers.user_prompt_submit(idle_with_res) is None
    assert hg.is_armed(session_id) is False


def test_senderless_foreground_return_and_named_message_pair_in_both_orders_including_after_verdict():
    """Senderless PostToolUse(Agent) and named <agent-message> pair symmetrically before or after verdict until resume."""
    import handlers

    # Order A: senderless PostToolUse(Agent) disarmed before named <agent-message> arrives; then resume re-arms
    sess_a = "sess-senderless-foreground-a"
    rep_a, reason_a = _valid_report_argdown("ask-sl-a")
    fg_a = handlers.post_tool(
        _post_tool_ctx_for(
            sess_a,
            tool_input={"description": "FG check A"},
            tool_response={"status": "completed", "content": [{"type": "text", "text": rep_a}]},
            tool="Agent",
            tool_use_id="toolu_sl_a1",
        )
    )
    assert fg_a is not None
    cid_a = _claims_from_notice(fg_a)[0]
    assert (
        hv.record_verdict(
            session_id=sess_a,
            report_id=cid_a,
            verdict="PASS",
            reason=reason_a.format(report_id=cid_a),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    twin_ups_a = _prompt_ctx(
        sess_a, _wrap_claude_handback("worker-x", rep_a, with_harness_warning=False)
    )
    assert hg.should_arm_hearsay(twin_ups_a) is False
    assert handlers.user_prompt_submit(twin_ups_a) is None
    assert hg.is_armed(sess_a) is False

    # Resume worker-x -> next identical-body delivery must arm fresh claim
    handlers.post_tool(
        _post_tool_ctx_for(
            sess_a,
            tool_input={"to": "worker-x", "message": "[no claim]"},
            tool_response={"success": True, "resumedAgentId": "worker-x"},
            tool="SendMessage",
            tool_use_id="toolu_sl_resume_x",
        )
    )
    turn2_ups_a = handlers.user_prompt_submit(twin_ups_a)
    assert turn2_ups_a is not None and _claims_from_notice(turn2_ups_a)[0] != cid_a

    # Order B: PreToolUse named FG -> named <agent-message> judged first -> senderless PostToolUse(Agent) stays suppressed
    sess_b = "sess-senderless-foreground-b"
    rep_b, reason_b = _valid_report_argdown("ask-sl-b")
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_b,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_sl_b_pre",
                    "tool_input": {"description": "Named FG B", "name": "worker-y"},
                },
            )
        )
        is None
    )
    ups_b = handlers.user_prompt_submit(
        _prompt_ctx(sess_b, _wrap_claude_handback("worker-y", rep_b, with_harness_warning=False))
    )
    assert ups_b is not None
    cid_b = _claims_from_notice(ups_b)[0]
    assert (
        hv.record_verdict(
            session_id=sess_b,
            report_id=cid_b,
            verdict="PASS",
            reason=reason_b.format(report_id=cid_b),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                sess_b,
                tool_input={"description": "Named FG B"},
                tool_response={"status": "completed", "content": [{"type": "text", "text": rep_b}]},
                tool="Agent",
                tool_use_id="toolu_sl_b_pre",
            )
        )
        is None
    )
    assert hg.is_armed(sess_b) is False


def test_root_foreground_sidecar_handback_bridges_on_metadata_return_without_losing_unrelated_child(
    tmp_path: Path,
):
    """Root foreground child resolved via meta.json sidecar arms on metadata-only PostToolUse(Agent) while preserving other buffered children."""
    import handlers

    session_id = "sess-root-fg-sidecar"
    fg_child = "child-fg-sidecar"
    bg_other = "child-bg-other"
    rep_fg, reason_fg = _valid_report_argdown("ask-fg-root")
    rep_bg, _ = _valid_report_argdown("ask-bg-other")

    transcript = tmp_path / "root.jsonl"
    transcript.write_text("", encoding="utf-8")
    (tmp_path / f"agent-{fg_child}.meta.json").write_text(
        json.dumps({"toolUseId": "toolu_root_fg_call"}), encoding="utf-8"
    )

    # 1. Root spawns unrelated async child bg_other and starts foreground call toolu_root_fg_call
    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Other bg"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": bg_other},
            tool="Agent",
            tool_use_id="toolu_bg_other_spawn",
        )
    )
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_root_fg_call",
                    "tool_input": {"description": "Root FG check"},
                },
            )
        )
        is None
    )

    # 2. Both children call SubagentHandback before foreground PostToolUse(Agent) completes
    for cid_sender, body, tuid in (
        (bg_other, rep_bg, "toolu_hb_bg_other"),
        (fg_child, rep_fg, "toolu_hb_fg_root"),
    ):
        hb_raw = {
            "agent_id": cid_sender,
            "tool_use_id": tuid,
            "tool_input": {"message": body},
            "tool_response": {"success": True},
            "transcript_path": str(transcript),
        }
        assert (
            handlers.post_tool(
                dispatch.HookContext(
                    client="claude",
                    event="PostToolUse",
                    tool="SubagentHandback",
                    session_id=session_id,
                    agent_id=cid_sender,
                    transcript_path=str(transcript),
                    hooks_dir=_HOOKS_DIR,
                    raw=hb_raw,
                )
            )
            is None
        )
    assert hg.is_armed(session_id) is False

    # 3. Unrelated peer UserPromptSubmit arrives and is judged -> must NOT drop fg_child's or bg_other's buffered handback
    peer_ups = handlers.user_prompt_submit(
        _prompt_ctx(
            session_id,
            '<cross-session-message from="peer-x" id="peer-msg-1">Peer status ok.</cross-session-message>',
        )
    )
    assert peer_ups is not None
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id="peer-msg-1",
            verdict="PASS",
            reason=_pass_reason("peer-msg-1"),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )

    # 4. Foreground PostToolUse(Agent) returns metadata-only -> bridges fg_child's handback and arms Root
    fg_ret = handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Root FG check"},
            tool_response={"status": "completed", "agentId": fg_child},
            tool="Agent",
            tool_use_id="toolu_root_fg_call",
        )
    )
    assert fg_ret is not None
    assert hg.is_armed(session_id) is True
    fg_cid = _claims_from_notice(fg_ret)[0]
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=fg_cid,
            verdict="PASS",
            reason=reason_fg.format(report_id=fg_cid),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False

    # Delayed <agent-message> for already-judged fg_child stays suppressed, while bg_other still arms on delivery
    assert (
        handlers.user_prompt_submit(
            _prompt_ctx(session_id, _wrap_claude_handback(fg_child, rep_fg))
        )
        is None
    )
    bg_ups = handlers.user_prompt_submit(
        _prompt_ctx(session_id, _wrap_claude_handback(bg_other, rep_bg))
    )
    assert bg_ups is not None
    assert hg.is_armed(session_id) is True


def test_twin_sendmessage_then_mid_turn_subagent_handback_leaves_root_unblocked_until_second_delivery():
    """Child SendMessage followed by mid-turn SubagentHandback does not block Root after judging the first delivery."""
    import handlers

    session_id = "sess-root-twin-sm-hb"
    child_id = "child-twin-sm-hb"
    rep_sm, reason_sm = _valid_report_argdown("ask-sm-1")
    rep_hb, reason_hb = _valid_report_argdown("ask-hb-2")

    handlers.post_tool(
        _post_tool_ctx_for(
            session_id,
            tool_input={"description": "Async worker"},
            tool_response={"isAsync": True, "status": "async_launched", "agentId": child_id},
            tool="Agent",
            tool_use_id="toolu_twin_sm_spawn",
        )
    )

    # 1. Child's SendMessage wakes Root on UserPromptSubmit #1
    ups1 = handlers.user_prompt_submit(
        _prompt_ctx(session_id, f'<agent-message from="{child_id}">\n{rep_sm}\n</agent-message>')
    )
    assert ups1 is not None
    cid1 = _claims_from_notice(ups1)[0]

    # 2. While Root is mid-turn judging cid1, child closes its turn with SubagentHandback(rep_hb)
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"message": rep_hb},
                tool_response={"success": True},
                tool="SubagentHandback",
                agent_id=child_id,
                tool_use_id="toolu_twin_hb_close",
            )
        )
        is None
    )

    # 3. Root records PASS on cid1 -> outbound SendMessage and Stop in Turn 1 must proceed unblocked
    res_sm = hv.record_verdict(
        session_id=session_id,
        report_id=cid1,
        verdict="PASS",
        reason=reason_sm.format(report_id=cid1),
        tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
    )
    assert res_sm["ok"] is True
    assert hg.is_armed(session_id) is False
    assert (
        handlers.pre_tool(
            _agent_dispatch_ctx_for(
                session_id, tool="SendMessage", tool_input={"message": res_sm["verification_id"]}
            )
        )
        is None
    ), "Outbound SendMessage in Turn 1 must not be blocked by unseen SubagentHandback"
    assert (
        handlers.stop(
            dispatch.HookContext(
                client="claude", event="Stop", session_id=session_id, hooks_dir=_HOOKS_DIR
            )
        )
        is None
    )

    # 4. Turn 2 UserPromptSubmit delivers rep_hb -> arms cid2 at arrival time
    ups2 = handlers.user_prompt_submit(
        _prompt_ctx(session_id, _wrap_claude_handback(child_id, rep_hb))
    )
    assert ups2 is not None
    cid2 = _claims_from_notice(ups2)[0]
    assert cid2 != cid1
    assert hg.is_armed(session_id) is True
    assert (
        hv.record_verdict(
            session_id=session_id,
            report_id=cid2,
            verdict="PASS",
            reason=reason_hb.format(report_id=cid2),
            tracer_mod=_StubTracer(config={"endpoint": "http://x"}),
        )["ok"]
        is True
    )
    assert hg.is_armed(session_id) is False


def test_agy_schedule_wakeup_with_transcript_lag_does_not_rearm_turn1_brief(tmp_path: Path):
    """Turn 2 schedule wakeup arriving before transcript flush must not walk back and re-arm Turn 1's brief."""
    handlers = _load_plugin_module("ida_handlers_gate", _HOOKS_DIR / "handlers.py")

    session_id = "sess-agy-sched-lag"
    turn1_brief = _agy_message(
        _AGY_PEER,
        "Ask: (user_request:/crew:pull demo) Inspect the trace and send back findings.",
    )
    transcript = tmp_path / "transcript.jsonl"
    # Turn 1 flushed completely (including PLANNER_RESPONSE and SCHEDULE) before Turn 2 wakes;
    # Turn 2's schedule SYSTEM_MESSAGE (sender=<conv>/task-14) has NOT flushed to disk yet.
    transcript.write_text(
        "\n".join(
            [
                json.dumps({"step_index": 0, "type": "SYSTEM_MESSAGE", "content": turn1_brief}),
                json.dumps(
                    {
                        "step_index": 1,
                        "type": "SYSTEM_MESSAGE",
                        "content": "The following system message was injected by a SessionStart hook:\nsession: s | host: h | cwd: /workspace",
                    }
                ),
                json.dumps(
                    {"step_index": 2, "type": "PLANNER_RESPONSE", "content": "Scheduling check."}
                ),
                json.dumps({"step_index": 3, "type": "SCHEDULE", "content": "task-14 scheduled"}),
                json.dumps(
                    {"step_index": 4, "type": "PLANNER_RESPONSE", "content": "Waiting for timer."}
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    ctx_turn2 = dispatch.HookContext(
        client="agy",
        event="UserPromptSubmit",
        session_id=session_id,
        agent_type="james",
        hooks_dir=_HOOKS_DIR,
        transcript_path=str(transcript),
        raw={"invocationNum": 0, "transcriptPath": str(transcript), "conversationId": session_id},
    )

    assert hg.is_peer_report(ctx_turn2) is False
    assert hg.should_arm_hearsay(ctx_turn2) is False
    assert handlers.rule_against_hearsay(ctx_turn2) is None
    assert handlers.hearsay_arm(ctx_turn2) is None
    assert hg.is_armed(session_id) is False


def test_block_message_names_the_sender_of_each_armed_report():
    """A held agent can tell whose report each id is, without the report text being replayed."""
    session_id = "sess-blk-sender"
    sub_id = "sub-coord-2"
    hg.arm(
        session_id,
        report_id="report-one",
        judged_text="First reviewer text.",
        agent_id=sub_id,
        source_agent_id="reviewer-a",
    )
    hg.arm(
        session_id,
        report_id="report-two",
        judged_text="Second reviewer text.",
        agent_id=sub_id,
        source_agent_id="reviewer-b",
    )
    res = hg.hearsay_handler(_agent_dispatch_ctx_for(session_id, agent_id=sub_id))
    assert res is not None and res.kind == dispatch.Kind.REFUSE
    first_line = res.inject_text.splitlines()[0]
    assert "report-one (from reviewer-a)" in first_line
    assert "report-two (from reviewer-b)" in first_line
    assert "reviewer text" not in res.inject_text


def test_claude_pre_dispatch_to_subagent_start_arms_child_and_blocks_until_verdict():
    """PreToolUse(Agent) -> SubagentStart arms child slot (e.g. telegram-ida) and blocks channel/handback/Stop until verdict."""
    import handlers

    session_id = "sess-spawn-arm-tg"
    tg_child = "sub-tg-1"
    worker_child = "sub-worker-1"
    tg_prompt = "Send this confirmed update to the Telegram thread: PR #42 passed checks."
    worker_prompt = "Inspect hooks and report findings."

    # 1. Root dispatches two concurrent subagents of different types
    for tuid, stype, prompt_body in (
        ("toolu_spawn_tg", "ida-telegram:telegram-ida", tg_prompt),
        ("toolu_spawn_worker", "crew:james", worker_prompt),
    ):
        assert (
            handlers.pre_tool(
                dispatch.HookContext(
                    client="claude",
                    event="PreToolUse",
                    tool="Agent",
                    session_id=session_id,
                    hooks_dir=_HOOKS_DIR,
                    raw={
                        "tool_use_id": tuid,
                        "tool_input": {
                            "description": f"spawn {stype}",
                            "subagent_type": stype,
                            "prompt": prompt_body,
                        },
                    },
                )
            )
            is None
        )

    # 2. telegram-ida starts -> claims its own prompt and emits --agent + armed verdict command
    tg_start_res = handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id=tg_child,
            agent_type="ida-telegram:telegram-ida",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": tg_child, "agent_type": "ida-telegram:telegram-ida"},
        )
    )
    assert tg_start_res is not None
    assert f"--agent {tg_child}" in tg_start_res.inject_text
    assert hg.is_armed(session_id, agent_id=tg_child) is True
    assert hg.is_armed(session_id) is False
    tg_cid = hg.get_state(session_id, agent_id=tg_child)["report_id"]
    assert f"{tg_cid} (from main)" in tg_start_res.inject_text
    stored_tg, stored_ref = hg.get_judged(session_id, tg_cid, agent_id=tg_child)
    assert stored_tg == tg_prompt and stored_ref == "toolu_spawn_tg"

    # 3. Armed telegram-ida is blocked from Telegram mutations, SubagentHandback, and Stop
    blocked_tools = (
        "mcp__plugin_ida-telegram_telegram__send_rich_message",
        "mcp__plugin_ida-telegram_telegram__react",
        "mcp__plugin_ida-telegram_telegram__create_thread",
        "mcp__plugin_ida-telegram_telegram__edit_message",
        "SubagentHandback",
    )
    for tool_name in blocked_tools:
        res = handlers.pre_tool(
            _agent_dispatch_ctx_for(
                session_id,
                agent_id=tg_child,
                tool=tool_name,
                agent_type="ida-telegram:telegram-ida",
            )
        )
        assert res is not None and res.kind is dispatch.Kind.REFUSE, (
            f"expected {tool_name} to be refused while {tg_child} is armed"
        )
        assert f"--agent {tg_child}" in res.inject_text

    stop_res = handlers.stop(
        dispatch.HookContext(
            client="claude",
            event="Stop",
            session_id=session_id,
            agent_id=tg_child,
            agent_type="ida-telegram:telegram-ida",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": tg_child},
        )
    )
    assert stop_res is not None and stop_res.kind is dispatch.Kind.BLOCK

    # 4. Concurrent worker starts -> claims only the remaining crew:james prompt (no double-claim)
    worker_start_res = handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id=worker_child,
            agent_type="james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": worker_child, "agent_type": "james"},
        )
    )
    assert worker_start_res is not None
    assert hg.is_armed(session_id, agent_id=worker_child) is True
    worker_cid = hg.get_state(session_id, agent_id=worker_child)["report_id"]
    assert worker_cid != tg_cid
    stored_w, _ = hg.get_judged(session_id, worker_cid, agent_id=worker_child)
    assert stored_w == worker_prompt

    # 5. Disarming telegram-ida with --agent <child_id> unblocks every gated tool and Stop
    tracer = _StubTracer(config={"endpoint": "http://x"})
    verdict_res = hv.record_verdict(
        session_id=session_id,
        report_id=tg_cid,
        verdict="PASS",
        reason="Sender was instructed to deliver this Telegram update.",
        tracer_mod=tracer,
        agent_id=tg_child,
    )
    assert verdict_res["ok"] is True
    assert hg.is_armed(session_id, agent_id=tg_child) is False
    for tool_name in blocked_tools:
        assert (
            handlers.pre_tool(
                _agent_dispatch_ctx_for(
                    session_id,
                    agent_id=tg_child,
                    tool=tool_name,
                    agent_type="ida-telegram:telegram-ida",
                    tool_input={"message": verdict_res["verification_id"]},
                )
            )
            is None
        )
    assert (
        handlers.stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                session_id=session_id,
                agent_id=tg_child,
                agent_type="ida-telegram:telegram-ida",
                hooks_dir=_HOOKS_DIR,
                raw={"agent_id": tg_child},
            )
        )
        is None
    )

    # 6. A SubagentStart with no pending spawn prompt stays unarmed and still emits --agent hint
    extra_res = handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id="sub-untracked-1",
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "sub-untracked-1"},
        )
    )
    assert extra_res is not None and "--agent sub-untracked-1" in extra_res.inject_text
    assert hg.is_armed(session_id, agent_id="sub-untracked-1") is False


def test_root_and_parent_send_message_arm_child_slot():
    """Root->child and parent->child SendMessage PostToolUse arm the child slot without arming sender."""
    import handlers

    session_id = "sess-sendmsg-downward"
    root_child = "child-of-root-1"
    sub_parent = "sub-parent-1"
    sub_child = "child-of-sub-1"
    tracer = _StubTracer(config={"endpoint": "http://x"})

    # 1. Root spawns root_child (registered at SubagentStart even before PostToolUse(Agent))
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_root_c1",
                    "tool_input": {"subagent_type": "crew:james", "prompt": "Initial brief."},
                },
            )
        )
        is None
    )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id=root_child,
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": root_child, "agent_type": "crew:james"},
        )
    )
    init_cid = hg.get_state(session_id, agent_id=root_child)["report_id"]
    hv.record_verdict(
        session_id=session_id,
        report_id=init_cid,
        verdict="PASS",
        reason="Initial brief authorized.",
        tracer_mod=tracer,
        agent_id=root_child,
    )
    assert hg.is_armed(session_id, agent_id=root_child) is False

    # Root sends follow-up SendMessage to root_child -> arms root_child, leaves Root unarmed
    root_sm = _post_tool_ctx_for(
        session_id,
        tool_input={"to": root_child, "message": "Also check the timeout branch."},
        tool_response={"success": True},
        tool="SendMessage",
        agent_id="",
        tool_use_id="toolu_root_sm",
    )
    assert handlers.post_tool(root_sm) is None
    assert hg.is_armed(session_id) is False
    assert hg.is_armed(session_id, agent_id=root_child) is True
    root_sm_cid = hg.get_state(session_id, agent_id=root_child)["report_id"]
    assert hg.label_report(session_id, root_sm_cid, agent_id=root_child).endswith("(from main)")
    refuse_child = handlers.pre_tool(
        _agent_dispatch_ctx_for(session_id, agent_id=root_child, tool="SubagentHandback")
    )
    assert refuse_child is not None and refuse_child.kind is dispatch.Kind.REFUSE

    # 2. Parent subagent spawns sub_child, then sends follow-up SendMessage -> arms sub_child
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Spawn child", "name": "leaf-worker"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": sub_child},
                tool="Agent",
                agent_id=sub_parent,
                tool_use_id="toolu_parent_spawn",
            )
        )
        is None
    )
    parent_sm = _post_tool_ctx_for(
        session_id,
        tool_input={"to": "leaf-worker", "message": "Re-run with verbose logging."},
        tool_response={"success": True},
        tool="SendMessage",
        agent_id=sub_parent,
        tool_use_id="toolu_parent_sm",
    )
    assert handlers.post_tool(parent_sm) is None
    assert hg.is_armed(session_id, agent_id=sub_parent) is False
    assert hg.is_armed(session_id, agent_id=sub_child) is True
    sub_sm_cid = hg.get_state(session_id, agent_id=sub_child)["report_id"]
    assert hg.label_report(session_id, sub_sm_cid, agent_id=sub_child).endswith(
        f"(from {sub_parent})"
    )


@pytest.mark.parametrize(
    ("tool", "should_block"),
    [
        ("mcp__plugin_ida-telegram_telegram__send_rich_message", True),
        ("mcp__plugin_ida-telegram_telegram__edit_message", True),
        ("mcp__plugin_ida-telegram_telegram__react", True),
        ("mcp__plugin_ida-telegram_telegram__create_thread", True),
        ("mcp__plugin_ida-telegram_telegram__rename_thread", True),
        ("mcp__plugin_ida-telegram_telegram__close_thread", True),
        ("mcp__plugin_ida-telegram_telegram__delete_thread", True),
        ("mcp__plugin_ida-telegram_telegram__reopen_thread", True),
        ("mcp__plugin_ida-telegram_telegram__edit_general_thread", True),
        ("mcp__plugin_ida-telegram_telegram__edit_message_reply_markup", True),
        ("mcp__plugin_ida-telegram_telegram__edit_message_widget_data", True),
        ("mcp__plugin_ida-telegram_telegram__answer_widget_query", True),
        ("mcp__plugin_ida-telegram_telegram__forward_messages", True),
        ("mcp__plugin_ida-telegram_telegram__copy_messages", True),
        ("mcp__plugin_ida-telegram_telegram__delete_messages", True),
        ("mcp__plugin_ida-telegram_telegram__pin_message", True),
        ("mcp__plugin_ida-telegram_telegram__unpin_message", True),
        ("mcp__plugin_ida-telegram_telegram__unpin_all_messages", True),
        ("mcp__plugin_ida-telegram_telegram__unpin_all_thread_messages", True),
        ("mcp__plugin_ida-telegram_telegram__close_question", True),
        ("mcp__plugin_ida-telegram_telegram__stop_poll", True),
        ("mcp__hearthbot__post_message", True),
        ("mcp__hearthbot__update_message", True),
        ("mcp__hearthbot__reply", True),
        ("mcp__hearthbot__request_decision", True),
        ("mcp__hearthbot__post_widget", True),
        ("mcp__hearthbot__edit_message", True),
        ("mcp__hearthbot__react", True),
        ("mcp__discord__pin_message", True),
        ("mcp__plugin_ida-telegram_telegram__list_threads", False),
        ("mcp__plugin_ida-telegram_telegram__list_questions", False),
        ("mcp__plugin_ida-telegram_telegram__get_messages", False),
        ("mcp__hearthbot__list_threads", False),
        ("mcp__hearthbot__list_questions", False),
        ("mcp__hearthbot__get_project_settings", False),
        ("mcp__hearthbot__read_thread", False),
        ("mcp__hearthbot__read_project_chat", False),
        ("mcp__hearthbot__read_messages_by_id", False),
        ("mcp__hearthbot__no_reply_needed", False),
        ("mcp__hearthbot__update_status", False),
        ("mcp__hearthbot__update_project_settings", False),
        ("mcp__hearthbot__this_task", False),
        ("mcp__hearthbot__set_thread_resolved", False),
        ("mcp__discord__get_thread", False),
    ],
)
def test_widened_channel_reply_tools_block_mutations_and_allow_reads(tool: str, should_block: bool):
    """is_channel_reply_tool blocks user-visible channel mutations while leaving read-only list_*/get_* unblocked."""
    session_id = f"sess-widen-{tool}"
    hg.arm(session_id, report_id="report-widen-1")
    assert hg.is_channel_reply_tool(tool) is should_block
    res = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool=tool,
            session_id=session_id,
            agent_type="ida-telegram:telegram-ida",
        )
    )
    if should_block:
        assert res is not None and res.kind is dispatch.Kind.REFUSE
    else:
        assert res is None


def test_duet_verdict_recording_allowed_while_armed_and_unblocks_post():
    """Recording a verdict via Bash stays unblocked while armed and unblocks Duet posts once disarmed."""
    session_id = "sess-duet-verdict-unblocks"
    hg.arm(session_id, report_id="report-duet-1")

    bash_res = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="Bash",
            session_id=session_id,
        )
    )
    assert bash_res is None

    blocked = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__hearthbot__post_message",
            session_id=session_id,
        )
    )
    assert blocked is not None and blocked.kind is dispatch.Kind.REFUSE

    hg.disarm(session_id, report_id="report-duet-1", verdict="PASS", reason="verified")

    unblocked = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__hearthbot__post_message",
            session_id=session_id,
        )
    )
    assert unblocked is None


@pytest.mark.parametrize(
    ("case", "prompt", "expected_id", "expected_sender"),
    [
        (
            "coordinator_relay",
            '<coordinator-relay from="ida" id="rel-coord-1">Please check PR #12.</coordinator-relay>',
            "rel-coord-1",
            "ida",
        ),
        (
            "relay",
            '<relay from="peer-a" id="rel-peer-1">Handing over analysis.</relay>',
            "rel-peer-1",
            "peer-a",
        ),
        (
            "wake_thread_message_relay",
            (
                '<wake reason="thread-message" current-time="2026-12-10T01:00:00Z">\n'
                '  <project id="chan_x"><thread ts="t1">\n'
                '    <message from="system" trust="relay">task title: T1</message>\n'
                '    <message trigger="true" trust="relay" author-id="coord-1" id="tm-1">'
                "Check the deployment status.</message>\n"
                "  </thread></project>\n"
                "</wake>"
            ),
            "tm-1",
            "coord-1",
        ),
        (
            "wake_thread_activity_peer",
            (
                '<wake reason="thread-activity" current-time="2026-12-10T01:00:00Z">\n'
                '  <project id="chan_x"><thread ts="t2">\n'
                '    <message trigger="true" from="peer" trust="peer" author-id="peer-2" id="tp-1">'
                "Peer verification complete.</message>\n"
                "  </thread></project>\n"
                "</wake>"
            ),
            "tp-1",
            "peer-2",
        ),
    ],
)
def test_relay_peer_envelopes_and_thread_message_wakes_arm_gate(
    case: str, prompt: str, expected_id: str, expected_sender: str
):
    """<coordinator-relay>, <relay>, <wake reason='thread-message'>, and trust='relay'/'peer' messages arm the gate."""
    session_id = f"sess-relay-{case}"
    ctx = _prompt_ctx(session_id, prompt)
    assert hg.is_peer_report(ctx) is True
    res = hg.hearsay_arm(ctx)
    assert res is not None
    assert hg.is_armed(session_id) is True
    assert hg.get_state(session_id)["report_id"] == expected_id
    assert f"{expected_id} (from {expected_sender})" in res.inject_text

    blk = hg.hearsay_handler(_agent_dispatch_ctx(session_id))
    assert blk is not None and blk.kind is dispatch.Kind.REFUSE


def test_thread_message_wake_human_or_non_trigger_stays_disarmed():
    """Human, system, and non-triggering messages inside <wake reason='thread-message'> do not arm."""
    for idx, msg_tag in enumerate(
        (
            '<message trigger="true" from="human" trust="relay">User asked a question.</message>',
            '<message trigger="true" from="system" trust="relay">System notice.</message>',
            '<message trigger="false" from="agent" trust="relay">Historical message.</message>',
            '<message from="agent" trust="relay">Historical without trigger.</message>',
        )
    ):
        prompt = f'<wake reason="thread-message"><thread ts="t1">{msg_tag}</thread></wake>'
        session_id = f"sess-tm-ignore-{idx}"
        ctx = _prompt_ctx(session_id, prompt)
        assert hg.is_peer_report(ctx) is False
        assert hg.hearsay_arm(ctx) is None
        assert hg.is_armed(session_id) is False


def test_task_notification_pointer_stub_with_trailing_transcript_footer_stays_disarmed():
    """<task-notification> pointer stub with trailing transcript-path line stays disarmed without stripping real reports."""
    pointer_with_footer = (
        "<task-notification>\n"
        "<task-id>a1b2c3d4e5f600112</task-id>\n"
        "<status>completed</status>\n"
        "<result>This agent's report was delivered to you as a message from "
        '"a1b2c3d4e5f600112" (its SubagentHandback call). Read it there; it is not '
        "repeated here.\n\n"
        "Full transcript available at: /tmp/claude-1000/workspace/tasks/a1b2c3d4e5f600112.output\n"
        "</result>\n"
        "</task-notification>"
    )
    sess_ptr = "sess-ptr-footer-disarmed"
    assert hg.hearsay_arm(_prompt_ctx(sess_ptr, pointer_with_footer)) is None
    assert hg.is_armed(sess_ptr) is False

    # Actual report content alongside a transcript footer MUST still arm
    report_with_footer = (
        "<task-notification>\n"
        "<task-id>a1b2c3d4e5f600113</task-id>\n"
        "<status>completed</status>\n"
        "<result>This agent's report was delivered to you as a message from "
        '"a1b2c3d4e5f600113" (its SubagentHandback call). Read it there; it is not repeated here.\n'
        "Additional finding: tests failed on line 42.\n\n"
        "Full transcript available at: /tmp/claude-1000/workspace/tasks/a1b2c3d4e5f600113.output\n"
        "</result>\n"
        "</task-notification>"
    )
    sess_rep = "sess-report-footer-armed"
    assert hg.hearsay_arm(_prompt_ctx(sess_rep, report_with_footer)) is not None
    assert hg.is_armed(sess_rep) is True


def test_failed_agent_dispatch_cleans_up_pending_spawn_state():
    """Failed Agent PostToolUse(is_error=True) and PostToolUseFailure pop pending_spawn_* so next SubagentStart gets its own prompt."""
    import handlers

    # Case 1: PostToolUse with is_error=True
    sess_err = "sess-failed-posttool"
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_err,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_fail_1",
                    "tool_input": {
                        "subagent_type": "crew:james",
                        "name": "failed-worker",
                        "prompt": "Stale prompt from failed Agent call.",
                    },
                },
            )
        )
        is None
    )
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                sess_err,
                tool_input={
                    "subagent_type": "crew:james",
                    "prompt": "Stale prompt from failed Agent call.",
                },
                tool_response={"is_error": True, "error": "spawn rejected"},
                tool="Agent",
                tool_use_id="toolu_fail_1",
            )
        )
        is None
    )
    parents_err = json.loads(
        (hg._state_dir() / f"{sess_err}.parents.json").read_text(encoding="utf-8")
    )
    for key in (
        "pending_spawns",
        "pending_spawn_names",
        "pending_spawn_prompts",
        "pending_spawn_types",
        "pending_spawn_agents",
    ):
        assert "toolu_fail_1" not in (parents_err.get(key) or {})

    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_err,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_real_1",
                    "tool_input": {
                        "subagent_type": "crew:james",
                        "prompt": "Real brief for succeeding Agent call.",
                    },
                },
            )
        )
        is None
    )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=sess_err,
            agent_id="child-real-1",
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "child-real-1", "agent_type": "crew:james"},
        )
    )
    assert hg.is_armed(sess_err, agent_id="child-real-1") is True
    cid_1 = hg.get_state(sess_err, agent_id="child-real-1")["report_id"]
    stored_1, ref_1 = hg.get_judged(sess_err, cid_1, agent_id="child-real-1")
    assert stored_1 == "Real brief for succeeding Agent call."
    assert ref_1 == "toolu_real_1"

    # Case 2: PostToolUseFailure
    sess_fail = "sess-failed-posttoolfailure"
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_fail,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_fail_2",
                    "tool_input": {
                        "subagent_type": "crew:james",
                        "prompt": "Stale prompt from PostToolUseFailure.",
                    },
                },
            )
        )
        is None
    )
    handlers.post_tool_failure(
        dispatch.HookContext(
            client="claude",
            event="PostToolUseFailure",
            tool="Agent",
            session_id=sess_fail,
            hooks_dir=_HOOKS_DIR,
            raw={"tool_use_id": "toolu_fail_2", "error": "tool execution failed"},
        )
    )
    parents_fail = json.loads(
        (hg._state_dir() / f"{sess_fail}.parents.json").read_text(encoding="utf-8")
    )
    for key in (
        "pending_spawns",
        "pending_spawn_names",
        "pending_spawn_prompts",
        "pending_spawn_types",
        "pending_spawn_agents",
    ):
        assert "toolu_fail_2" not in (parents_fail.get(key) or {})

    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_fail,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_real_2",
                    "tool_input": {
                        "subagent_type": "crew:james",
                        "prompt": "Real brief after PostToolUseFailure.",
                    },
                },
            )
        )
        is None
    )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=sess_fail,
            agent_id="child-real-2",
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "child-real-2", "agent_type": "crew:james"},
        )
    )
    assert hg.is_armed(sess_fail, agent_id="child-real-2") is True
    cid_2 = hg.get_state(sess_fail, agent_id="child-real-2")["report_id"]
    stored_2, ref_2 = hg.get_judged(sess_fail, cid_2, agent_id="child-real-2")
    assert stored_2 == "Real brief after PostToolUseFailure."
    assert ref_2 == "toolu_real_2"


def test_concurrent_omitted_subagent_type_defaults_to_general_purpose():
    """Concurrent Agent spawn with omitted subagent_type matches SubagentStart(agent_type='general-purpose')."""
    import handlers

    session_id = "sess-concurrent-general-purpose"
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_gp_1",
                    "tool_input": {"prompt": "General-purpose brief without explicit type."},
                },
            )
        )
        is None
    )
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=session_id,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_typed_1",
                    "tool_input": {
                        "subagent_type": "crew:james",
                        "prompt": "Typed brief for crew:james.",
                    },
                },
            )
        )
        is None
    )

    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id="gp-child-1",
            agent_type="general-purpose",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "gp-child-1", "agent_type": "general-purpose"},
        )
    )
    assert hg.is_armed(session_id, agent_id="gp-child-1") is True
    gp_cid = hg.get_state(session_id, agent_id="gp-child-1")["report_id"]
    gp_text, gp_ref = hg.get_judged(session_id, gp_cid, agent_id="gp-child-1")
    assert gp_text == "General-purpose brief without explicit type."
    assert gp_ref == "toolu_gp_1"

    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=session_id,
            agent_id="typed-child-1",
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "typed-child-1", "agent_type": "crew:james"},
        )
    )
    assert hg.is_armed(session_id, agent_id="typed-child-1") is True
    typed_cid = hg.get_state(session_id, agent_id="typed-child-1")["report_id"]
    typed_text, typed_ref = hg.get_judged(session_id, typed_cid, agent_id="typed-child-1")
    assert typed_text == "Typed brief for crew:james."
    assert typed_ref == "toolu_typed_1"


@pytest.mark.parametrize(
    ("case", "payload"),
    [
        ("dict_shutdown_request", {"type": "shutdown_request", "reason": "done"}),
        ("dict_shutdown_response", {"type": "shutdown_response", "approve": True}),
        ("dict_idle_notification", {"type": "idle_notification", "from": "w2"}),
        ("json_shutdown_request", json.dumps({"type": "shutdown_request", "reason": "done"})),
        ("json_shutdown_response", json.dumps({"type": "shutdown_response", "approve": True})),
        ("json_idle_notification", json.dumps({"type": "idle_notification", "from": "w2"})),
    ],
)
def test_send_message_structured_protocol_payloads_leave_target_disarmed(case: str, payload):
    """SendMessage with structured non-report protocol payloads (dict or JSON string) does not arm target."""
    import handlers

    session_id = f"sess-sm-proto-{case}"
    worker_id = "worker-proto-1"

    # Register known subagent w1
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                session_id,
                tool_input={"description": "Spawn w1", "name": "w1"},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": worker_id},
                tool="Agent",
                tool_use_id="toolu_spawn_w1",
            )
        )
        is None
    )

    sm_ctx = _post_tool_ctx_for(
        session_id,
        tool_input={"to": "w1", "message": payload},
        tool_response={"success": True},
        tool="SendMessage",
        tool_use_id=f"toolu_proto_{case}",
    )
    assert handlers.post_tool(sm_ctx) is None
    assert hg.is_armed(session_id, agent_id=worker_id) is False
    stop_res = handlers.stop(
        dispatch.HookContext(
            client="claude",
            event="Stop",
            session_id=session_id,
            agent_id=worker_id,
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": worker_id},
        )
    )
    assert stop_res is None


def test_relay_tag_boundary_excludes_relayed_and_relay_notes():
    """<relayed> and <relay-notes> tags do not false-positive match <relay> peer envelopes."""
    for idx, prompt in enumerate(
        (
            "<relayed>User quoted a relayed note.</relayed>",
            "<relay-notes>Draft notes for the meeting.</relay-notes>",
        )
    ):
        session_id = f"sess-relay-boundary-{idx}"
        ctx = _prompt_ctx(session_id, prompt)
        assert hg.is_peer_report(ctx) is False
        assert hg.hearsay_arm(ctx) is None
        assert hg.is_armed(session_id) is False


def test_subagent_start_async_before_start_and_sidecar_matching(tmp_path: Path):
    """Async PostToolUse(Agent) binds pending_spawn_agents before SubagentStart; sidecar toolUseId and resume fallback resolve exact prompts."""
    import handlers

    # 1. Async PostToolUse before SubagentStart binds agent_id -> exact tool_use_id
    sess_async = "sess-async-before-start"
    for tuid, prompt in (
        ("toolu_async_a", "Brief A for first worker."),
        ("toolu_async_b", "Brief B for second worker."),
    ):
        assert (
            handlers.pre_tool(
                dispatch.HookContext(
                    client="claude",
                    event="PreToolUse",
                    tool="Agent",
                    session_id=sess_async,
                    hooks_dir=_HOOKS_DIR,
                    raw={
                        "tool_use_id": tuid,
                        "tool_input": {"subagent_type": "crew:james", "prompt": prompt},
                    },
                )
            )
            is None
        )
    # Second spawn completes async_launched first
    assert (
        handlers.post_tool(
            _post_tool_ctx_for(
                sess_async,
                tool_input={"subagent_type": "crew:james", "prompt": "Brief B for second worker."},
                tool_response={"isAsync": True, "status": "async_launched", "agentId": "child-b"},
                tool="Agent",
                tool_use_id="toolu_async_b",
            )
        )
        is None
    )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=sess_async,
            agent_id="child-b",
            agent_type="crew:james",
            hooks_dir=_HOOKS_DIR,
            raw={"agent_id": "child-b", "agent_type": "crew:james"},
        )
    )
    cid_b = hg.get_state(sess_async, agent_id="child-b")["report_id"]
    text_b, ref_b = hg.get_judged(sess_async, cid_b, agent_id="child-b")
    assert text_b == "Brief B for second worker."
    assert ref_b == "toolu_async_b"

    # 2. Sidecar meta.json toolUseId selects exact prompt among same-type spawns
    sess_sc = "sess-sidecar-match"
    transcript = tmp_path / "main.jsonl"
    transcript.write_text("", encoding="utf-8")
    sidecar = tmp_path / "agent-child-sc2.meta.json"
    sidecar.write_text(json.dumps({"toolUseId": "toolu_sc_2"}), encoding="utf-8")
    for tuid, prompt in (
        ("toolu_sc_1", "Sidecar brief 1."),
        ("toolu_sc_2", "Sidecar brief 2."),
    ):
        assert (
            handlers.pre_tool(
                dispatch.HookContext(
                    client="claude",
                    event="PreToolUse",
                    tool="Agent",
                    session_id=sess_sc,
                    hooks_dir=_HOOKS_DIR,
                    raw={
                        "tool_use_id": tuid,
                        "tool_input": {"subagent_type": "crew:james", "prompt": prompt},
                    },
                )
            )
            is None
        )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=sess_sc,
            agent_id="child-sc2",
            agent_type="crew:james",
            transcript_path=str(transcript),
            hooks_dir=_HOOKS_DIR,
            raw={
                "agent_id": "child-sc2",
                "agent_type": "crew:james",
                "transcript_path": str(transcript),
            },
        )
    )
    cid_sc = hg.get_state(sess_sc, agent_id="child-sc2")["report_id"]
    text_sc, ref_sc = hg.get_judged(sess_sc, cid_sc, agent_id="child-sc2")
    assert text_sc == "Sidecar brief 2."
    assert ref_sc == "toolu_sc_2"

    # 3. Resumed agent whose sidecar still carries original toolUseId falls through to pending_spawn_agents
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                session_id=sess_sc,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_use_id": "toolu_sc_resume",
                    "tool_input": {
                        "resume": "child-sc2",
                        "subagent_type": "crew:james",
                        "prompt": "Resumed follow-up brief.",
                    },
                },
            )
        )
        is None
    )
    handlers.subagent_start(
        dispatch.HookContext(
            client="claude",
            event="SubagentStart",
            session_id=sess_sc,
            agent_id="child-sc2",
            agent_type="crew:james",
            transcript_path=str(transcript),
            hooks_dir=_HOOKS_DIR,
            raw={
                "agent_id": "child-sc2",
                "agent_type": "crew:james",
                "transcript_path": str(transcript),
            },
        )
    )
    slot_resumed = hg.get_state(sess_sc, agent_id="child-sc2")
    pending_ids = slot_resumed.get("report_ids") or [slot_resumed.get("report_id")]
    judged_texts = [hg.get_judged(sess_sc, rid, agent_id="child-sc2")[0] for rid in pending_ids]
    assert "Resumed follow-up brief." in judged_texts


def test_pending_spawn_prompt_maps_enforce_independent_fifo_cap():
    """pending_spawn_prompts/types/agents enforce a 100-entry FIFO cap even after pending_spawns entries pop."""
    import handlers

    session_id = "sess-fifo-cap"
    for i in range(105):
        tuid = f"toolu_fifo_{i}"
        assert (
            handlers.pre_tool(
                dispatch.HookContext(
                    client="claude",
                    event="PreToolUse",
                    tool="Agent",
                    session_id=session_id,
                    hooks_dir=_HOOKS_DIR,
                    raw={
                        "tool_use_id": tuid,
                        "tool_input": {"subagent_type": "crew:james", "prompt": f"Prompt {i}"},
                    },
                )
            )
            is None
        )
        # Async launch pops pending_spawns[tuid] while keeping pending_spawn_prompts/types/agents
        assert (
            handlers.post_tool(
                _post_tool_ctx_for(
                    session_id,
                    tool_input={"subagent_type": "crew:james", "prompt": f"Prompt {i}"},
                    tool_response={
                        "isAsync": True,
                        "status": "async_launched",
                        "agentId": f"c-{i}",
                    },
                    tool="Agent",
                    tool_use_id=tuid,
                )
            )
            is None
        )

    parents = json.loads(
        (hg._state_dir() / f"{session_id}.parents.json").read_text(encoding="utf-8")
    )
    assert len(parents["pending_spawn_prompts"]) <= 100
    assert len(parents["pending_spawn_types"]) <= 100
    assert len(parents["pending_spawn_agents"]) <= 100
    assert "toolu_fifo_0" not in parents["pending_spawn_prompts"]
    assert "toolu_fifo_104" in parents["pending_spawn_prompts"]


def test_disarm_gates_subsequent_relay_only_for_gate_armed_reports():
    """Gate-armed disarm requires verdict proof on next relay; out-of-band task checks do not."""
    sid = "sess-unproven-1"
    hg.arm(
        sid,
        "report-11112222",
        armed_via="PostToolUse",
        judged_text="Claim A",
        source_agent_id="worker-1",
    )
    hg.disarm(
        sid,
        "report-11112222",
        "PASS",
        "Argdown structure, logical integrity, consistency, and evidence suffice.",
        verification_id="verdict-aaaa1111",
    )
    refused = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="SubagentHandback",
            session_id=sid,
            hooks_dir=_HOOKS_DIR,
            raw={"tool_input": {"message": "Done without citing verdict."}},
        )
    )
    assert refused is not None and refused.kind == dispatch.Kind.REFUSE
    assert "verdict-aaaa1111" in refused.inject_text

    # Out-of-band task check (unarmed report) does not block subsequent relay
    sid_oob = "sess-unproven-oob"
    hg.disarm(
        sid_oob,
        "aops_deadbeef",
        "PASS",
        "Task report checked out of band.",
        verification_id="verdict-bbbb2222",
    )
    assert (
        hg.hearsay_handler(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="SubagentHandback",
                session_id=sid_oob,
                hooks_dir=_HOOKS_DIR,
                raw={"tool_input": {"message": "Regular handback."}},
            )
        )
        is None
    )


def test_unproven_verdicts_blocks_inter_agent_tools_until_cited():
    """PreToolUse refuses inter-agent handbacks/dispatches missing verdict-<8hex> and clears once cited."""
    sid = "sess-unproven-2"
    hg.arm(
        sid,
        "report-22223333",
        armed_via="PostToolUse",
        judged_text="Claim B",
        source_agent_id="child-1",
        agent_id="sub-1",
    )
    hg.disarm(
        sid,
        "report-22223333",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-cccc3333-short-slug",
        agent_id="sub-1",
    )

    for tool, tool_input in [
        ("SubagentHandback", {"message": "All done, no verdict cited."}),
        ("SendMessage", {"to": "parent", "message": "Relaying without proof."}),
        ("send_message", {"Recipient": "parent", "Message": "Relaying without proof."}),
        ("Agent", {"subagent_type": "crew:james", "prompt": "Dispatch without proof."}),
        ("invoke_subagent", {"TypeName": "james", "Prompt": "Dispatch without proof."}),
        ("message_coordinator", {"message": "Coordinator update without proof."}),
    ]:
        res = hg.hearsay_handler(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool=tool,
                session_id=sid,
                agent_id="sub-1",
                hooks_dir=_HOOKS_DIR,
                raw={"tool_input": tool_input},
            )
        )
        assert res is not None, f"expected refusal for {tool}"
        assert res.kind == dispatch.Kind.REFUSE
        assert "verdict-cccc3333" in res.inject_text

    # Once cited (8-hex prefix suffices), tool passes and subsequent relays no longer require it
    allowed = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="SubagentHandback",
            session_id=sid,
            agent_id="sub-1",
            hooks_dir=_HOOKS_DIR,
            raw={
                "tool_input": {
                    "message": "Checked Argdown, logic, consistency, and evidence (verdict-cccc3333)."
                }
            },
        )
    )
    assert allowed is None
    follow_up = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="Agent",
            session_id=sid,
            agent_id="sub-1",
            hooks_dir=_HOOKS_DIR,
            raw={"tool_input": {"subagent_type": "crew:james", "prompt": "Next task."}},
        )
    )
    assert follow_up is None


def test_unproven_verdicts_allows_protocol_and_channel_tools_without_clearing():
    """Protocol SendMessage payloads and user-facing channel/question tools pass without clearing proof requirement."""
    sid = "sess-unproven-3"
    hg.arm(
        sid,
        "report-33334444",
        armed_via="PostToolUse",
        judged_text="Claim C",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid,
        "report-33334444",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-dddd4444",
    )

    for tool, tool_input in [
        (
            "SendMessage",
            {"to": "child-1", "message": {"type": "shutdown_request", "reason": "done"}},
        ),
        ("update_message", {"message_id": "m1", "text": "Clean user markdown reply."}),
        ("post_message", {"text": "Clean user markdown reply."}),
        ("telegram_send_message", {"text": "Clean user markdown reply."}),
        ("AskUserQuestion", {"question": "Proceed?"}),
        ("dump", {"reason": "session end"}),
    ]:
        res = hg.hearsay_handler(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool=tool,
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={"tool_input": tool_input},
            )
        )
        assert res is None, f"expected {tool} not to be blocked by unproven_verdicts"

    # Must still refuse an inter-agent relay omitting verdict-dddd4444
    still_blocked = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="SendMessage",
            session_id=sid,
            hooks_dir=_HOOKS_DIR,
            raw={"tool_input": {"to": "peer", "message": "Relay without verdict."}},
        )
    )
    assert still_blocked is not None and still_blocked.kind == dispatch.Kind.REFUSE
    assert "verdict-dddd4444" in still_blocked.inject_text


def test_unproven_verdicts_respects_override(monkeypatch):
    """Override env var from policy bypasses unproven_verdicts holds."""
    sid = "sess-unproven-override"
    hg.arm(
        sid,
        "report-44445555",
        armed_via="PostToolUse",
        judged_text="Claim D",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid,
        "report-44445555",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-eeee5555",
    )
    monkeypatch.setenv(_POLICY["hearsay"]["override_vars"][0], "1")
    res = hg.hearsay_handler(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="SubagentHandback",
            session_id=sid,
            hooks_dir=_HOOKS_DIR,
            raw={"tool_input": {"message": "No verdict id"}},
        )
    )
    assert res is None


def test_unproven_verdicts_agy_toolcall_args_enforced_and_cleared():
    """Antigravity PreToolUse payloads (toolCall.args -> ctx.tool_input) enforce and clear verdict proof."""
    sid = "sess-unproven-agy"
    hg.arm(
        sid,
        "report-55556666",
        armed_via="PreInvocation",
        judged_text="Claim E",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid,
        "report-55556666",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-ffff6666",
    )

    for tool_name, args_missing in [
        ("send_message", {"Recipient": "parent", "Message": "Relaying without verdict."}),
        ("invoke_subagent", {"TypeName": "james", "Prompt": "Dispatch without verdict."}),
    ]:
        ctx_missing = dispatch.normalize(
            "agy",
            "PreToolUse",
            {"session_id": sid, "toolCall": {"name": tool_name, "args": args_missing}},
            hooks_dir=_HOOKS_DIR,
        )
        res_missing = hg.hearsay_handler(ctx_missing)
        assert res_missing is not None and res_missing.kind == dispatch.Kind.REFUSE
        assert "verdict-ffff6666" in res_missing.inject_text

    ctx_ok = dispatch.normalize(
        "agy",
        "PreToolUse",
        {
            "session_id": sid,
            "toolCall": {
                "name": "send_message",
                "args": {"Recipient": "parent", "Message": "Checked (verdict-ffff6666)."},
            },
        },
        hooks_dir=_HOOKS_DIR,
    )
    assert hg.hearsay_handler(ctx_ok) is None

    # Cleared after cited on agy
    ctx_next = dispatch.normalize(
        "agy",
        "PreToolUse",
        {
            "session_id": sid,
            "toolCall": {
                "name": "invoke_subagent",
                "args": {"TypeName": "james", "Prompt": "Follow-on task."},
            },
        },
        hooks_dir=_HOOKS_DIR,
    )
    assert hg.hearsay_handler(ctx_next) is None


def test_fresh_human_user_prompt_clears_stale_unproven_verdicts():
    """After a user-facing reply, a fresh human UserPromptSubmit clears stale unproven_verdicts."""
    import handlers

    sid = "sess-unproven-human-turn2"
    hg.arm(
        sid,
        "report-66667777",
        armed_via="PostToolUse",
        judged_text="Claim F",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid,
        "report-66667777",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-12345678",
    )

    # User-facing reply passes without clearing
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="update_message",
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={"tool_input": {"message_id": "m1", "text": "Clean markdown reply."}},
            )
        )
        is None
    )

    # Turn 2: fresh human prompt arrives (no incoming agent envelope)
    assert handlers.user_prompt_submit(_prompt_ctx(sid, "Start a brand new task.")) is None

    # Turn 2 downward dispatch must proceed unblocked without citing Turn 1's verdict
    assert (
        handlers.pre_tool(
            _agent_dispatch_ctx_for(
                sid,
                tool="Agent",
                tool_input={"subagent_type": "crew:james", "prompt": "Fresh task."},
            )
        )
        is None
    )


def test_non_human_wakes_and_agy_step1_do_not_clear_unproven_verdicts(tmp_path: Path):
    """agy invocationNum>=1, agy SYSTEM_MESSAGE wakes, and Claude non-claim wakes preserve verdict proof holds."""
    import handlers

    # 1. agy invocationNum=1 mid-turn PreInvocation preserves unproven_verdicts
    sid_agy = "sess-unproven-agy-step1"
    hg.arm(
        sid_agy,
        "report-77778888",
        armed_via="PreInvocation",
        judged_text="Claim G",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid_agy,
        "report-77778888",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-aaaa2222",
    )
    agy_step1 = dispatch.normalize(
        "agy",
        "PreInvocation",
        {"session_id": sid_agy, "invocationNum": 1},
        hooks_dir=_HOOKS_DIR,
    )
    assert handlers.user_prompt_submit(agy_step1) is None
    refused_agy = handlers.pre_tool(
        dispatch.normalize(
            "agy",
            "PreToolUse",
            {
                "session_id": sid_agy,
                "toolCall": {
                    "name": "send_message",
                    "args": {"Recipient": "parent", "Message": "No verdict."},
                },
            },
            hooks_dir=_HOOKS_DIR,
        )
    )
    assert refused_agy is not None and refused_agy.kind == dispatch.Kind.REFUSE
    assert "verdict-aaaa2222" in refused_agy.inject_text

    # 2. agy SYSTEM_MESSAGE timer/idle wake preserves unproven_verdicts
    sid_sys = "sess-unproven-agy-syswake"
    transcript = tmp_path / "agy_syswake.jsonl"
    transcript.write_text(
        json.dumps(
            {
                "type": "SYSTEM_MESSAGE",
                "content": "<SYSTEM_MESSAGE>Timer fired: check status.</SYSTEM_MESSAGE>",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    hg.arm(
        sid_sys,
        "report-88889999",
        armed_via="PreInvocation",
        judged_text="Claim H",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid_sys,
        "report-88889999",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-bbbb3333",
    )
    agy_sys = dispatch.normalize(
        "agy",
        "PreInvocation",
        {"session_id": sid_sys, "invocationNum": 0, "transcript_path": str(transcript)},
        hooks_dir=_HOOKS_DIR,
    )
    assert handlers.user_prompt_submit(agy_sys) is None
    refused_sys = handlers.pre_tool(
        dispatch.normalize(
            "agy",
            "PreToolUse",
            {
                "session_id": sid_sys,
                "toolCall": {
                    "name": "send_message",
                    "args": {"Recipient": "parent", "Message": "No verdict."},
                },
            },
            hooks_dir=_HOOKS_DIR,
        )
    )
    assert refused_sys is not None and refused_sys.kind == dispatch.Kind.REFUSE
    assert "verdict-bbbb3333" in refused_sys.inject_text

    # 3. Claude <task-notification>, idle_notification, [Notice], and pointer wakes preserve unproven_verdicts
    for idx, wake_text in enumerate(
        [
            "<task-notification><task-id>t1</task-id><status>completed</status><summary>Done</summary></task-notification>",
            '<teammate-message teammate_id="worker@team">\n{"type":"idle_notification","from":"worker","idleReason":"available"}\n</teammate-message>',
            "[Notice] Background task finished.",
            "This agent has not reported yet: it will report via SubagentHandback.",
        ]
    ):
        sid_cl = f"sess-unproven-cl-wake-{idx}"
        hg.arm(
            sid_cl,
            f"report-9999000{idx}",
            armed_via="PostToolUse",
            judged_text="Claim I",
            source_agent_id="child-1",
        )
        hg.disarm(
            sid_cl,
            f"report-9999000{idx}",
            "PASS",
            "Checked Argdown, logic, consistency, and evidence.",
            verification_id=f"verdict-cccc444{idx}",
        )
        assert handlers.user_prompt_submit(_prompt_ctx(sid_cl, wake_text)) is None
        refused_cl = handlers.pre_tool(
            _agent_dispatch_ctx_for(
                sid_cl,
                tool="SendMessage",
                tool_input={"to": "parent", "message": "No verdict."},
            )
        )
        assert refused_cl is not None and refused_cl.kind == dispatch.Kind.REFUSE, (
            f"wake {idx} must not clear unproven_verdicts"
        )
        assert f"verdict-cccc444{idx}" in refused_cl.inject_text

    # 4. Automated authors, non-human <wake>, and empty <channel> wrappers preserve unproven_verdicts
    for idx, (wake_prompt, author) in enumerate(
        [
            ("Check status", "loop_wakeup"),
            ("Check status", "schedule_wakeup"),
            ("Check status", "poll_event"),
            (
                '<wake reason="thread-message"><thread ts="t1"><message trigger="true" from="system" trust="relay">System notice.</message></thread></wake>',
                "",
            ),
            ('<channel source="telegram">   </channel>', "system"),
        ]
    ):
        sid_auto = f"sess-unproven-auto-{idx}"
        hg.arm(
            sid_auto,
            f"report-aaaa000{idx}",
            armed_via="PostToolUse",
            judged_text="Claim J",
            source_agent_id="child-1",
        )
        hg.disarm(
            sid_auto,
            f"report-aaaa000{idx}",
            "PASS",
            "Checked Argdown, logic, consistency, and evidence.",
            verification_id=f"verdict-dddd555{idx}",
        )
        auto_ctx = dispatch.HookContext(
            client="claude",
            event="UserPromptSubmit",
            session_id=sid_auto,
            hooks_dir=_HOOKS_DIR,
            raw={"prompt": wake_prompt, **({"author": author} if author else {})},
        )
        assert handlers.user_prompt_submit(auto_ctx) is None
        refused_auto = handlers.pre_tool(
            _agent_dispatch_ctx_for(
                sid_auto,
                tool="SendMessage",
                tool_input={"to": "parent", "message": "No verdict."},
            )
        )
        assert refused_auto is not None and refused_auto.kind == dispatch.Kind.REFUSE, (
            f"automated/empty wake {idx} must not clear unproven_verdicts"
        )
        assert f"verdict-dddd555{idx}" in refused_auto.inject_text

    # 5. Genuine <channel> human message with author="system" clears stale unproven_verdicts
    sid_chan = "sess-unproven-channel-human"
    hg.arm(
        sid_chan,
        "report-bbbb1111",
        armed_via="PostToolUse",
        judged_text="Claim K",
        source_agent_id="child-1",
    )
    hg.disarm(
        sid_chan,
        "report-bbbb1111",
        "PASS",
        "Checked Argdown, logic, consistency, and evidence.",
        verification_id="verdict-eeee6666",
    )
    chan_ctx = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=sid_chan,
        hooks_dir=_HOOKS_DIR,
        raw={
            "prompt": '<channel source="plugin:ida-telegram:telegram" chat_id="1">check inbox</channel>',
            "author": "system",
        },
    )
    assert handlers.user_prompt_submit(chan_ctx) is None
    assert (
        handlers.pre_tool(
            _agent_dispatch_ctx_for(
                sid_chan,
                tool="Agent",
                tool_input={"subagent_type": "crew:james", "prompt": "Check inbox."},
            )
        )
        is None
    )


def _reply_gate_max_chars() -> int:
    import tomllib

    policy = tomllib.loads((Path(__file__).resolve().parent / "policy.toml").read_text())
    return int(policy["hearsay"]["confirmation_max_chars"])


def test_reply_gate_blocks_direct_user_replies_until_subida_verdict(monkeypatch):
    """Fresh human prompt blocks post_message, reply, Stop, AskUserQuestion, and drafts until sub-ida verdict."""
    for var in (
        "AOPS_TASK_ID",
        "POLECAT_TASK",
        "POLECAT_TARGET_TASK",
        "AOPS_POLECAT_CONTAINER",
        "NONINTERACTIVE",
        "CI",
        "CLAUDE_CODE_NON_INTERACTIVE",
    ):
        monkeypatch.delenv(var, raising=False)
    sid = "sess-reply-gate-basic"
    up_ctx = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=sid,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
        raw={"prompt": "What is the status of the PR?"},
    )
    assert handlers.user_prompt_submit(up_ctx) is None

    for tool, tinput in (
        ("mcp__duet__post_message", {"message": "Direct answer without sub-ida."}),
        ("mcp__duet__reply", {"text": "Short direct answer."}),
        ("AskUserQuestion", {"questions": [{"question": "Which option?"}]}),
        ("mcp__telegram__send_message_draft", {"markdown": "Drafting..."}),
        ("mcp__discord__send_message", {"content": "Direct discord reply."}),
    ):
        res = handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool=tool,
                tool_input=tinput,
                session_id=sid,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={"tool_name": tool, "tool_input": tinput},
            )
        )
        assert res is not None and res.kind == dispatch.Kind.REFUSE, f"expected {tool} refused"

    stop_res = handlers.stop(
        dispatch.HookContext(
            client="claude",
            event="Stop",
            session_id=sid,
            agent_type="crew:ida",
            hooks_dir=_HOOKS_DIR,
            raw={"last_assistant_message": "Direct answer on Stop."},
        )
    )
    assert stop_res is not None and stop_res.kind == dispatch.Kind.BLOCK

    # Dispatch sub-ida and record PASS verdict
    pre_agent = dispatch.HookContext(
        client="claude",
        event="PreToolUse",
        tool="Agent",
        tool_input={"subagent_type": "crew:ida", "prompt": "Check PR status."},
        tool_use_id="toolu_subida_1",
        session_id=sid,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
        raw={
            "tool_name": "Agent",
            "tool_input": {"subagent_type": "crew:ida", "prompt": "Check PR status."},
            "tool_use_id": "toolu_subida_1",
        },
    )
    assert handlers.pre_tool(pre_agent) is None
    post_agent = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        tool="Agent",
        tool_input={"subagent_type": "crew:ida", "prompt": "Check PR status."},
        tool_use_id="toolu_subida_1",
        session_id=sid,
        agent_type="crew:ida",
        hooks_dir=_HOOKS_DIR,
        raw={
            "tool_name": "Agent",
            "tool_input": {"subagent_type": "crew:ida", "prompt": "Check PR status."},
            "tool_use_id": "toolu_subida_1",
            "tool_response": {
                "agentId": "subida-1",
                "content": [{"type": "text", "text": "[PR checked]: Ready."}],
            },
        },
    )
    assert handlers.post_tool(post_agent) is not None
    state = hg.get_state(sid)
    cid = state["report_id"]
    hg.disarm(
        sid,
        cid,
        "PASS",
        "Argdown, logic, consistency, and evidence verified.",
        verification_id="verdict-11112222",
    )

    # Now long user reply and Stop are allowed
    ok_post = handlers.pre_tool(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__duet__post_message",
            tool_input={"message": "X" * (_reply_gate_max_chars() + 100)},
            session_id=sid,
            agent_type="crew:ida",
            hooks_dir=_HOOKS_DIR,
            raw={
                "tool_name": "mcp__duet__post_message",
                "tool_input": {"message": "X" * (_reply_gate_max_chars() + 100)},
            },
        )
    )
    assert ok_post is None
    assert (
        handlers.stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                session_id=sid,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={"last_assistant_message": "X" * (_reply_gate_max_chars() + 100)},
            )
        )
        is None
    )


def test_reply_gate_async_dispatch_allows_one_short_confirmation_only(monkeypatch):
    """Async polecat dispatch allows one <= max_chars confirmation + setup ops, refuses > max_chars or second reply."""
    for var in (
        "AOPS_TASK_ID",
        "POLECAT_TASK",
        "POLECAT_TARGET_TASK",
        "AOPS_POLECAT_CONTAINER",
        "NONINTERACTIVE",
        "CI",
        "CLAUDE_CODE_NON_INTERACTIVE",
    ):
        monkeypatch.delenv(var, raising=False)
    max_chars = _reply_gate_max_chars()
    sid = "sess-reply-gate-async"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={"prompt": "Dispatch a polecat to fix this."},
            )
        )
        is None
    )

    # Simulate portal_codemode_execute calling polecat_run_container(
    assert (
        handlers.post_tool(
            dispatch.HookContext(
                client="claude",
                event="PostToolUse",
                tool="mcp__services__portal_codemode_execute",
                tool_input={
                    "code": "async () => await codemode.polecat_run_container({ task_id: 't1' })"
                },
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_name": "mcp__services__portal_codemode_execute",
                    "tool_input": {
                        "code": "async () => await codemode.polecat_run_container({ task_id: 't1' })"
                    },
                    "tool_response": {"container": "pc-1"},
                },
            )
        )
        is None
    )

    # Topic setup (create_thread) does not consume confirmation credit
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="mcp__telegram__create_thread",
                tool_input={"name": "Fix task"},
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_name": "mcp__telegram__create_thread",
                    "tool_input": {"name": "Fix task"},
                },
            )
        )
        is None
    )

    # Too long confirmation is refused without consuming credit
    too_long = handlers.pre_tool(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__duet__post_message",
            tool_input={"message": "A" * (max_chars + 1)},
            session_id=sid,
            hooks_dir=_HOOKS_DIR,
            raw={
                "tool_name": "mcp__duet__post_message",
                "tool_input": {"message": "A" * (max_chars + 1)},
            },
        )
    )
    assert too_long is not None and too_long.kind == dispatch.Kind.REFUSE

    # One short confirmation succeeds
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="mcp__duet__post_message",
                tool_input={"message": "Dispatched in polecat running gemini-2.5-pro, task t1."},
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_name": "mcp__duet__post_message",
                    "tool_input": {
                        "message": "Dispatched in polecat running gemini-2.5-pro, task t1."
                    },
                },
            )
        )
        is None
    )

    # Trailing close_thread and react succeed after channel_replied_in_turn
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="mcp__duet__close_thread",
                tool_input={"thread_id": "t1"},
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={"tool_name": "mcp__duet__close_thread", "tool_input": {"thread_id": "t1"}},
            )
        )
        is None
    )

    # Second prose confirmation without another dispatch is refused
    second = handlers.pre_tool(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__duet__post_message",
            tool_input={"message": "Also FYI."},
            session_id=sid,
            hooks_dir=_HOOKS_DIR,
            raw={"tool_name": "mcp__duet__post_message", "tool_input": {"message": "Also FYI."}},
        )
    )
    assert second is not None and second.kind == dispatch.Kind.REFUSE

    # Empty Duet Stop after channel_replied_in_turn is allowed
    assert (
        handlers.stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                session_id=sid,
                hooks_dir=_HOOKS_DIR,
                raw={"last_assistant_message": ""},
            )
        )
        is None
    )


def test_reply_gate_telegram_ida_bypass_closed_and_handback_does_not_clear(monkeypatch):
    """telegram-ida subagent cannot send Turn-1 rich messages or clear root awaiting_subida_verdict."""
    for var in (
        "AOPS_TASK_ID",
        "POLECAT_TASK",
        "POLECAT_TARGET_TASK",
        "AOPS_POLECAT_CONTAINER",
        "NONINTERACTIVE",
        "CI",
        "CLAUDE_CODE_NON_INTERACTIVE",
    ):
        monkeypatch.delenv(var, raising=False)
    sid = "sess-reply-gate-tg"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={
                    "prompt": '<channel source="plugin:ida-telegram:telegram" chat_id="1">explain hooks</channel>',
                    "author": "system",
                },
            )
        )
        is None
    )

    # Root spawns telegram-ida directly (Turn-1 bypass attempt)
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                tool="Agent",
                tool_input={"subagent_type": "ida-telegram:telegram-ida", "prompt": "Send reply"},
                tool_use_id="toolu_tg_1",
                session_id=sid,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_name": "Agent",
                    "tool_input": {
                        "subagent_type": "ida-telegram:telegram-ida",
                        "prompt": "Send reply",
                    },
                    "tool_use_id": "toolu_tg_1",
                },
            )
        )
        is None
    )

    # telegram-ida tries send_rich_message -> REFUSED because root slot is awaiting_subida_verdict
    tg_refuse = handlers.pre_tool(
        dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__plugin_ida-telegram_telegram__send_rich_message",
            tool_input={"chat_id": "1", "markdown": "Unverified answer."},
            session_id=sid,
            agent_id="tg-agent-1",
            agent_type="ida-telegram:telegram-ida",
            hooks_dir=_HOOKS_DIR,
            raw={
                "tool_name": "mcp__plugin_ida-telegram_telegram__send_rich_message",
                "tool_input": {"chat_id": "1", "markdown": "Unverified answer."},
                "agent_id": "tg-agent-1",
            },
        )
    )
    assert tg_refuse is not None and tg_refuse.kind == dispatch.Kind.REFUSE

    # telegram-ida returns handback and root disarms it -> root awaiting_subida_verdict MUST remain True
    assert (
        handlers.post_tool(
            dispatch.HookContext(
                client="claude",
                event="PostToolUse",
                tool="Agent",
                tool_input={"subagent_type": "ida-telegram:telegram-ida", "prompt": "Send reply"},
                tool_use_id="toolu_tg_1",
                session_id=sid,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={
                    "tool_name": "Agent",
                    "tool_input": {
                        "subagent_type": "ida-telegram:telegram-ida",
                        "prompt": "Send reply",
                    },
                    "tool_use_id": "toolu_tg_1",
                    "tool_response": {
                        "agentId": "tg-agent-1",
                        "content": [{"type": "text", "text": "[Failed]: Blocked."}],
                    },
                },
            )
        )
        is not None
    )
    tg_cid = hg.get_state(sid)["report_id"]
    hg.disarm(
        sid,
        tg_cid,
        "FAIL",
        "Argdown, logic, consistency, and evidence checked.",
        verification_id="verdict-22223333",
    )
    assert hg.get_state(sid).get("awaiting_subida_verdict") is True


def test_reply_gate_agy_call_mcp_tool_and_send_chat_action(monkeypatch):
    """agy call_mcp_tool unwrapping gates post_message and excludes send_chat_action."""
    for var in (
        "AOPS_TASK_ID",
        "POLECAT_TASK",
        "POLECAT_TARGET_TASK",
        "AOPS_POLECAT_CONTAINER",
        "NONINTERACTIVE",
        "CI",
        "CLAUDE_CODE_NON_INTERACTIVE",
    ):
        monkeypatch.delenv(var, raising=False)
    sid = "sess-reply-gate-agy"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="agy",
                event="UserPromptSubmit",
                session_id=sid,
                agent_type="ida",
                hooks_dir=_HOOKS_DIR,
                raw={"prompt": "Answer me", "invocationNum": 0},
            )
        )
        is None
    )
    # Force awaiting_subida_verdict via root state check (since agy _agy_turn_start needs transcript unless mocked; test PreToolUse directly after arming)
    with hg._session_file_lock(sid):
        st = hg._load_state(sid)
        st["awaiting_subida_verdict"] = True
        hg._save_state(sid, st)

    # send_chat_action via call_mcp_tool is allowed (not a reply tool)
    assert (
        handlers.pre_tool(
            dispatch.HookContext(
                client="agy",
                event="PreToolUse",
                tool="call_mcp_tool",
                tool_input={
                    "ServerName": "telegram",
                    "ToolName": "send_chat_action",
                    "Arguments": {"action": "typing"},
                },
                session_id=sid,
                agent_type="ida",
                hooks_dir=_HOOKS_DIR,
                raw={
                    "toolCall": {
                        "name": "call_mcp_tool",
                        "args": {
                            "ServerName": "telegram",
                            "ToolName": "send_chat_action",
                            "Arguments": {"action": "typing"},
                        },
                    }
                },
            )
        )
        is None
    )

    # post_message via call_mcp_tool is refused
    refused = handlers.pre_tool(
        dispatch.HookContext(
            client="agy",
            event="PreToolUse",
            tool="call_mcp_tool",
            tool_input={
                "ServerName": "duet",
                "ToolName": "post_message",
                "Arguments": '{"message": "Unverified"}',
            },
            session_id=sid,
            agent_type="ida",
            hooks_dir=_HOOKS_DIR,
            raw={
                "toolCall": {
                    "name": "call_mcp_tool",
                    "args": {
                        "ServerName": "duet",
                        "ToolName": "post_message",
                        "Arguments": '{"message": "Unverified"}',
                    },
                }
            },
        )
    )
    assert refused is not None and refused.kind == dispatch.Kind.REFUSE


def test_reply_gate_exclusions_headless_non_ida_and_pull_dump(monkeypatch):
    """Headless envs, named non-ida agents, and /crew:pull or /dump do not arm awaiting_subida_verdict."""
    for var in (
        "AOPS_TASK_ID",
        "POLECAT_TASK",
        "POLECAT_TARGET_TASK",
        "AOPS_POLECAT_CONTAINER",
        "NONINTERACTIVE",
        "CI",
        "CLAUDE_CODE_NON_INTERACTIVE",
    ):
        monkeypatch.delenv(var, raising=False)

    # 1. Named non-ida agent
    sid_non = "sess-reply-gate-nonida"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid_non,
                agent_type="james",
                hooks_dir=_HOOKS_DIR,
                raw={"prompt": "Review this."},
            )
        )
        is None
    )
    assert not hg.get_state(sid_non).get("awaiting_subida_verdict")

    # 2. Explicit /crew:pull wrapped in <command-name> clears prior awaiting_subida_verdict
    sid_pull = "sess-reply-gate-pull"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid_pull,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={"prompt": "Initial question"},
            )
        )
        is None
    )
    assert hg.get_state(sid_pull).get("awaiting_subida_verdict") is True
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid_pull,
                agent_type="crew:ida",
                hooks_dir=_HOOKS_DIR,
                raw={
                    "prompt": "<command-message>crew:pull</command-message>\n<command-name>/crew:pull</command-name>\n<command-args>aops_12345678</command-args>"
                },
            )
        )
        is None
    )
    assert hg.get_state(sid_pull).get("awaiting_subida_verdict") is False

    # 3. Headless env
    monkeypatch.setenv("AOPS_POLECAT_CONTAINER", "1")
    sid_pc = "sess-reply-gate-polecat"
    assert (
        handlers.user_prompt_submit(
            dispatch.HookContext(
                client="claude",
                event="UserPromptSubmit",
                session_id=sid_pc,
                hooks_dir=_HOOKS_DIR,
                raw={"prompt": "Run task."},
            )
        )
        is None
    )
    assert not hg.get_state(sid_pc).get("awaiting_subida_verdict")
