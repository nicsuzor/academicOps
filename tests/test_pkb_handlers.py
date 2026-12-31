"""Stateless MCP prompt hydration request shape and peer/subagent skipping."""

from __future__ import annotations

import http.server
import importlib.util
import json
import sys
import threading
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
PKB_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"

if str(PKB_HOOKS) not in sys.path:
    sys.path.insert(0, str(PKB_HOOKS))

handlers_spec = importlib.util.spec_from_file_location("pkb_handlers", PKB_HOOKS / "handlers.py")
assert handlers_spec is not None and handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(handlers_spec)
sys.modules["pkb_handlers"] = handlers
handlers_spec.loader.exec_module(handlers)

from dispatch import HookContext  # type: ignore[import-not-found]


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


def test_hydrate_sends_one_post_with_headers(http_mcp_server, monkeypatch, tmp_path: Path) -> None:
    """Default tool name is 'pkb_search'; one stateless POST carries W3C trace/baggage and CF auth."""
    tracer_dir = tmp_path / ".claude" / "tracer"
    tracer_dir.mkdir(parents=True, exist_ok=True)
    trace_id = "0123456789abcdef0123456789abcdef"
    span_id = "0123456789abcdef"
    (tracer_dir / "s123.json").write_text(
        json.dumps({"current_trace": {"trace_id": trace_id, "root_span_id": span_id}}),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "wid")
    monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "wsec")
    monkeypatch.delenv("PKB_MCP_TOOL_PREFIX", raising=False)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s123",
        raw={"prompt": "what are the axioms?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert "<academicOps PKB search results>" in res.inject_text
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    assert "x-session-id" not in req["headers"]
    assert req["headers"]["traceparent"] == f"00-{trace_id}-{span_id}-01"
    assert "session.id=s123" in req["headers"]["baggage"]
    assert "prompt.id=" in req["headers"]["baggage"]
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
    assert meta["traceparent"] == f"00-{trace_id}-{span_id}-01"
    assert meta["baggage"] == req["headers"]["baggage"]
    args = req["json"]["params"]["arguments"]
    assert args["query"] == "what are the axioms?"
    assert args["limit"] == 5
    assert args["detail"] == "snippet"
    assert "session_id" not in args
    assert "_session" not in args


def test_hydrate_skips_peer_envelopes_subagents_and_pull_commands(
    http_mcp_server, monkeypatch, tmp_path: Path
) -> None:
    """Peer envelopes, subagents, and /pull commands make zero HTTP requests to the PKB endpoint."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    peer_ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-peer",
        raw={"prompt": '<agent-message from="worker">done</agent-message>'},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    sub_ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-sub",
        agent_id="sub-1",
        raw={"prompt": "check the task list"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    pull_ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-pull",
        raw={"prompt": "/ida:pull some task"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )

    assert handlers.hydrate(peer_ctx) is None
    assert handlers.hydrate(sub_ctx) is None
    assert handlers.hydrate(pull_ctx) is None
    assert handlers.extract_prompt_query("/ida:pull") == ""
    assert handlers.extract_prompt_query("/ida:pull --all") == ""
    assert http_mcp_server.requests == []
