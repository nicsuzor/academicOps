"""Tests for the ida plugin's hearsay hook (plugins/ida/hooks/ida.py).

The hook posts to the checker's neutral `POST /adjudicate` and builds Claude
Code's reply itself. A local HTTP server stands in for the checker.
"""

from __future__ import annotations

import importlib.util
import json
import os
import socket
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "plugins" / "ida" / "hooks" / "ida.py"

_spec = importlib.util.spec_from_file_location("ida_plugin_hook", SCRIPT)
assert _spec is not None and _spec.loader is not None
ida = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ida)

FINDINGS = [
    "[Tests pass] unsupported: says the tests pass without saying how. Cure: name the command run.",
    "[Done] unaddressed: the second part of the ask is not answered. Cure: answer it or say why not.",
]
ARGDOWN = "[Tests pass]: The tests pass.\n  - <No run shown>: No command or output is given."
PASS = {
    "verdict": "PASS",
    "reason": "Holds together.",
    "findings": [],
    "argdown": "",
    "text": "PASS: Holds together.",
}
FAIL = {
    "verdict": "FAIL",
    "reason": "Two steps need support.",
    "findings": FINDINGS,
    "argdown": ARGDOWN,
    "text": "FAIL: Two steps need support.\n\n" + ARGDOWN,
}
UNAVAILABLE = {"verdict": "UNAVAILABLE", "reason": "The judge did not answer within 40 s."}


class Checker:
    """A stand-in for the hearsay service: records each request, answers as told."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, dict]] = []
        self.status = 200
        self.reply: object = PASS
        checker = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", 0))
                checker.requests.append((self.path, json.loads(self.rfile.read(length))))
                raw = (
                    checker.reply
                    if isinstance(checker.reply, bytes)
                    else json.dumps(checker.reply).encode()
                )
                self.send_response(checker.status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *args: object) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def checker(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    server = Checker()
    monkeypatch.setenv("HEARSAY_URL", server.url + "/")
    monkeypatch.setattr(ida, "STATE", tmp_path / "state")
    yield server
    server.close()


def _stop(
    message: str = "All done. The tests pass.", revised: bool = False, **extra: object
) -> dict:
    return {"last_assistant_message": message, "stop_hook_active": revised, **extra}


# ---------------------------------------------------------------------------
# Transport: neutral request, no harness fields


def test_pass_posts_claims_to_adjudicate_and_says_nothing(checker: Checker) -> None:
    assert ida.handle("Stop", _stop(session_id="s1")) == {}
    assert checker.requests == [("/adjudicate", {"claims": "All done. The tests pass."})]


def test_first_fail_blocks_with_findings_and_argdown(checker: Checker) -> None:
    checker.reply = FAIL
    out = ida.handle("Stop", _stop())
    assert set(out) == {"decision", "reason"}
    assert out["decision"] == "block"
    reason = out["reason"]
    assert reason.startswith(
        "Hearsay sent your reply back before it reached its reader. Two steps need support."
    )
    for finding in FINDINGS:
        assert f"- {finding}" in reason
    assert ARGDOWN in reason
    assert reason.endswith(
        "Revise the reply to fix this, or say plainly what you cannot support, then finish again."
    )
    assert "stop_hook_active" not in checker.requests[0][1]


def test_second_fail_goes_through_with_one_line(checker: Checker) -> None:
    checker.reply = FAIL
    out = ida.handle("Stop", _stop(revised=True))
    assert out == {
        "systemMessage": "Hearsay: this reply still fails its check after one revision. Two steps need support."
    }


def test_503_is_unavailable_with_one_line_and_no_block(checker: Checker) -> None:
    checker.status, checker.reply = 503, UNAVAILABLE
    out = ida.handle("Stop", _stop())
    assert out == {
        "systemMessage": "Hearsay check unavailable (The judge did not answer within 40 s). This reply was not checked."
    }


def test_error_status_without_a_reason_names_the_code(checker: Checker) -> None:
    checker.status, checker.reply = 500, b"oops"
    out = ida.handle("Stop", _stop())
    assert out == {
        "systemMessage": "Hearsay check unavailable (server error 500). This reply was not checked."
    }


def test_connection_refused_is_unavailable(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    monkeypatch.setenv("HEARSAY_URL", f"http://127.0.0.1:{port}")
    monkeypatch.setattr(ida, "STATE", tmp_path / "state")
    out = ida.handle("Stop", _stop())
    assert out == {
        "systemMessage": "Hearsay check unavailable (server not reachable). This reply was not checked."
    }


@pytest.mark.parametrize(
    "reply", [b"not json", b"[]", json.dumps({"verdict": "MAYBE"}).encode(), b"{}"]
)
def test_malformed_reply_is_unavailable(checker: Checker, reply: bytes) -> None:
    checker.reply = reply
    out = ida.handle("Stop", _stop())
    assert out == {
        "systemMessage": "Hearsay check unavailable (unexpected reply from the server). This reply was not checked."
    }


def test_unset_url_is_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HEARSAY_URL", raising=False)
    out = ida.handle("Stop", _stop())
    assert out == {
        "systemMessage": "Hearsay check unavailable (HEARSAY_URL is not set). This reply was not checked."
    }


@pytest.mark.parametrize("event", ["Stop", "SubagentStop"])
def test_empty_message_is_skipped(checker: Checker, event: str) -> None:
    assert ida.handle(event, _stop(message="  \n ")) == {}
    assert ida.handle(event, {"stop_hook_active": False}) == {}
    assert checker.requests == []


def test_empty_handback_is_skipped(checker: Checker) -> None:
    payload = {"tool_name": "SubagentHandback", "tool_input": {"message": " "}}
    assert ida.handle("PreToolUse", payload) == {}
    assert checker.requests == []


# ---------------------------------------------------------------------------
# The ask: sent only on an exact prompt_id match with a prompt the user wrote


def test_ask_included_only_on_exact_prompt_match(checker: Checker) -> None:
    ida.handle("UserPromptSubmit", {"prompt_id": "p1", "prompt": "Did the tests pass?"})
    ida.handle("Stop", _stop(prompt_id="p1"))
    ida.handle("Stop", _stop(prompt_id="p2"))
    ida.handle("Stop", _stop())
    bodies = [body for _, body in checker.requests]
    assert bodies[0] == {"claims": "All done. The tests pass.", "ask": "Did the tests pass?"}
    assert "ask" not in bodies[1]
    assert "ask" not in bodies[2]


def test_agent_written_prompt_is_never_an_ask(checker: Checker) -> None:
    ida.handle(
        "UserPromptSubmit",
        {"prompt_id": "p1", "prompt": "<agent-message from='x'>hi</agent-message>"},
    )
    ida.handle("Stop", _stop(prompt_id="p1"))
    assert "ask" not in checker.requests[0][1]


# ---------------------------------------------------------------------------
# Sub-agent reports


def test_subagent_stop_checked_outside_auto_mode_without_ask(checker: Checker) -> None:
    ida.handle("UserPromptSubmit", {"prompt_id": "p1", "prompt": "Did the tests pass?"})
    checker.reply = FAIL
    out = ida.handle("SubagentStop", _stop(prompt_id="p1", permission_mode="default"))
    assert out["decision"] == "block" and ARGDOWN in out["reason"]
    assert checker.requests[0][1] == {"claims": "All done. The tests pass."}


def test_subagent_stop_skipped_in_auto_mode(checker: Checker) -> None:
    assert ida.handle("SubagentStop", _stop(permission_mode="auto")) == {}
    assert checker.requests == []


def test_handback_denied_once_then_goes_through_with_one_line(checker: Checker) -> None:
    checker.reply = FAIL
    payload = {
        "tool_name": "SubagentHandback",
        "tool_input": {"message": "Report: the tests pass."},
        "session_id": "s1",
        "agent_id": "a1",
    }
    first = ida.handle("PreToolUse", payload)
    assert "decision" not in first and "reason" not in first
    deny = first["hookSpecificOutput"]
    assert deny["hookEventName"] == "PreToolUse"
    assert deny["permissionDecision"] == "deny"
    assert FINDINGS[0] in deny["permissionDecisionReason"]
    assert ARGDOWN in deny["permissionDecisionReason"]

    second = ida.handle("PreToolUse", payload)
    assert second == {
        "systemMessage": "Hearsay: this reply still fails its check after one revision. Two steps need support."
    }
    assert checker.requests[0][1] == {"claims": "Report: the tests pass."}

    # The marker is cleared, so a later handback from the same agent gets its own first check.
    assert ida.handle("PreToolUse", payload)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_handback_pass_says_nothing(checker: Checker) -> None:
    payload = {
        "tool_name": "SubagentHandback",
        "tool_input": {"message": "Report."},
        "agent_id": "a1",
    }
    assert ida.handle("PreToolUse", payload) == {}


def test_other_tools_are_not_checked(checker: Checker) -> None:
    assert ida.handle("PreToolUse", {"tool_name": "Bash", "tool_input": {"message": "x"}}) == {}
    assert checker.requests == []


# ---------------------------------------------------------------------------
# Accommodations and the script entry point


def test_accommodations_on_session_start_and_for_sub_ida_only() -> None:
    out = ida.handle("SessionStart", {})
    assert out["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert out["hookSpecificOutput"]["additionalContext"]
    assert ida.handle("SubagentStart", {"agent_type": "ida:ida"})["hookSpecificOutput"][
        "additionalContext"
    ]
    assert ida.handle("SubagentStart", {"agent_type": "crew:james"}) == {}


def test_script_prints_the_block_as_json(checker: Checker, tmp_path: Path) -> None:
    checker.reply = FAIL
    env = {**os.environ, "HEARSAY_URL": checker.url, "TMPDIR": str(tmp_path)}
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "Stop"],
        input=json.dumps(_stop()),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
        check=True,
    )
    out = json.loads(run.stdout)
    assert out["decision"] == "block" and ARGDOWN in out["reason"]


def test_script_prints_nothing_on_pass(checker: Checker, tmp_path: Path) -> None:
    env = {**os.environ, "HEARSAY_URL": checker.url, "TMPDIR": str(tmp_path)}
    run = subprocess.run(
        [sys.executable, str(SCRIPT), "Stop"],
        input=json.dumps(_stop()),
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
        check=True,
    )
    assert run.stdout == ""
