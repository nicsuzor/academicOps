"""The ida plugin hook sends every failing message back, a revised one included."""

import importlib.util
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / "plugins" / "ida" / "hooks" / "ida.py"


def _load():
    spec = importlib.util.spec_from_file_location("ida_plugin_hook", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def checker(monkeypatch, tmp_path):
    """A stub /hooks/claude-stop that blocks unless the message admits it can't."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            if "couldn't" in body["last_assistant_message"]:
                reply = {"verdict": "PASS"}
            else:
                reply = {
                    "decision": "block",
                    "reason": "Unsupported. If you cannot satisfy this check, just say so plainly.",
                }
            data = json.dumps(reply).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("HEARSAY_URL", f"http://127.0.0.1:{server.server_port}")
    mod = _load()
    monkeypatch.setattr(mod, "STATE", tmp_path / "state")
    yield mod, seen
    server.shutdown()


def test_revised_stop_reply_that_still_fails_is_sent_back_again(checker):
    mod, seen = checker
    first = mod.handle("Stop", {"last_assistant_message": "All fine.", "stop_hook_active": False})
    second = mod.handle("Stop", {"last_assistant_message": "All fine.", "stop_hook_active": True})
    assert first["decision"] == "block"
    assert second["decision"] == "block"
    assert "say so plainly" in second["reason"]
    assert [b["stop_hook_active"] for b in seen] == [False, True]
    admitted = mod.handle(
        "Stop", {"last_assistant_message": "I couldn't check it.", "stop_hook_active": True}
    )
    assert admitted == {}


def test_subagent_stop_revised_failure_is_sent_back_again(checker):
    mod, _ = checker
    out = mod.handle("SubagentStop", {"last_assistant_message": "Done.", "stop_hook_active": True})
    assert out["decision"] == "block"


def test_handback_that_fails_twice_is_denied_twice(checker):
    mod, seen = checker
    payload = {
        "tool_name": "SubagentHandback",
        "tool_input": {"message": "Done."},
        "session_id": "s1",
        "agent_id": "a1",
    }
    for _ in range(2):
        out = mod.handle("PreToolUse", payload)
        assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert [b["stop_hook_active"] for b in seen] == [False, True]
    ok = mod.handle("PreToolUse", {**payload, "tool_input": {"message": "I couldn't do it."}})
    assert "hookSpecificOutput" not in ok


def test_unreachable_checker_is_one_visible_line_never_a_block(monkeypatch, tmp_path):
    monkeypatch.setenv("HEARSAY_URL", "http://127.0.0.1:9")
    mod = _load()
    monkeypatch.setattr(mod, "STATE", tmp_path / "state")
    out = mod.handle("Stop", {"last_assistant_message": "x", "stop_hook_active": True})
    assert "decision" not in out
    assert "unavailable" in out["systemMessage"]
