"""Stateless MCP prompt hydration request shape, native output, and peer/subagent skipping."""

from __future__ import annotations

import http.server
import importlib.util
import json
import sys
import threading
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

spec = importlib.util.spec_from_file_location("ida_hydrate", IDA_HOOKS / "hydrate.py")
assert spec is not None and spec.loader is not None
hydrate_mod = importlib.util.module_from_spec(spec)
sys.modules["ida_hydrate"] = hydrate_mod
spec.loader.exec_module(hydrate_mod)


@pytest.fixture(autouse=True)
def no_ambient_pkb_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "PKB_MCP_URL",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def http_mcp_server():
    requests_received = []
    response_body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"content": [{"type": "text", "text": "1. Match in PKB"}]},
        }
    ).encode("utf-8")

    class MockHandler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length) if content_length > 0 else b""
            requests_received.append(
                {
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": body,
                    "json": json.loads(body.decode("utf-8")) if body else None,
                }
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(response_body)

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    class Controller:
        url = f"http://127.0.0.1:{port}"
        requests = requests_received

    try:
        yield Controller()
    finally:
        server.shutdown()
        server.server_close()


def test_hydrate_sends_one_post_with_headers_and_no_tracer_coupling(
    http_mcp_server, monkeypatch, tmp_path: Path
) -> None:
    """Default tool name is 'pkb_search'; one stateless POST carries CF auth and zero tracer state."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "wid")
    monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "wsec")
    monkeypatch.delenv("PKB_MCP_TOOL_PREFIX", raising=False)

    msg = hydrate_mod.hydrate(
        {"session_id": "s123", "prompt": "what are the axioms?", "agent_type": "ida:ida"},
        "claude",
    )
    assert msg is not None
    assert "<academicOps PKB search results>" in msg
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    assert "x-session-id" not in req["headers"]
    assert "traceparent" not in req["headers"]
    assert "baggage" not in req["headers"]
    assert req["headers"]["cf-access-client-id"] == "wid"
    assert req["headers"]["cf-access-client-secret"] == "wsec"
    assert not req["headers"]["user-agent"].startswith("Python-urllib")
    assert "academicOps" in req["headers"]["user-agent"]
    assert req["headers"]["content-type"] == "application/json"
    assert "text/event-stream" in req["headers"]["accept"]
    assert req["headers"]["mcp-protocol-version"] == "2026-07-28"
    assert req["headers"]["mcp-method"] == "tools/call"
    assert req["headers"]["mcp-name"] == "pkb_search"
    assert req["json"]["params"]["name"] == "pkb_search"
    meta = req["json"]["params"]["_meta"]
    assert meta["io.modelcontextprotocol/protocolVersion"] == "2026-07-28"
    assert meta["io.modelcontextprotocol/clientCapabilities"] == {}
    assert meta["io.modelcontextprotocol/clientInfo"]["name"] == "academicOps"
    args = req["json"]["params"]["arguments"]
    assert args["query"] == "what are the axioms?"
    assert args["limit"] == 5
    assert args["detail"] == "snippet"
    assert "session_id" not in args
    assert "_session" not in args

    assert hydrate_mod.render_hydrate(msg, "claude") == {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": msg,
        }
    }
    assert hydrate_mod.render_hydrate(msg, "agy") == {"injectSteps": [{"ephemeralMessage": msg}]}


def test_hydrate_skips_peer_envelopes_subagents_and_pull_commands(
    http_mcp_server, monkeypatch, tmp_path: Path
) -> None:
    """Peer envelopes, subagents, and /pull commands make zero HTTP requests to the PKB endpoint."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    assert (
        hydrate_mod.hydrate(
            {
                "session_id": "s-peer",
                "prompt": '<agent-message from="worker">done</agent-message>',
                "agent_type": "ida:ida",
            },
            "claude",
        )
        is None
    )
    assert (
        hydrate_mod.hydrate(
            {
                "session_id": "s-sub",
                "agent_id": "sub-1",
                "prompt": "check the task list",
                "agent_type": "ida:ida",
            },
            "claude",
        )
        is None
    )
    assert (
        hydrate_mod.hydrate(
            {
                "session_id": "s-pull",
                "prompt": "/ida:pull some task",
                "agent_type": "ida:ida",
            },
            "claude",
        )
        is None
    )
    assert hydrate_mod.extract_prompt_query("/ida:pull") == ""
    assert hydrate_mod.extract_prompt_query("/ida:pull --all") == ""
    assert http_mcp_server.requests == []


def test_hydrate_agy_extracts_user_request_and_skips_continuations(
    http_mcp_server, monkeypatch, tmp_path: Path
) -> None:
    """agy PreInvocation hydrates USER_INPUT on invocationNum==0 and skips continuations."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    tx = tmp_path / "agy.jsonl"
    tx.write_text(
        json.dumps(
            {
                "step_index": 0,
                "type": "USER_INPUT",
                "content": "<USER_REQUEST>Check prior axiom notes</USER_REQUEST>",
            }
        )
        + "\n",
        encoding="utf-8",
    )

    assert (
        hydrate_mod.hydrate(
            {"conversationId": "c1", "invocationNum": 1, "transcriptPath": str(tx)},
            "agy",
        )
        is None
    )
    assert http_mcp_server.requests == []

    msg = hydrate_mod.hydrate(
        {"conversationId": "c1", "invocationNum": 0, "transcriptPath": str(tx)},
        "agy",
    )
    assert msg is not None
    assert "Match in PKB" in msg
    assert (
        http_mcp_server.requests[0]["json"]["params"]["arguments"]["query"]
        == "Check prior axiom notes"
    )
