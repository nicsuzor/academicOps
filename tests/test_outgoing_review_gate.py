"""Both halves of the premise-check gate for thread-to-coordinator traffic.

(A) Incoming relays from a thread or the coordinator arm the gate like any peer report.
(B) A hearthbot send carrying a claim is refused until a review is recorded for that exact text.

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
VERDICT = REPO_ROOT / "plugins" / "ida" / "skills" / "premise-check" / "scripts" / "verdict.py"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import hearsay_gate as hg  # type: ignore[import-not-found]
import hearsay_verdict as hv  # type: ignore[import-not-found]

SESSION = "sess-outgoing-1"
CLAIM = "**Done.** The workflow rule now lives in the executor-facing template, as asked."


@pytest.fixture
def staged(tmp_path: Path) -> Path:
    hooks = tmp_path / "hooks"
    shutil.copytree(IDA_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks


@pytest.fixture
def env(tmp_path: Path, monkeypatch) -> dict[str, str]:
    gate = tmp_path / "gate"
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(gate))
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


def _denied(proc) -> bool:
    return proc.returncode != 0 or "permissionDecision" in proc.stdout and '"deny"' in proc.stdout


# ---- (A) incoming relays arm the gate -------------------------------------------------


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


# ---- (B) outgoing sends need a recorded review ----------------------------------------


@pytest.mark.integration
@pytest.mark.parametrize(
    "tool",
    [
        "mcp__hearthbot__post_message",
        "mcp__hearthbot__message_coordinator",
        "mcp__hearthbot__message_thread",
        "mcp__hearthbot__edit_message",
        "mcp__hearthbot__update_progress_checklist",
    ],
)
def test_unreviewed_claim_send_is_blocked(staged, env, tool):
    proc = _send(staged, env, tool, CLAIM)
    out = proc.stdout + proc.stderr
    assert "no passing review is recorded for this exact text" in out, out


@pytest.mark.integration
def test_no_claim_acknowledgement_passes(staged, env):
    proc = _send(staged, env, "mcp__hearthbot__message_coordinator", "[no claim]")
    assert "no passing review" not in proc.stdout + proc.stderr


@pytest.mark.integration
def test_reviewed_exact_text_passes_and_edited_text_is_blocked(staged, env, tmp_path):
    judged = tmp_path / "draft.txt"
    judged.write_text(CLAIM, encoding="utf-8")
    reason = tmp_path / "reason.txt"
    reason.write_text("Claim matches the ask and its purpose; premises sourced.", encoding="utf-8")
    rec = subprocess.run(
        [
            sys.executable,
            str(VERDICT),
            "--session",
            SESSION,
            "--report",
            "outgoing-0001",
            "--verdict",
            "PASS",
            "--reason-file",
            str(reason),
            "--judged-file",
            str(judged),
        ],
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert rec.returncode == 0, rec.stderr
    assert json.loads(rec.stdout)["untraced"] is True  # no tracing in this env; still recorded

    ok = _send(staged, env, "mcp__hearthbot__message_coordinator", CLAIM)
    assert "no passing review" not in ok.stdout + ok.stderr

    edited = _send(staged, env, "mcp__hearthbot__message_coordinator", CLAIM + " Also, extra.")
    assert "no passing review is recorded" in edited.stdout + edited.stderr


def test_revise_verdict_does_not_unlock_send(tmp_path, monkeypatch):
    for k in (
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    ):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path))
    draft = tmp_path / "d.txt"
    draft.write_text("a claim", encoding="utf-8")
    hv.record_verdict(
        session_id=SESSION,
        report_id="outgoing-0002",
        verdict="REVISE",
        reason="Does not serve the ask.",
        judged_file=draft,
    )
    assert (
        hg._load_outgoing_reviews(SESSION)[hg._normalized_body_hash("a claim")]["verdict"]
        == "REVISE"
    )


@pytest.mark.integration
@pytest.mark.parametrize(
    "tool,tool_input",
    [
        (
            "mcp__hearthbot__request_decision",
            {"question": "Merge it?", "options": [{"label": "Yes", "consequence": "Merges now."}]},
        ),
        (
            "mcp__hearthbot__post_widget",
            {"widget": "x", "spec": {"title": "Pick one", "body": "A claim."}},
        ),
        ("mcp__hearthbot__update_progress_checklist", {"text": CLAIM}),
        ("mcp__hearthbot__edit_message", {"message_id": "cmsg_1", "text": CLAIM}),
    ],
)
def test_question_widget_and_checklist_sends_are_gated(staged, env, tool, tool_input):
    proc = _run(
        staged,
        env,
        "PreToolUse",
        {"tool_name": tool, "tool_input": tool_input, "tool_use_id": "tu_3"},
    )
    assert "no passing review is recorded for this exact text" in proc.stdout + proc.stderr


@pytest.mark.integration
def test_reviewed_request_decision_passes(staged, env, tmp_path):
    ti = {"question": "Merge it?", "options": [{"label": "Yes", "consequence": "Merges now."}]}
    flat = hg._flatten_strings(ti)
    judged = tmp_path / "q.txt"
    judged.write_text("\n".join(flat), encoding="utf-8")
    reason = tmp_path / "r.txt"
    reason.write_text("Question serves the ask.", encoding="utf-8")
    rec = subprocess.run(
        [
            sys.executable,
            str(VERDICT),
            "--session",
            SESSION,
            "--report",
            "outgoing-0003",
            "--verdict",
            "PASS",
            "--reason-file",
            str(reason),
            "--judged-file",
            str(judged),
        ],
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert rec.returncode == 0, rec.stderr
    ok = _run(
        staged,
        env,
        "PreToolUse",
        {"tool_name": "mcp__hearthbot__request_decision", "tool_input": ti, "tool_use_id": "tu_4"},
    )
    assert "no passing review" not in ok.stdout + ok.stderr


@pytest.mark.integration
def test_block_issues_report_id_and_runnable_command(staged, env, tmp_path):
    """The refusal mints the report id and saves the draft, so the checker never invents an id."""
    proc = _send(staged, env, "mcp__hearthbot__post_message", CLAIM)
    out = proc.stdout + proc.stderr
    expected_id = f"outgoing-{hg._normalized_body_hash(CLAIM)[:12]}"
    assert expected_id in out, out
    assert "outgoing-<id>" not in out
    draft = Path(env["AOPS_HEARSAY_DIR"]) / f"{expected_id}.txt"
    assert draft.read_text(encoding="utf-8") == CLAIM
    assert "--judged-file" in out and str(draft) in out

    reason = tmp_path / "reason.txt"
    reason.write_text("Claim matches the ask; premises sourced.", encoding="utf-8")
    rec = subprocess.run(
        [
            sys.executable,
            str(VERDICT),
            "--session",
            SESSION,
            "--report",
            expected_id,
            "--verdict",
            "PASS",
            "--reason-file",
            str(reason),
            "--judged-file",
            str(draft),
        ],
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert rec.returncode == 0, rec.stderr
    ok = _send(staged, env, "mcp__hearthbot__post_message", CLAIM)
    assert "no passing review" not in ok.stdout + ok.stderr
