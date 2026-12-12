"""Hermetic tests for crew hardcoded default PKB/MCP and OTel collector endpoints."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

import claude_code_tracer

REPO_ROOT = Path(__file__).resolve().parent.parent
CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
LIB_HOOKS = REPO_ROOT / "lib" / "hooks"

for p in (str(CREW_HOOKS), str(LIB_HOOKS)):
    if p not in sys.path:
        sys.path.insert(0, p)

handlers_spec = importlib.util.spec_from_file_location("crew_handlers", CREW_HOOKS / "handlers.py")
assert handlers_spec is not None and handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(handlers_spec)
handlers_spec.loader.exec_module(handlers)

import dispatch  # type: ignore[import-not-found]


def test_pkb_mcp_url_defaults_when_unset(monkeypatch):
    """When PKB_MCP_URL is unset, crew defaults to the services MCP portal."""
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    assert handlers._resolve_pkb_mcp_url() == "https://mcp.suzor.com/mcp"

    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-default-pkb",
        cwd="/tmp",
    )
    meta = handlers._format_session_metadata(ctx)
    assert "pkb: https://mcp.suzor.com/mcp" in meta


def test_pkb_mcp_url_env_override(monkeypatch):
    """Explicit PKB_MCP_URL env var overrides the hardcoded default."""
    monkeypatch.setenv("PKB_MCP_URL", "http://pkb:8026/mcp")
    assert handlers._resolve_pkb_mcp_url() == "http://pkb:8026/mcp"

    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-override-pkb",
        cwd="/tmp",
    )
    meta = handlers._format_session_metadata(ctx)
    assert "pkb: http://pkb:8026/mcp" in meta


def test_hydrate_uses_default_pkb_url_and_no_cf_secrets(monkeypatch):
    """Prompt hydration routes to default PKB/MCP URL without hardcoded CF Access secrets."""
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    monkeypatch.delenv("CF_ACCESS_CLIENT_ID", raising=False)
    monkeypatch.delenv("CF_ACCESS_CLIENT_SECRET", raising=False)

    captured: dict[str, object] = {}

    def fake_post(mcp_url: str, query: str, headers: dict[str, str], **kwargs):
        captured["mcp_url"] = mcp_url
        captured["headers"] = headers
        return "- [note_1] test"

    with patch.object(handlers, "_post_mcp_search", side_effect=fake_post):
        out = handlers._run_pkb_search("test query")

    assert out == "- [note_1] test"
    assert captured["mcp_url"] == "https://mcp.suzor.com/mcp"
    headers = captured["headers"]
    assert isinstance(headers, dict)
    assert "CF-Access-Client-Id" not in headers
    assert "CF-Access-Client-Secret" not in headers


def test_otel_collector_defaults_when_unset(monkeypatch):
    """When OTel env vars are unset, crew routes to the OTel collector (not Phoenix directly)."""
    for var in (
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "BETA_TRACING_ENDPOINT",
        "GENAI_ENGINE_TRACE_PROTOCOL",
        "OTEL_EXPORTER_OTLP_PROTOCOL",
        "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        monkeypatch.delenv(var, raising=False)

    assert claude_code_tracer.is_telemetry_configured() is True
    cfg = claude_code_tracer.discover_config()
    assert cfg is not None
    assert cfg["endpoint"] == "https://otel.suzor.com/v1/traces"
    assert cfg["protocol"] == "http/protobuf"
    assert cfg["auth_headers"] == {}

    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-default-otel",
        cwd="/tmp",
    )
    meta = handlers._format_session_metadata(ctx)
    assert "tracing: https://otel.suzor.com/v1/traces" in meta


def test_otel_collector_env_override(monkeypatch):
    """Explicit OTel endpoint and protocol env vars override the hardcoded defaults."""
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318/v1/traces")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_PROTOCOL", "grpc")

    cfg = claude_code_tracer.discover_config()
    assert cfg is not None
    assert cfg["endpoint"] == "http://localhost:4318/v1/traces"
    assert cfg["protocol"] == "grpc"

    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-override-otel",
        cwd="/tmp",
    )
    meta = handlers._format_session_metadata(ctx)
    assert "tracing: http://localhost:4318/v1/traces" in meta
