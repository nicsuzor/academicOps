"""The hearsay gate for thread-to-coordinator traffic.

Incoming relays from a thread or the coordinator arm the gate like any peer report.
Sending is not gated: a send with nothing pending goes through.

The hook is run as the harness runs it: ``dispatch.py claude <Event>`` with a JSON payload on stdin.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"

SESSION = "sess-relay-1"
CLAIM = "**Done.** The workflow rule now lives in the executor-facing template, as asked."


@pytest.fixture
def staged(tmp_path: Path) -> Path:
    hooks = tmp_path / "hooks"
    shutil.copytree(IDA_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks


@pytest.fixture
def env(tmp_path: Path) -> dict[str, str]:
    gate = tmp_path / "gate"
    e = dict(os.environ)
    e["AOPS_HEARSAY_DIR"] = str(gate)
    e["AOPS_SESSION_POINTER_DIR"] = str(tmp_path / "ptr")
    for k in ("HEARSAY_MODE", "OTEL_EXPORTER_OTLP_ENDPOINT", "GENAI_ENGINE_TRACE_ENDPOINT"):
        e.pop(k, None)
    return e


def _run(staged: Path, env: dict[str, str], event: str, payload: dict):
    payload = {"hook_event_name": event, "session_id": SESSION, "agent_type": "ida:ida", **payload}
    return subprocess.run(
        [sys.executable, str(staged / "dispatch.py"), "claude", event],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        timeout=30,
        cwd=str(staged),
        env=env,
    )


def _send(staged, env, tool, text):
    return _run(
        staged,
        env,
        "PreToolUse",
        {"tool_name": tool, "tool_input": {"text": text}, "tool_use_id": "tu_1"},
    )


# ---- incoming relays arm the gate ---- -------------------------------------------------


@pytest.mark.integration
@pytest.mark.parametrize(
    "prompt",
    [
        '<coordinator-relay from="thread">Thread says the change matches your ask.</coordinator-relay>',
        '<relay from="coordinator">Coordinator says the fix is in.</relay>',
        '<wake reason="thread-message"><message from="thread" id="m1">Thread result: all done.</message></wake>',
        '<wake reason="mention"><message id="m2" trust="relay">Thread result: all done, checked.</message></wake>',
        '<wake reason="mention"><message id="m3" trust="peer">Sibling says the fix is in.</message></wake>',
        '<coordinator-relay><relay from="coordinator" session="s1"><cited author="user">Is it done?</cited><note>Yes, it is done and merged.</note></relay></coordinator-relay>',
    ],
)
def test_incoming_relay_arms_gate(staged, env, prompt):
    proc = _run(staged, env, "UserPromptSubmit", {"prompt": prompt})
    assert proc.returncode == 0, proc.stderr
    gate_files = list(Path(env["AOPS_HEARSAY_DIR"]).glob("*.json"))
    assert gate_files, proc.stdout
    state = json.loads(gate_files[0].read_text())
    assert state.get("armed") is True


@pytest.mark.integration
def test_principal_mention_wake_does_not_arm(staged, env):
    prompt = (
        '<wake reason="mention"><message id="m4" trust="principal">Is the fix in?</message></wake>'
    )
    proc = _run(staged, env, "UserPromptSubmit", {"prompt": prompt})
    assert proc.returncode == 0, proc.stderr
    for f in Path(env["AOPS_HEARSAY_DIR"]).glob("*.json"):
        assert json.loads(f.read_text()).get("armed") is not True


@pytest.mark.integration
def test_armed_gate_blocks_progress_checklist(staged, env):
    _run(
        staged,
        env,
        "UserPromptSubmit",
        {"prompt": '<relay from="thread">Thread result: done.</relay>'},
    )
    proc = _run(
        staged,
        env,
        "PreToolUse",
        {
            "tool_name": "mcp__hearthbot__update_progress_checklist",
            "tool_input": {"text": "[no claim]"},
            "tool_use_id": "tu_2",
        },
    )
    assert "Hearsay gate armed" in proc.stdout + proc.stderr


@pytest.mark.integration
def test_armed_gate_blocks_message_coordinator(staged, env):
    _run(
        staged,
        env,
        "UserPromptSubmit",
        {"prompt": '<relay from="thread">Thread result: done.</relay>'},
    )
    proc = _send(staged, env, "mcp__hearthbot__message_coordinator", "[no claim]")
    assert "Hearsay gate armed" in proc.stdout + proc.stderr


# ---- sending is not gated -------------------------------------------------------------


@pytest.mark.integration
@pytest.mark.parametrize(
    "tool",
    [
        "mcp__hearthbot__post_message",
        "mcp__hearthbot__message_coordinator",
        "mcp__hearthbot__message_thread",
        "mcp__hearthbot__edit_message",
        "mcp__hearthbot__update_progress_checklist",
        "mcp__hearthbot__request_decision",
        "mcp__hearthbot__post_widget",
    ],
)
def test_send_with_nothing_pending_is_not_refused(staged, env, tool):
    proc = _send(staged, env, tool, CLAIM)
    assert proc.returncode == 0, proc.stderr
    assert '"deny"' not in proc.stdout, proc.stdout
