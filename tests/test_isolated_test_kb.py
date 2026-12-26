"""Behavioural tests for the isolated loopback test-KB harness."""

from __future__ import annotations

import http.server
import json
import socketserver
import threading
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from scripts import isolated_test_kb as itk


class _StubMcpServer:
    """Minimal hermetic loopback JSON-RPC stub standing in for a local MCP upstream."""

    def __init__(self, handler_fn: Any) -> None:
        self.received: list[dict[str, Any]] = []
        self.headers_seen: list[dict[str, str]] = []
        received = self.received
        headers_seen = self.headers_seen

        class _Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                received.append(body)
                headers_seen.append({k.lower(): v for k, v in self.headers.items()})
                resp = handler_fn(body)
                raw = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        class _Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        self._server = _Server(("127.0.0.1", 0), _Handler)
        self.port = int(self._server.server_address[1])
        self.url = f"http://127.0.0.1:{self.port}/mcp"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def __enter__(self) -> _StubMcpServer:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5.0)


def _rpc_post(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5.0) as resp:
        return json.loads(resp.read().decode("utf-8"))


def test_validate_loopback_url_rejects_remote_host() -> None:
    """Bug: accepting a remote HTTPS KB URL would let destructive tests hit a live KB."""
    with pytest.raises(itk.IsolationError, match="http://"):
        itk.validate_loopback_url("https://pkb.example.test/mcp")


def test_validate_loopback_url_rejects_non_loopback_http_host() -> None:
    """Bug: accepting container DNS or LAN hosts over HTTP would allow reaching a live KB."""
    with pytest.raises(itk.IsolationError, match="non-loopback"):
        itk.validate_loopback_url("http://pkb:8026/mcp")


def test_resolve_pkb_bin_fails_closed_when_unset() -> None:
    """Bug: falling back to PKB_MCP_URL when PKB_BIN is missing would connect to a live KB."""
    with pytest.raises(itk.IsolationError, match="no fallback to PKB_MCP_URL"):
        itk.resolve_pkb_bin(None, env={"PKB_MCP_URL": "https://pkb.example.test/mcp"})


def test_proxy_refuses_non_allowlisted_hearsay_tools_and_resources() -> None:
    """Bug: forwarding arbitrary or codemode tools to HEARSAY_URL could pivot to a live portal."""

    def pkb_stub(req: dict[str, Any]) -> dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            "id": req["id"],
            "result": {"tools": [{"name": "status"}], "resources": []},
        }

    def hearsay_stub(req: dict[str, Any]) -> dict[str, Any]:
        if req["method"] == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req["id"],
                "result": {
                    "tools": [
                        {"name": "verify_claims"},
                        {"name": "prose_style_guide"},
                        {"name": "portal_codemode_execute"},
                    ]
                },
            }
        if req["method"] == "resources/list":
            return {
                "jsonrpc": "2.0",
                "id": req["id"],
                "result": {
                    "resources": [
                        {"uri": "hearsay://instructions"},
                        {"uri": "pkb://guides/search"},
                    ]
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req["id"],
            "result": {"content": [{"type": "text", "text": "ok"}]},
        }

    with _StubMcpServer(pkb_stub) as pkb_srv, _StubMcpServer(hearsay_stub) as hearsay_srv:
        proxy = itk.IsolatedTestMcpProxy(
            pkb_srv.url,
            hearsay_upstream_url=hearsay_srv.url,
            hearsay_headers={"CF-Access-Client-Id": "proxy-only-secret"},
        )
        portal_url = proxy.start()
        try:
            listed = _rpc_post(
                portal_url, {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
            )
            tool_names = [t["name"] for t in listed["result"]["tools"]]
            assert tool_names == [
                "pkb_status",
                "hearsay_verify_claims",
                "hearsay_prose_style_guide",
            ]

            blocked_tool = _rpc_post(
                portal_url,
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "hearsay_portal_codemode_execute", "arguments": {}},
                },
            )
            assert "error" in blocked_tool
            assert "non-allowlisted" in blocked_tool["error"]["message"]

            blocked_res = _rpc_post(
                portal_url,
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "resources/read",
                    "params": {"uri": "hearsay_pkb://guides/search"},
                },
            )
            assert "error" in blocked_res
            assert "non-allowlisted" in blocked_res["error"]["message"]

            allowed_call = _rpc_post(
                portal_url,
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {"name": "hearsay_verify_claims", "arguments": {"claims": "x"}},
                },
            )
            assert "result" in allowed_call
            assert any(
                h.get("cf-access-client-id") == "proxy-only-secret"
                for h in hearsay_srv.headers_seen
            )
        finally:
            proxy.stop()


def test_verify_isolated_kb_rejects_unexpected_live_record_id(tmp_path: Path) -> None:
    """Bug: pre-run listing must fail closed if any non-fixture record is returned."""
    fixtures = itk.seed_synthetic_fixtures(tmp_path / "kb", done_count=2)

    def polluted_pkb_stub(req: dict[str, Any]) -> dict[str, Any]:
        name = req["params"]["name"]
        if name == "status":
            payload = {"index": {"document_count": len(fixtures.document_ids)}}
        elif name == "list_documents":
            docs = [
                {"id": doc_id, "type": "task", "status": "done"}
                for doc_id in sorted(fixtures.document_ids)[:-1]
            ]
            docs.append({"id": "live_record_9999", "type": "task", "status": "done"})
            payload = {"documents": docs}
        else:
            payload = {"tasks": [], "has_more": False}
        return {
            "jsonrpc": "2.0",
            "id": req["id"],
            "result": {"content": [{"type": "text", "text": json.dumps(payload)}]},
        }

    with _StubMcpServer(polluted_pkb_stub) as pkb_srv:
        proxy = itk.IsolatedTestMcpProxy(pkb_srv.url)
        portal_url = proxy.start()
        try:
            with pytest.raises(itk.IsolationError, match="live_record_9999"):
                itk.verify_isolated_kb(
                    portal_url,
                    fixtures,
                    pkb_upstream_url=pkb_srv.url,
                    hearsay_enabled=False,
                )
        finally:
            proxy.stop()


def test_build_isolated_child_env_uses_allowlist_and_blocks_live_vars(tmp_path: Path) -> None:
    """Bug: inheriting ambient env vars would leak live gateway tokens and remote MCP URLs."""
    parent_env = {
        "PATH": "/usr/bin:/bin",
        "CLAUDE_CODE_OAUTH_TOKEN": "cli-auth-token",
        "CF_ACCESS_CLIENT_ID": "live-cf-id",
        "CF_ACCESS_CLIENT_SECRET": "live-cf-secret",
        "PKB_MCP_URL": "https://pkb.example.test/mcp",
        "CUSTOM_REMOTE_MCP_URL": "https://remote.example.test/mcp",
        "HEARSAY_URL": "http://hearsay:8030",
        "UNRELATED_SECRET": "do-not-leak",
    }
    child_env = itk.build_isolated_child_env(
        portal_url="http://127.0.0.1:19999/mcp",
        isolated_home=tmp_path,
        claude_config_dir=tmp_path / ".claude",
        parent_env=parent_env,
    )

    assert child_env["PKB_MCP_URL"] == "http://127.0.0.1:19999/mcp"
    assert child_env["PKB_MCP_TOOL_PREFIX"] == "pkb_"
    assert child_env["CLAUDE_CODE_OAUTH_TOKEN"] == "cli-auth-token"
    for leaked_key in (
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
        "CUSTOM_REMOTE_MCP_URL",
        "HEARSAY_URL",
        "UNRELATED_SECRET",
    ):
        assert leaked_key not in child_env

    with pytest.raises(itk.IsolationError, match="Refusing to pass live endpoint"):
        itk.build_isolated_child_env(
            portal_url="http://127.0.0.1:19999/mcp",
            isolated_home=tmp_path,
            parent_env=parent_env,
            extra_allow_env=["CF_ACCESS_CLIENT_ID"],
        )


def test_prepare_isolated_client_configs_strip_live_servers_and_env_overrides(
    tmp_path: Path,
) -> None:
    """Bug: copied client settings or configs carrying live URLs/tokens would bypass env isolation."""
    src_claude = tmp_path / "src_claude"
    src_claude.mkdir()
    (src_claude / "settings.json").write_text(
        json.dumps(
            {
                "env": {
                    "PKB_MCP_URL": "https://pkb.example.test/mcp",
                    "CF_ACCESS_CLIENT_ID": "live-id",
                    "CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY": "1",
                },
                "pluginConfigs": {
                    "crew@aops": {
                        "pkb_mcp_url": "https://pkb.example.test/mcp",
                        "cf_access_client_id": "live-id",
                        "safe_flag": True,
                    }
                },
                "mcpServers": {"pkb": {"type": "http", "url": "https://pkb.example.test/mcp"}},
            }
        ),
        encoding="utf-8",
    )

    src_gemini = tmp_path / "src_gemini"
    (src_gemini / "config").mkdir(parents=True)
    (src_gemini / "antigravity-cli").mkdir(parents=True)
    (src_gemini / "config" / "mcp_config.json").write_text(
        json.dumps({"mcpServers": {"pkb": {"serverUrl": "https://pkb.example.test/mcp"}}}),
        encoding="utf-8",
    )

    iso_home = tmp_path / "iso_home"
    portal = "http://127.0.0.1:19123/mcp"
    claude_dir, strict_mcp = itk.prepare_isolated_claude_config(
        iso_home,
        portal_url=portal,
        source_claude_dir=src_claude,
        trust_dirs=[tmp_path],
    )
    gemini_dir = itk.prepare_isolated_agy_config(
        iso_home,
        portal_url=portal,
        source_gemini_dir=src_gemini,
        trust_dirs=[tmp_path],
    )

    sanitized_settings = json.loads((claude_dir / "settings.json").read_text(encoding="utf-8"))
    assert "mcpServers" not in sanitized_settings
    assert "PKB_MCP_URL" not in sanitized_settings["env"]
    assert "CF_ACCESS_CLIENT_ID" not in sanitized_settings["env"]
    assert sanitized_settings["env"]["CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY"] == "1"
    assert "pkb_mcp_url" not in sanitized_settings["pluginConfigs"]["crew@aops"]
    assert "cf_access_client_id" not in sanitized_settings["pluginConfigs"]["crew@aops"]
    assert sanitized_settings["pluginConfigs"]["crew@aops"]["safe_flag"] is True

    strict_cfg = json.loads(strict_mcp.read_text(encoding="utf-8"))
    assert strict_cfg == {"mcpServers": {"pkb": {"type": "http", "url": portal}}}

    agy_cfg = json.loads((gemini_dir / "config" / "mcp_config.json").read_text(encoding="utf-8"))
    assert agy_cfg == {"mcpServers": {"pkb": {"serverUrl": portal}}}


def test_audit_managed_settings_dir_rejects_live_pkb_or_mcp_servers(tmp_path: Path) -> None:
    """Bug: a managed-settings drop-in injecting a live PKB_MCP_URL or mcpServers would bypass isolation."""
    managed = tmp_path / "managed-settings.d"
    managed.mkdir()
    (managed / "ok.json").write_text(
        json.dumps({"enabledPlugins": {"crew@aops": True}}), encoding="utf-8"
    )
    itk.audit_managed_settings_dir(managed)

    (managed / "bad-env.json").write_text(
        json.dumps({"env": {"PKB_MCP_URL": "https://pkb.example.test/mcp"}}),
        encoding="utf-8",
    )
    with pytest.raises(itk.IsolationError, match="http://"):
        itk.audit_managed_settings_dir(managed)

    (managed / "bad-env.json").unlink()
    (managed / "bad-mcp.json").write_text(
        json.dumps(
            {"mcpServers": {"pkb": {"type": "http", "url": "https://pkb.example.test/mcp"}}}
        ),
        encoding="utf-8",
    )
    with pytest.raises(itk.IsolationError, match="mcpServers"):
        itk.audit_managed_settings_dir(managed)
