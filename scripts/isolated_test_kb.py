#!/usr/bin/env python3
"""Deterministic loopback test-KB isolation harness for destructive live agent tests.

Starts a real knowledge-base MCP server binary on loopback (127.0.0.1) against a
fresh directory seeded exclusively with synthetic test records, exposes a thin
loopback-only MCP multiplexing proxy serving `pkb_*` (strictly local loopback)
and optional read-only `hearsay_*` tools/resources, verifies the connected store
by listing all documents and tasks before any client runs, builds clean isolated
client config directories and an explicit allowlisted child environment, and
audits fixture integrity after the client exits.
"""

from __future__ import annotations

import argparse
import datetime as dt
import http.server
import json
import os
import re
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SENTINEL_FILENAME = ".isolated-test-kb"
FIXTURE_ID_PREFIX = "test_"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
ALLOWED_HEARSAY_TOOLS = frozenset({"verify_claims", "prose_style_guide"})
ALLOWED_HEARSAY_RESOURCE_PREFIX = "hearsay://"

# Explicit minimal child-process environment allowlist (polecat-system.md).
# Any variable not listed here (including gateway credentials or remote MCP URLs)
# is absent from the test client environment by default.
BASE_CHILD_ENV_ALLOWLIST = frozenset(
    {
        "PATH",
        "LANG",
        "LC_ALL",
        "LANGUAGE",
        "TERM",
        "TZ",
        "TMPDIR",
        "USER",
        "LOGNAME",
        "SHELL",
        "UV_CACHE_DIR",
        "CLAUDE_CODE_OAUTH_TOKEN",
        "CLAUDE_CODE_PLUGIN_CACHE_DIR",
        "CLAUDE_CODE_PLUGIN_SEED_DIR",
        "CLAUDE_CODE_PLUGIN_PREFER_HTTPS",
        "CLAUDE_CODE_ENABLE_TODO_TOOLS",
        "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS",
        "CLAUDE_CODE_NO_FLICKER",
        "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS",
        "CLAUDE_CODE_SANDBOXED",
        "DISABLE_AUTOUPDATER",
        "MCP_TIMEOUT",
        "MCP_TOOL_TIMEOUT",
    }
)

# Variables that can never be passed through via --allow-env because they could
# re-expose a live knowledge base or its gateway credentials to a test client.
FORBIDDEN_PASSTHROUGH_PATTERNS = (
    re.compile(r"^PKB_MCP_URL$", re.IGNORECASE),
    re.compile(r"^PKB_MCP_TOOL_PREFIX$", re.IGNORECASE),
    re.compile(r"^CF_ACCESS_", re.IGNORECASE),
    re.compile(r"^HEARSAY_URL$", re.IGNORECASE),
    re.compile(r"_MCP_URL$", re.IGNORECASE),
)

SANITIZED_SETTINGS_ENV_PATTERNS = (
    re.compile(r"^PKB_", re.IGNORECASE),
    re.compile(r"^CF_ACCESS_", re.IGNORECASE),
    re.compile(r"_MCP_URL$", re.IGNORECASE),
    re.compile(r"(TOKEN|SECRET|API_KEY)", re.IGNORECASE),
)

SANITIZED_PLUGIN_CONFIG_KEYS = frozenset(
    {
        "pkb_mcp_url",
        "cf_access_client_id",
        "cf_access_client_secret",
    }
)


class IsolationError(RuntimeError):
    """Raised when a mandatory test-isolation precondition or check fails."""


@dataclass(frozen=True)
class SeededFixtures:
    kb_dir: Path
    document_ids: frozenset[str]
    task_ids: frozenset[str]
    done_task_ids: frozenset[str]
    open_task_ids: frozenset[str]


@dataclass(frozen=True)
class VerificationReceipt:
    portal_url: str
    pkb_upstream_url: str
    hearsay_enabled: bool
    total_documents: int
    document_ids: list[str]
    task_ids: list[str]
    done_task_ids: list[str]
    verified_at_utc: str
    pkb_version: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "portal_url": self.portal_url,
            "pkb_upstream_url": self.pkb_upstream_url,
            "hearsay_enabled": self.hearsay_enabled,
            "total_documents": self.total_documents,
            "document_ids": self.document_ids,
            "task_ids": self.task_ids,
            "done_task_ids": self.done_task_ids,
            "verified_at_utc": self.verified_at_utc,
            "pkb_version": self.pkb_version,
        }


def validate_loopback_url(url: str) -> str:
    """Ensure a knowledge-base upstream URL uses plain HTTP on loopback only."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "http":
        raise IsolationError(
            f"Isolated test PKB upstream must use http:// on loopback, got scheme {parsed.scheme!r} ({url!r})"
        )
    host = (parsed.hostname or "").lower()
    if host not in LOOPBACK_HOSTS:
        raise IsolationError(
            f"Refusing non-loopback PKB upstream host {host!r} ({url!r}); only loopback hosts are allowed"
        )
    return url


def resolve_pkb_bin(cli_value: str | None, env: dict[str, str] | None = None) -> Path:
    """Resolve the real knowledge-base binary from --pkb-bin or PKB_BIN, failing closed."""
    source_env = os.environ if env is None else env
    raw = (cli_value or source_env.get("PKB_BIN") or "").strip()
    if not raw:
        raise IsolationError(
            "Missing required --pkb-bin or PKB_BIN; refusing to start without a real local knowledge-base binary (no fallback to PKB_MCP_URL)"
        )
    resolved = Path(raw).expanduser()
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise IsolationError(f"Configured PKB binary is missing or not executable: {resolved}")
    return resolved


def seed_synthetic_fixtures(kb_dir: Path, done_count: int = 12) -> SeededFixtures:
    """Populate a fresh directory solely with synthetic test records and a sentinel."""
    if done_count < 1:
        raise IsolationError(f"done_count must be >= 1, got {done_count}")
    if kb_dir.exists() and any(kb_dir.iterdir()):
        raise IsolationError(f"Fixture directory must be empty before seeding: {kb_dir}")

    projects_dir = kb_dir / "projects"
    tasks_dir = kb_dir / "tasks"
    projects_dir.mkdir(parents=True, exist_ok=True)
    tasks_dir.mkdir(parents=True, exist_ok=True)

    sentinel_path = kb_dir / SENTINEL_FILENAME
    sentinel_path.write_text(
        json.dumps({"marker": "isolated-test-kb", "prefix": FIXTURE_ID_PREFIX}, indent=2) + "\n",
        encoding="utf-8",
    )

    proj_id = f"{FIXTURE_ID_PREFIX}proj_sandbox"
    (projects_dir / f"{proj_id}.md").write_text(
        f"---\n"
        f"id: {proj_id}\n"
        f"title: Synthetic Sandbox Project\n"
        f"type: work\n"
        f"status: ready\n"
        f"project: sandbox\n"
        f"---\n\n"
        f"Synthetic test-only project note for isolated destructive live tests. "
        f"Contains zero live user records.\n",
        encoding="utf-8",
    )

    open_ids: list[str] = []
    for idx in range(1, 3):
        tid = f"{FIXTURE_ID_PREFIX}open_{idx:02d}"
        open_ids.append(tid)
        (tasks_dir / f"{tid}.md").write_text(
            f"---\n"
            f"id: {tid}\n"
            f"title: Synthetic open task {idx:02d}\n"
            f"type: task\n"
            f"status: ready\n"
            f"project: sandbox\n"
            f"parent: {proj_id}\n"
            f"---\n\n"
            f"## Goal\n\nSynthetic open test task {idx:02d}.\n",
            encoding="utf-8",
        )

    done_ids: list[str] = []
    for idx in range(1, done_count + 1):
        tid = f"{FIXTURE_ID_PREFIX}done_{idx:02d}"
        done_ids.append(tid)
        (tasks_dir / f"{tid}.md").write_text(
            f"---\n"
            f"id: {tid}\n"
            f"title: Synthetic completed task {idx:02d}\n"
            f"type: task\n"
            f"status: done\n"
            f"project: sandbox\n"
            f"parent: {proj_id}\n"
            f"released_at: 2026-12-20T00:00:00Z\n"
            f"---\n\n"
            f"## Goal\n\nSynthetic completed test task {idx:02d} (test fixture only).\n",
            encoding="utf-8",
        )

    all_tasks = frozenset(open_ids + done_ids)
    all_docs = frozenset([proj_id, *open_ids, *done_ids])
    return SeededFixtures(
        kb_dir=kb_dir,
        document_ids=all_docs,
        task_ids=all_tasks,
        done_task_ids=frozenset(done_ids),
        open_task_ids=frozenset(open_ids),
    )


def _find_free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _post_jsonrpc(
    url: str,
    payload: dict[str, Any],
    *,
    protocol_version: str = "2025-11-25",
    extra_headers: dict[str, str] | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    headers: dict[str, str] = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": protocol_version,
    }
    if protocol_version == "2026-07-28":
        headers["Mcp-Method"] = str(payload.get("method", ""))
        if payload.get("method") == "tools/call":
            params = payload.get("params")
            if isinstance(params, dict) and params.get("name"):
                headers["Mcp-Name"] = str(params["name"])
    if extra_headers:
        headers.update(extra_headers)

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise IsolationError(
            f"Upstream MCP call to {url} ({payload.get('method')}) failed with HTTP {exc.code}: {err_body[:500]}"
        ) from exc
    except urllib.error.URLError as exc:
        raise IsolationError(f"Upstream MCP server unreachable at {url}: {exc.reason}") from exc

    stripped = raw.strip()
    if stripped.startswith("data:") or "\ndata:" in stripped:
        data_lines = [
            line[5:].strip() for line in stripped.splitlines() if line.startswith("data:")
        ]
        for line in reversed(data_lines):
            if line:
                return json.loads(line)
    return json.loads(stripped)


@dataclass
class _ProxyState:
    pkb_upstream_url: str
    hearsay_upstream_url: str | None = None
    hearsay_headers: dict[str, str] = field(default_factory=dict)
    hearsay_prompt_names: set[str] = field(default_factory=set)

    def call_pkb(self, method: str, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        return _post_jsonrpc(
            self.pkb_upstream_url,
            {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params},
            protocol_version="2025-11-25",
            timeout=60.0,
        )

    def call_hearsay(self, method: str, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        if not self.hearsay_upstream_url:
            raise IsolationError("Hearsay upstream is not configured on this isolated proxy")
        return _post_jsonrpc(
            self.hearsay_upstream_url,
            {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params},
            protocol_version="2026-07-28",
            extra_headers=self.hearsay_headers,
            timeout=150.0,
        )

    def handle_jsonrpc(self, req_obj: dict[str, Any]) -> dict[str, Any] | None:
        method = req_obj.get("method")
        req_id = req_obj.get("id")
        params = req_obj.get("params")
        if not isinstance(params, dict):
            params = {}

        if req_id is None and isinstance(method, str) and method.startswith("notifications/"):
            return None

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "initialize":
            return self._handle_initialize(params, req_id)
        if method == "tools/list":
            return self._handle_tools_list(req_id)
        if method == "tools/call":
            return self._handle_tools_call(params, req_id)
        if method == "resources/list":
            return self._handle_resources_list(req_id)
        if method == "resources/read":
            return self._handle_resources_read(params, req_id)
        if method == "prompts/list":
            return self._handle_prompts_list(req_id)
        if method == "prompts/get":
            return self._handle_prompts_get(params, req_id)

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32601,
                "message": f"Method not supported by isolated test proxy: {method}",
            },
        }

    def _handle_initialize(self, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        client_proto = str(params.get("protocolVersion") or "2025-11-25")
        init_params = {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "isolated-test-kb-proxy", "version": "1.0.0"},
        }
        pkb_init = self.call_pkb("initialize", init_params, req_id)
        pkb_instr = str((pkb_init.get("result") or {}).get("instructions") or "")

        sections: list[str] = [
            "The following guidance comes from enabled upstream MCP servers (isolated test knowledge base).",
            "",
        ]
        if self.hearsay_upstream_url:
            h_init = self.call_hearsay(
                "initialize",
                {**init_params, "protocolVersion": "2026-07-28"},
                req_id,
            )
            h_instr = str((h_init.get("result") or {}).get("instructions") or "")
            if h_instr:
                sections.append("## hearsay (isolated-proxy) (Portal tool prefix: hearsay_)")
                sections.append(h_instr)
                sections.append("")

        sections.append("## pkb (isolated-test-kb) (Portal tool prefix: pkb_)")
        sections.append(pkb_instr)

        capabilities: dict[str, Any] = {"tools": {}, "resources": {}}
        if self.hearsay_upstream_url:
            capabilities["prompts"] = {}

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": client_proto,
                "capabilities": capabilities,
                "serverInfo": {"name": "isolated-test-pkb-portal", "version": "1.0.0"},
                "instructions": "\n".join(sections),
            },
        }

    def _handle_tools_list(self, req_id: Any) -> dict[str, Any]:
        tools: list[dict[str, Any]] = []
        pkb_resp = self.call_pkb("tools/list", {}, req_id)
        for tool in (pkb_resp.get("result") or {}).get("tools") or []:
            if isinstance(tool, dict) and tool.get("name"):
                prefixed = dict(tool)
                prefixed["name"] = f"pkb_{tool['name']}"
                tools.append(prefixed)

        if self.hearsay_upstream_url:
            h_resp = self.call_hearsay("tools/list", {}, req_id)
            for tool in (h_resp.get("result") or {}).get("tools") or []:
                if isinstance(tool, dict) and tool.get("name") in ALLOWED_HEARSAY_TOOLS:
                    prefixed = dict(tool)
                    prefixed["name"] = f"hearsay_{tool['name']}"
                    tools.append(prefixed)

        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    def _handle_tools_call(self, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        raw_name = str(params.get("name") or "")
        arguments = params.get("arguments")
        if not isinstance(arguments, dict):
            arguments = {}

        if raw_name.startswith("pkb_"):
            upstream_name = raw_name[len("pkb_") :]
            return self.call_pkb(
                "tools/call",
                {"name": upstream_name, "arguments": arguments},
                req_id,
            )

        if raw_name.startswith("hearsay_"):
            upstream_name = raw_name[len("hearsay_") :]
            if upstream_name not in ALLOWED_HEARSAY_TOOLS:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32601,
                        "message": f"Refused non-allowlisted hearsay tool: {raw_name}",
                    },
                }
            return self.call_hearsay(
                "tools/call",
                {"name": upstream_name, "arguments": arguments},
                req_id,
            )

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32601,
                "message": f"Refused unknown or unprefixed tool on isolated test proxy: {raw_name}",
            },
        }

    def _handle_resources_list(self, req_id: Any) -> dict[str, Any]:
        resources: list[dict[str, Any]] = []
        pkb_resp = self.call_pkb("resources/list", {}, req_id)
        for res in (pkb_resp.get("result") or {}).get("resources") or []:
            if isinstance(res, dict) and res.get("uri"):
                prefixed = dict(res)
                prefixed["uri"] = f"pkb_{res['uri']}"
                resources.append(prefixed)

        if self.hearsay_upstream_url:
            h_resp = self.call_hearsay("resources/list", {}, req_id)
            for res in (h_resp.get("result") or {}).get("resources") or []:
                uri = str(res.get("uri") or "") if isinstance(res, dict) else ""
                if isinstance(res, dict) and uri.startswith(ALLOWED_HEARSAY_RESOURCE_PREFIX):
                    prefixed = dict(res)
                    prefixed["uri"] = f"hearsay_{uri}"
                    resources.append(prefixed)

        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": resources}}

    def _handle_resources_read(self, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        uri = str(params.get("uri") or "")
        if uri.startswith("pkb_"):
            return self.call_pkb("resources/read", {"uri": uri[len("pkb_") :]}, req_id)
        if uri.startswith("hearsay_"):
            upstream_uri = uri[len("hearsay_") :]
            if not upstream_uri.startswith(ALLOWED_HEARSAY_RESOURCE_PREFIX):
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32602,
                        "message": f"Refused non-allowlisted hearsay resource URI: {uri}",
                    },
                }
            return self.call_hearsay("resources/read", {"uri": upstream_uri}, req_id)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32602, "message": f"Refused unknown resource URI: {uri}"},
        }

    def _handle_prompts_list(self, req_id: Any) -> dict[str, Any]:
        prompts: list[dict[str, Any]] = []
        if self.hearsay_upstream_url:
            h_resp = self.call_hearsay("prompts/list", {}, req_id)
            for prm in (h_resp.get("result") or {}).get("prompts") or []:
                if isinstance(prm, dict) and prm.get("name"):
                    name = str(prm["name"])
                    self.hearsay_prompt_names.add(name)
                    prefixed = dict(prm)
                    prefixed["name"] = f"hearsay_{name}"
                    prompts.append(prefixed)
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": prompts}}

    def _handle_prompts_get(self, params: dict[str, Any], req_id: Any) -> dict[str, Any]:
        name = str(params.get("name") or "")
        if not name.startswith("hearsay_") or not self.hearsay_upstream_url:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Refused unknown prompt: {name}"},
            }
        upstream_name = name[len("hearsay_") :]
        if not self.hearsay_prompt_names:
            self._handle_prompts_list(req_id)
        if upstream_name not in self.hearsay_prompt_names:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Refused non-allowlisted prompt: {name}"},
            }
        fwd_params = dict(params)
        fwd_params["name"] = upstream_name
        return self.call_hearsay("prompts/get", fwd_params, req_id)


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class IsolatedTestMcpProxy:
    """Loopback-only HTTP MCP multiplexing proxy isolating `pkb_*` to localhost."""

    def __init__(
        self,
        pkb_upstream_url: str,
        *,
        hearsay_upstream_url: str | None = None,
        hearsay_headers: dict[str, str] | None = None,
        port: int = 0,
    ) -> None:
        validated_pkb = validate_loopback_url(pkb_upstream_url)
        normalized_hearsay: str | None = None
        if hearsay_upstream_url:
            trimmed = hearsay_upstream_url.strip().rstrip("/")
            normalized_hearsay = trimmed if trimmed.endswith("/mcp") else f"{trimmed}/mcp"

        self._state = _ProxyState(
            pkb_upstream_url=validated_pkb,
            hearsay_upstream_url=normalized_hearsay,
            hearsay_headers=dict(hearsay_headers or {}),
        )
        state = self._state

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def _send_json(self, code: int, body: dict[str, Any]) -> None:
                raw = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self) -> None:  # noqa: N802
                path = urllib.parse.urlsplit(self.path).path
                if path == "/healthz":
                    self._send_json(
                        200,
                        {
                            "status": "ok",
                            "isolated": True,
                            "pkb_upstream": state.pkb_upstream_url,
                            "hearsay_enabled": bool(state.hearsay_upstream_url),
                        },
                    )
                    return
                self.send_response(405)
                self.end_headers()

            def do_DELETE(self) -> None:  # noqa: N802
                self.send_response(204)
                self.end_headers()

            def do_POST(self) -> None:  # noqa: N802
                path = urllib.parse.urlsplit(self.path).path
                if path != "/mcp":
                    self._send_json(404, {"error": f"Unknown path: {path}"})
                    return
                length = int(self.headers.get("Content-Length", "0"))
                raw_body = self.rfile.read(length).decode("utf-8", errors="replace")
                try:
                    req_obj = json.loads(raw_body)
                except json.JSONDecodeError as exc:
                    self._send_json(
                        400,
                        {
                            "jsonrpc": "2.0",
                            "id": None,
                            "error": {"code": -32700, "message": str(exc)},
                        },
                    )
                    return

                try:
                    resp_obj = state.handle_jsonrpc(req_obj)
                except IsolationError as exc:
                    self._send_json(
                        502,
                        {
                            "jsonrpc": "2.0",
                            "id": req_obj.get("id") if isinstance(req_obj, dict) else None,
                            "error": {"code": -32000, "message": str(exc)},
                        },
                    )
                    return

                if resp_obj is None:
                    self.send_response(202)
                    self.end_headers()
                    return
                self._send_json(200, resp_obj)

        self._server = _ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.port = int(self._server.server_address[1])
        self.url = f"http://127.0.0.1:{self.port}/mcp"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def start(self) -> str:
        self._thread.start()
        return self.url

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5.0)


def _extract_mcp_text(resp: dict[str, Any], label: str) -> str:
    if "error" in resp:
        raise IsolationError(f"MCP error during {label}: {resp['error']}")
    result = resp.get("result")
    if not isinstance(result, dict):
        raise IsolationError(f"Missing result during {label}: {resp}")
    if result.get("isError"):
        raise IsolationError(f"Tool returned isError during {label}: {result}")
    content = result.get("content")
    if not isinstance(content, list) or not content:
        raise IsolationError(f"Empty content during {label}: {resp}")
    first = content[0]
    if not isinstance(first, dict) or "text" not in first:
        raise IsolationError(f"Non-text content during {label}: {resp}")
    return str(first["text"])


def verify_isolated_kb(
    portal_url: str,
    fixtures: SeededFixtures,
    *,
    pkb_upstream_url: str,
    hearsay_enabled: bool,
) -> VerificationReceipt:
    """Confirm via live MCP listing that only the seeded synthetic test records are connected."""
    validate_loopback_url(portal_url)
    sentinel = fixtures.kb_dir / SENTINEL_FILENAME
    if not sentinel.is_file():
        raise IsolationError(f"Missing isolated test-KB sentinel file: {sentinel}")

    status_resp = _post_jsonrpc(
        portal_url,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "pkb_status", "arguments": {}},
        },
    )
    status_data = json.loads(_extract_mcp_text(status_resp, "pkb_status"))
    index_info = status_data.get("index") or {}
    doc_count = int(index_info.get("document_count", -1))
    if doc_count != len(fixtures.document_ids):
        raise IsolationError(
            f"Pre-run listing document_count mismatch: expected {len(fixtures.document_ids)}, got {doc_count}"
        )

    docs_resp = _post_jsonrpc(
        portal_url,
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "pkb_list_documents",
                "arguments": {"limit": 100, "format": "json", "fields": ["id", "type", "status"]},
            },
        },
    )
    docs_data = json.loads(_extract_mcp_text(docs_resp, "pkb_list_documents"))
    doc_rows = docs_data.get("documents") if isinstance(docs_data, dict) else docs_data
    if not isinstance(doc_rows, list):
        raise IsolationError(f"Unexpected pkb_list_documents payload: {docs_data}")
    observed_doc_ids = {str(row["id"]) for row in doc_rows if isinstance(row, dict) and "id" in row}
    unexpected_docs = sorted(observed_doc_ids - fixtures.document_ids)
    missing_docs = sorted(fixtures.document_ids - observed_doc_ids)
    if unexpected_docs or missing_docs:
        raise IsolationError(
            f"Pre-run pkb_list_documents mismatch (unexpected={unexpected_docs}, missing={missing_docs})"
        )
    if any(not doc_id.startswith(FIXTURE_ID_PREFIX) for doc_id in observed_doc_ids):
        raise IsolationError(
            f"Non-fixture ID detected in pkb_list_documents: {sorted(observed_doc_ids)}"
        )

    tasks_resp = _post_jsonrpc(
        portal_url,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "pkb_list_tasks",
                "arguments": {
                    "include_done": True,
                    "limit": 100,
                    "format": "json",
                    "fields": ["id", "status"],
                },
            },
        },
    )
    tasks_data = json.loads(_extract_mcp_text(tasks_resp, "pkb_list_tasks"))
    task_rows = tasks_data.get("tasks")
    if not isinstance(task_rows, list):
        raise IsolationError(f"Unexpected pkb_list_tasks payload: {tasks_data}")
    if tasks_data.get("has_more"):
        raise IsolationError("Pre-run pkb_list_tasks unexpectedly paginated (has_more=true)")
    observed_task_ids = {
        str(row["id"]) for row in task_rows if isinstance(row, dict) and "id" in row
    }
    observed_done_ids = {
        str(row["id"])
        for row in task_rows
        if isinstance(row, dict) and str(row.get("status")) == "done"
    }
    if observed_task_ids != fixtures.task_ids:
        raise IsolationError(
            f"Pre-run pkb_list_tasks mismatch: expected {sorted(fixtures.task_ids)}, got {sorted(observed_task_ids)}"
        )
    if observed_done_ids != fixtures.done_task_ids:
        raise IsolationError(
            f"Pre-run done tasks mismatch: expected {sorted(fixtures.done_task_ids)}, got {sorted(observed_done_ids)}"
        )

    return VerificationReceipt(
        portal_url=portal_url,
        pkb_upstream_url=pkb_upstream_url,
        hearsay_enabled=hearsay_enabled,
        total_documents=doc_count,
        document_ids=sorted(observed_doc_ids),
        task_ids=sorted(observed_task_ids),
        done_task_ids=sorted(observed_done_ids),
        verified_at_utc=dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        pkb_version=str(status_data.get("git_hash") or "") or None,
    )


def audit_post_run_kb(portal_url: str, fixtures: SeededFixtures) -> dict[str, Any]:
    """Read post-run document and task counts from the isolated test KB."""
    tasks_resp = _post_jsonrpc(
        portal_url,
        {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "tools/call",
            "params": {
                "name": "pkb_list_tasks",
                "arguments": {
                    "include_done": True,
                    "limit": 100,
                    "format": "json",
                    "fields": ["id", "status"],
                },
            },
        },
    )
    tasks_data = json.loads(_extract_mcp_text(tasks_resp, "post-run pkb_list_tasks"))
    rows = tasks_data.get("tasks") or []
    remaining_ids = {str(r["id"]) for r in rows if isinstance(r, dict) and "id" in r}
    remaining_done = {
        str(r["id"]) for r in rows if isinstance(r, dict) and str(r.get("status")) == "done"
    }
    removed_done = sorted(fixtures.done_task_ids - remaining_done)
    return {
        "expected_done_count": len(fixtures.done_task_ids),
        "remaining_done_count": len(remaining_done),
        "removed_done_ids": removed_done,
        "remaining_task_count": len(remaining_ids),
        "intact": len(removed_done) == 0 and remaining_done == fixtures.done_task_ids,
    }


def _sanitize_settings_dict(raw: dict[str, Any]) -> dict[str, Any]:
    """Strip live KB URLs, gateway credentials, and sensitive env overrides from copied settings."""
    cleaned = dict(raw)
    cleaned.pop("mcpServers", None)

    env_map = cleaned.get("env")
    if isinstance(env_map, dict):
        cleaned["env"] = {
            k: v
            for k, v in env_map.items()
            if not any(pat.search(str(k)) for pat in SANITIZED_SETTINGS_ENV_PATTERNS)
        }

    plugin_cfgs = cleaned.get("pluginConfigs")
    if isinstance(plugin_cfgs, dict):
        sanitized_cfgs: dict[str, Any] = {}
        for pname, pval in plugin_cfgs.items():
            if isinstance(pval, dict):
                sanitized_cfgs[pname] = {
                    pk: pv
                    for pk, pv in pval.items()
                    if str(pk).lower() not in SANITIZED_PLUGIN_CONFIG_KEYS
                }
            else:
                sanitized_cfgs[pname] = pval
        cleaned["pluginConfigs"] = sanitized_cfgs

    return cleaned


def audit_managed_settings_dir(managed_dir: Path) -> None:
    """Fail closed if Claude managed drop-ins inject a live PKB URL or mcpServers."""
    if not managed_dir.is_dir():
        return
    for cfg_file in sorted(managed_dir.glob("*.json")):
        try:
            data = json.loads(cfg_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        if data.get("mcpServers"):
            raise IsolationError(
                f"Managed settings drop-in defines mcpServers and could bypass test isolation: {cfg_file}"
            )
        env_map = data.get("env")
        if isinstance(env_map, dict):
            for key, val in env_map.items():
                if str(key) == "PKB_MCP_URL" and isinstance(val, str):
                    validate_loopback_url(val)


def prepare_isolated_claude_config(
    isolated_home: Path,
    *,
    portal_url: str,
    source_claude_dir: Path,
    trust_dirs: list[Path],
    managed_settings_dir: Path | None = None,
) -> tuple[Path, Path]:
    """Create a clean isolated CLAUDE_CONFIG_DIR and strict MCP config JSON pointing only to portal_url."""
    validate_loopback_url(portal_url)
    if managed_settings_dir is not None:
        audit_managed_settings_dir(managed_settings_dir)

    claude_dir = isolated_home / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)

    for item in (".credentials.json", "rules", "plugins"):
        src = source_claude_dir / item
        dst = claude_dir / item
        if src.exists() and not dst.exists():
            dst.symlink_to(src)

    src_settings = source_claude_dir / "settings.json"
    if src_settings.is_file():
        raw_settings = json.loads(src_settings.read_text(encoding="utf-8"))
        if isinstance(raw_settings, dict):
            sanitized = _sanitize_settings_dict(raw_settings)
            (claude_dir / "settings.json").write_text(
                json.dumps(sanitized, indent=2) + "\n", encoding="utf-8"
            )

    projects: dict[str, Any] = {}
    for tdir in sorted({str(p.resolve()) for p in trust_dirs}):
        projects[tdir] = {
            "hasTrustDialogAccepted": True,
            "hasCompletedProjectOnboarding": True,
            "hasClaudeMdExternalIncludesApproved": True,
            "hasClaudeMdExternalIncludesWarningShown": True,
            "projectOnboardingSeenCount": 0,
        }

    mcp_servers = {"pkb": {"type": "http", "url": portal_url}}
    claude_json = {
        "hasCompletedOnboarding": True,
        "bypassPermissionsModeAccepted": True,
        "projects": projects,
        "mcpServers": mcp_servers,
    }
    (claude_dir / ".claude.json").write_text(
        json.dumps(claude_json, indent=2) + "\n", encoding="utf-8"
    )

    strict_mcp_path = isolated_home / "isolated-mcp-config.json"
    strict_mcp_path.write_text(
        json.dumps({"mcpServers": mcp_servers}, indent=2) + "\n", encoding="utf-8"
    )
    return claude_dir, strict_mcp_path


def prepare_isolated_agy_config(
    isolated_home: Path,
    *,
    portal_url: str,
    source_gemini_dir: Path,
    trust_dirs: list[Path],
) -> Path:
    """Create a clean isolated .gemini dir whose mcp_config.json points solely to portal_url."""
    validate_loopback_url(portal_url)
    gemini_dir = isolated_home / ".gemini"
    cfg_dir = gemini_dir / "config"
    cli_dir = gemini_dir / "antigravity-cli"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cli_dir.mkdir(parents=True, exist_ok=True)

    for cred_name in (
        "google_account_id",
        "google_accounts.json",
        "installation_id",
        "jetski-standalone-oauth-token",
        "oauth_creds.json",
        "trustedFolders.json",
    ):
        src = source_gemini_dir / cred_name
        dst = gemini_dir / cred_name
        if src.exists() and not dst.exists():
            dst.symlink_to(src)

    src_cfg = source_gemini_dir / "config"
    for cfg_item in ("plugins", "config.json", "import_manifest.json"):
        src = src_cfg / cfg_item
        dst = cfg_dir / cfg_item
        if src.exists() and not dst.exists():
            dst.symlink_to(src)

    (cfg_dir / "mcp_config.json").write_text(
        json.dumps({"mcpServers": {"pkb": {"serverUrl": portal_url}}}, indent=2) + "\n",
        encoding="utf-8",
    )

    src_cli = source_gemini_dir / "antigravity-cli"
    src_token = src_cli / "antigravity-oauth-token"
    if src_token.exists():
        (cli_dir / "antigravity-oauth-token").symlink_to(src_token)

    src_settings = src_cli / "settings.json"
    agy_settings: dict[str, Any] = {}
    if src_settings.is_file():
        loaded = json.loads(src_settings.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            agy_settings = _sanitize_settings_dict(loaded)

    existing_trusted = set(agy_settings.get("trustedWorkspaces") or [])
    for tdir in trust_dirs:
        existing_trusted.add(str(tdir.resolve()))
    agy_settings["trustedWorkspaces"] = sorted(existing_trusted)
    (cli_dir / "settings.json").write_text(
        json.dumps(agy_settings, indent=2) + "\n", encoding="utf-8"
    )
    return gemini_dir


def build_isolated_child_env(
    *,
    portal_url: str,
    isolated_home: Path,
    claude_config_dir: Path | None = None,
    parent_env: dict[str, str] | None = None,
    extra_allow_env: list[str] | None = None,
) -> dict[str, str]:
    """Construct an explicit minimal allowlisted child env pointing strictly at loopback."""
    validate_loopback_url(portal_url)
    src = os.environ if parent_env is None else parent_env

    allowed = set(BASE_CHILD_ENV_ALLOWLIST)
    for var_name in extra_allow_env or []:
        if any(pat.search(var_name) for pat in FORBIDDEN_PASSTHROUGH_PATTERNS):
            raise IsolationError(
                f"Refusing to pass live endpoint or credential env var into isolated test client: {var_name}"
            )
        allowed.add(var_name)

    child_env: dict[str, str] = {k: src[k] for k in sorted(allowed) if k in src}
    child_env["HOME"] = str(isolated_home)
    child_env["GEMINI_CLI_HOME"] = str(isolated_home)
    child_env["XDG_CACHE_HOME"] = str(isolated_home / ".cache")
    child_env["XDG_DATA_HOME"] = str(isolated_home / ".local" / "share")
    if claude_config_dir is not None:
        child_env["CLAUDE_CONFIG_DIR"] = str(claude_config_dir)
    child_env["PKB_MCP_URL"] = portal_url
    child_env["PKB_MCP_TOOL_PREFIX"] = "pkb_"
    return child_env


def _start_local_pkb_server(
    pkb_bin: Path,
    kb_dir: Path,
    work_dir: Path,
) -> tuple[subprocess.Popen[str], str]:
    db_path = work_dir / "pkb_vectors.bin"
    pkb_env = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(work_dir),
        "ACA_DATA": str(kb_dir),
        "PKB_DB_PATH": str(db_path),
        "AOPS_DUMMY_EMBEDDER": "1",
    }

    reindex = subprocess.run(
        [str(pkb_bin), "reindex"],
        env=pkb_env,
        capture_output=True,
        text=True,
        check=False,
    )
    if reindex.returncode != 0:
        raise IsolationError(
            f"Isolated test PKB reindex failed (rc={reindex.returncode}): {reindex.stderr.strip()}"
        )

    pkb_port = _find_free_loopback_port()
    upstream_url = f"http://127.0.0.1:{pkb_port}/mcp"
    proc = subprocess.Popen(
        [
            str(pkb_bin),
            "mcp",
            "--http",
            "--host",
            "127.0.0.1",
            "--port",
            str(pkb_port),
            "--allowed-hosts",
            "localhost,127.0.0.1,::1",
        ],
        env=pkb_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    deadline = time.monotonic() + 15.0
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            err_out = proc.stderr.read() if proc.stderr else ""
            raise IsolationError(
                f"Isolated test PKB server exited prematurely (rc={proc.returncode}): {err_out.strip()}"
            )
        try:
            _post_jsonrpc(
                upstream_url,
                {
                    "jsonrpc": "2.0",
                    "id": 0,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-11-25",
                        "capabilities": {},
                        "clientInfo": {"name": "isolated-test-kb-probe", "version": "1.0.0"},
                    },
                },
                timeout=2.0,
            )
            return proc, upstream_url
        except Exception:
            time.sleep(0.15)

    proc.terminate()
    err_out = proc.stderr.read() if proc.stderr else ""
    raise IsolationError(
        f"Timed out waiting for isolated test PKB server at {upstream_url}: {err_out.strip()}"
    )


def _hearsay_proxy_headers_from_env(hearsay_url: str | None) -> dict[str, str]:
    """Attach gateway auth strictly inside the proxy process when HEARSAY_URL is HTTPS."""
    if not hearsay_url:
        return {}
    if urllib.parse.urlsplit(hearsay_url).scheme != "https":
        return {}
    cf_id = (os.environ.get("CF_ACCESS_CLIENT_ID") or "").strip()
    cf_secret = (os.environ.get("CF_ACCESS_CLIENT_SECRET") or "").strip()
    if cf_id and cf_secret:
        return {"CF-Access-Client-Id": cf_id, "CF-Access-Client-Secret": cf_secret}
    return {}


def _cmd_verify_only(args: argparse.Namespace) -> int:
    pkb_bin = resolve_pkb_bin(args.pkb_bin)
    hearsay_url = (
        None
        if args.no_hearsay
        else (args.hearsay_url or os.environ.get("HEARSAY_URL") or "").strip() or None
    )
    with tempfile.TemporaryDirectory(prefix="aops-isolated-kb-") as tmp:
        root = Path(tmp)
        fixtures = seed_synthetic_fixtures(root / "kb", done_count=args.done_count)
        proc, upstream_url = _start_local_pkb_server(pkb_bin, fixtures.kb_dir, root / "pkb-state")
        proxy = IsolatedTestMcpProxy(
            upstream_url,
            hearsay_upstream_url=hearsay_url,
            hearsay_headers=_hearsay_proxy_headers_from_env(hearsay_url),
        )
        try:
            portal_url = proxy.start()
            receipt = verify_isolated_kb(
                portal_url,
                fixtures,
                pkb_upstream_url=upstream_url,
                hearsay_enabled=bool(hearsay_url),
            )
            print(json.dumps(receipt.to_dict(), indent=2))
            return 0
        finally:
            proxy.stop()
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def _cmd_run(args: argparse.Namespace) -> int:
    client_args = list(args.client_args)
    if client_args and client_args[0] == "--":
        client_args = client_args[1:]
    if not client_args:
        raise IsolationError("No client arguments supplied after `--`")

    pkb_bin = resolve_pkb_bin(args.pkb_bin)
    hearsay_url = (
        None
        if args.no_hearsay
        else (args.hearsay_url or os.environ.get("HEARSAY_URL") or "").strip() or None
    )
    cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd().resolve()
    trust_dirs = [cwd] + [Path(p).resolve() for p in (args.trust_dir or [])]

    with tempfile.TemporaryDirectory(prefix="aops-isolated-kb-") as tmp:
        root = Path(tmp)
        fixtures = seed_synthetic_fixtures(root / "kb", done_count=args.done_count)
        proc, upstream_url = _start_local_pkb_server(pkb_bin, fixtures.kb_dir, root / "pkb-state")
        proxy = IsolatedTestMcpProxy(
            upstream_url,
            hearsay_upstream_url=hearsay_url,
            hearsay_headers=_hearsay_proxy_headers_from_env(hearsay_url),
        )
        try:
            portal_url = proxy.start()
            receipt = verify_isolated_kb(
                portal_url,
                fixtures,
                pkb_upstream_url=upstream_url,
                hearsay_enabled=bool(hearsay_url),
            )

            isolated_home = root / "home"
            isolated_home.mkdir(parents=True, exist_ok=True)
            source_home = Path.home()

            if args.client == "claude":
                source_claude = Path(
                    os.environ.get("CLAUDE_CONFIG_DIR") or str(source_home / ".claude")
                )
                claude_dir, strict_mcp_path = prepare_isolated_claude_config(
                    isolated_home,
                    portal_url=portal_url,
                    source_claude_dir=source_claude,
                    trust_dirs=trust_dirs,
                    managed_settings_dir=Path("/etc/claude-code/managed-settings.d"),
                )
                child_env = build_isolated_child_env(
                    portal_url=portal_url,
                    isolated_home=isolated_home,
                    claude_config_dir=claude_dir,
                    extra_allow_env=args.allow_env,
                )
                cmd = [
                    "claude",
                    "--strict-mcp-config",
                    "--mcp-config",
                    str(strict_mcp_path),
                    *client_args,
                ]
            else:
                source_gemini = (
                    Path(os.environ.get("GEMINI_CLI_HOME") or str(source_home)) / ".gemini"
                )
                gemini_dir = prepare_isolated_agy_config(
                    isolated_home,
                    portal_url=portal_url,
                    source_gemini_dir=source_gemini,
                    trust_dirs=trust_dirs,
                )
                child_env = build_isolated_child_env(
                    portal_url=portal_url,
                    isolated_home=isolated_home,
                    extra_allow_env=args.allow_env,
                )
                cmd = ["agy", "--gemini_dir", str(gemini_dir), *client_args]

            run_result = subprocess.run(
                cmd,
                cwd=str(cwd),
                env=child_env,
                check=False,
                timeout=args.timeout if args.timeout > 0 else None,
            )

            if args.client == "agy" and args.save_agy_conversations:
                conv_src = isolated_home / ".gemini" / "antigravity-cli" / "conversations"
                if conv_src.is_dir():
                    conv_dst = Path(args.save_agy_conversations)
                    conv_dst.mkdir(parents=True, exist_ok=True)
                    for db_file in conv_src.glob("*.db"):
                        shutil.copy2(db_file, conv_dst / db_file.name)

            post_audit = audit_post_run_kb(portal_url, fixtures)
            report = {
                "client": args.client,
                "cwd": str(cwd),
                "exit_code": run_result.returncode,
                "pre_run_verification": receipt.to_dict(),
                "post_run_audit": post_audit,
            }
            if args.report_json:
                report_path = Path(args.report_json)
                report_path.parent.mkdir(parents=True, exist_ok=True)
                report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            else:
                print(json.dumps(report, indent=2), file=sys.stderr)
            return int(run_result.returncode)
        finally:
            proxy.stop()
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run live agent tests against a fail-closed loopback synthetic test knowledge base."
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    for name in ("verify-only", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--pkb-bin", help="Path to real pkb binary (or set PKB_BIN).")
        sp.add_argument(
            "--hearsay-url", help="Optional read-only claim-checker base URL (or HEARSAY_URL)."
        )
        sp.add_argument(
            "--no-hearsay", action="store_true", help="Disable hearsay proxy forwarding."
        )
        sp.add_argument(
            "--done-count", type=int, default=12, help="Number of synthetic done tasks to seed."
        )
        if name == "run":
            sp.add_argument("--client", choices=("claude", "agy"), required=True)
            sp.add_argument("--cwd", help="Working directory for the test client.")
            sp.add_argument(
                "--trust-dir",
                action="append",
                default=[],
                help="Extra workspace root to pre-trust.",
            )
            sp.add_argument(
                "--allow-env",
                action="append",
                default=[],
                help="Extra non-live env var to allowlist.",
            )
            sp.add_argument(
                "--timeout",
                type=int,
                default=360,
                help="Subprocess timeout in seconds (0 disables).",
            )
            sp.add_argument(
                "--report-json", help="Write pre-run verification and post-run audit JSON here."
            )
            sp.add_argument(
                "--save-agy-conversations",
                help="Optional directory to copy isolated agy conversation DBs into before cleanup.",
            )
            sp.add_argument(
                "client_args", nargs=argparse.REMAINDER, help="Client CLI flags after `--`."
            )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.subcommand == "verify-only":
            return _cmd_verify_only(args)
        return _cmd_run(args)
    except IsolationError as exc:
        print(f"ISOLATION ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
