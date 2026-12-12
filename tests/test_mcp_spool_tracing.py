"""Tests for MCP-spool fallback tracing when OTLP is unconfigured."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
if str(CREW_HOOKS) not in sys.path:
    sys.path.append(str(CREW_HOOKS))

import claude_code_tracer as cct
import dispatch
import hearsay_verdict as hv

_handlers_spec = importlib.util.spec_from_file_location(
    "mcp_spool_crew_handlers", CREW_HOOKS / "handlers.py"
)
assert _handlers_spec is not None and _handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(_handlers_spec)
sys.modules["mcp_spool_crew_handlers"] = handlers
_handlers_spec.loader.exec_module(handlers)


@pytest.fixture(autouse=True)
def isolated_spool_env(tmp_path, monkeypatch):
    """Isolate state directories and strip OTLP/spool environment variables."""
    tracer_dir = tmp_path / "tracer_state"
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AOPS_STATE_DIR", str(tmp_path / "aops_state"))
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tracer_dir))
    monkeypatch.setattr(cct, "STATE_DIR", tracer_dir)
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(tmp_path / "pointer_dir"))
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path / "gate_state"))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000/mcp")
    for var in (
        "CLAUDE_ENV_FILE",
        "AOPS_SESSION_ID",
        "AOPS_TRACE_SPOOL_DIR",
        "AOPS_TRACE_DISABLE_SPOOL",
        "AOPS_TELEMETRY_FAILURE_MODE",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "BETA_TRACING_ENDPOINT",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        monkeypatch.delenv(var, raising=False)


def _sample_span_record(
    tool_name: str = "Read",
    trace_id: str = "a" * 32,
    root_span_id: str = "b" * 16,
    span_id: str = "c" * 16,
) -> dict[str, Any]:
    return cct._build_tool_span_record(
        tool_name=tool_name,
        tool_input={"file_path": "/workspace/README.md"},
        tool_response={"ok": True},
        start_ns=1_700_000_000_000_000_000,
        end_ns=1_700_000_000_050_000_000,
        trace_id=trace_id,
        root_span_id=root_span_id,
        span_id=span_id,
    )


# ---------------------------------------------------------------------------
# 1. discover_config()
# ---------------------------------------------------------------------------


def test_discover_config_returns_none_when_otlp_unset_and_spool_inactive(tmp_path):
    assert cct.discover_config() is None
    assert cct.discover_config({"session_id": "sess-inactive", "cwd": str(tmp_path)}) is None


def test_discover_config_returns_none_when_block_mode_even_with_spool_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "block")
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(tmp_path / "spool"))
    assert cct.discover_config({"session_id": "sess-block", "cwd": str(tmp_path)}) is None


def test_discover_config_returns_none_when_spool_disabled(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_TRACE_DISABLE_SPOOL", "1")
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(tmp_path / "spool"))
    assert cct.discover_config({"session_id": "sess-disabled", "cwd": str(tmp_path)}) is None


def test_discover_config_returns_mcp_spool_when_spool_dir_set(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    cfg = cct.discover_config({"session_id": "sess-spool-env", "cwd": str(tmp_path)})
    assert cfg is not None
    assert cfg["mode"] == "mcp_spool"


def test_discover_config_returns_mcp_spool_when_session_activated(tmp_path):
    cct.activate_spool_session("sess-activated")
    cfg = cct.discover_config({"session_id": "sess-activated", "cwd": str(tmp_path)})
    assert cfg is not None
    assert cfg["mode"] == "mcp_spool"
    assert cct.discover_config({"session_id": "sess-other", "cwd": str(tmp_path)}) is None


# ---------------------------------------------------------------------------
# 2. _build_and_export_spans() in mcp_spool mode
# ---------------------------------------------------------------------------


def test_build_and_export_spans_writes_valid_phoenix_rest_jsonl(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    session_id = "sess-spool-write"
    cfg = cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    rec = _sample_span_record()
    ok = cct._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[rec],
        cwd=str(tmp_path),
    )
    assert ok is True

    spool_file = spool_dir / f"{session_id}.jsonl"
    assert spool_file.is_file()
    lines = [line for line in spool_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) == 1

    span = json.loads(lines[0])
    for required_key in (
        "name",
        "context",
        "span_kind",
        "parent_id",
        "start_time",
        "end_time",
        "status_code",
        "attributes",
        "events",
    ):
        assert required_key in span

    assert span["name"] == "Read"
    assert isinstance(span["context"], dict)
    assert span["context"]["trace_id"] == "a" * 32
    assert isinstance(span["context"]["span_id"], str) and len(span["context"]["span_id"]) == 16
    assert span["parent_id"] == "b" * 16
    assert isinstance(span["span_kind"], str) and span["span_kind"]
    assert isinstance(span["start_time"], str) and span["start_time"]
    assert isinstance(span["end_time"], str) and span["end_time"]
    assert span["status_code"] in ("OK", "UNSET", "ERROR")
    assert isinstance(span["attributes"], dict)
    assert isinstance(span["events"], list)


def test_build_and_export_spans_works_without_opentelemetry(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    session_id = "sess-no-otel"
    cfg = cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    for mod_name in list(sys.modules):
        if mod_name == "opentelemetry" or mod_name.startswith("opentelemetry."):
            monkeypatch.setitem(sys.modules, mod_name, None)
    monkeypatch.setitem(sys.modules, "opentelemetry", None)
    monkeypatch.setattr(
        cct,
        "_otel_imports",
        lambda: (_ for _ in ()).throw(ImportError("opentelemetry not installed")),
    )

    rec = _sample_span_record(span_id="d" * 16)
    ok = cct._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[rec],
        cwd=str(tmp_path),
    )
    assert ok is True
    assert (spool_dir / f"{session_id}.jsonl").is_file()


def test_build_and_export_spans_redacts_secrets_before_writing(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    tok_secret = "tok_super_secret_value_1111"
    key_secret = "key_super_secret_value_2222"
    app_secret = "sec_super_secret_value_3333"
    monkeypatch.setenv("TEST_SERVICE_TOKEN", tok_secret)
    monkeypatch.setenv("TEST_SERVICE_API_KEY", key_secret)
    monkeypatch.setenv("TEST_SERVICE_SECRET", app_secret)

    session_id = "sess-redact-spool"
    cfg = cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    raw_rec = {
        "trace_id_hex": "a" * 32,
        "span_id_hex": "e" * 16,
        "parent_span_id_hex": "b" * 16,
        "name": f"Bash {tok_secret}",
        "kind": None,
        "start_ns": 1_700_000_000_000_000_000,
        "end_ns": 1_700_000_000_010_000_000,
        "attributes": {
            "openinference.span.kind": "TOOL",
            "input.value": f"api_key={key_secret}",
            "output.value": f"secret={app_secret}",
        },
        "force_span_id": True,
    }

    ok = cct._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[raw_rec],
        cwd=str(tmp_path),
    )
    assert ok is True

    raw_written = (spool_dir / f"{session_id}.jsonl").read_text(encoding="utf-8")
    assert tok_secret not in raw_written
    assert key_secret not in raw_written
    assert app_secret not in raw_written
    assert "<REDACTED_SECRET>" in raw_written


def test_build_and_export_spans_rejects_empty_or_missing_session_id(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    cfg = cct.discover_config({"session_id": "sess-valid-for-cfg", "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    rec = _sample_span_record()
    for bad_session_id in ("", "   ", None):
        try:
            ok = cct._build_and_export_spans(
                config=cfg,
                session_id=bad_session_id,  # type: ignore[arg-type]
                username="tester",
                span_records=[rec],
                cwd=str(tmp_path),
            )
            assert ok is False
        except ValueError:
            pass
        assert not (spool_dir / "default.jsonl").exists()
        assert not list(spool_dir.glob("*.jsonl"))


# ---------------------------------------------------------------------------
# 3. pending_spool_flush(session_id, config)
# ---------------------------------------------------------------------------


def test_pending_spool_flush_tracks_turns_and_returns_none_when_caught_up(tmp_path, monkeypatch):
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    session_id = "sess-flush-turns"
    cfg = cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    # Turn 1: write 2 spans
    assert cct._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[
            _sample_span_record(span_id="1" * 16),
            _sample_span_record(span_id="2" * 16),
        ],
        cwd=str(tmp_path),
    )

    pending_turn1 = cct.pending_spool_flush(session_id, cfg)
    assert pending_turn1 is not None

    state_file = spool_dir / f"{session_id}.state.json"
    assert state_file.is_file()
    state = json.loads(state_file.read_text(encoding="utf-8"))
    assert state["prompted_lines"] == 2

    # Simulate phoenix_createSpans flushing lines 0..2 and updating flushed_lines
    state["flushed_lines"] = 2
    state_file.write_text(json.dumps(state), encoding="utf-8")
    assert cct.pending_spool_flush(session_id, cfg) is None

    # Also returns None when flushed_lines > total_lines
    state["flushed_lines"] = 5
    state_file.write_text(json.dumps(state), encoding="utf-8")
    assert cct.pending_spool_flush(session_id, cfg) is None

    # Reset flushed_lines to actual flushed count (2) and append a Turn 2 span (total 3)
    state["flushed_lines"] = 2
    state_file.write_text(json.dumps(state), encoding="utf-8")

    assert cct._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[_sample_span_record(span_id="3" * 16)],
        cwd=str(tmp_path),
    )

    pending_turn2 = cct.pending_spool_flush(session_id, cfg)
    assert pending_turn2 is not None
    state_after = json.loads(state_file.read_text(encoding="utf-8"))
    assert state_after["prompted_lines"] == 3
    assert state_after["flushed_lines"] == 2

    state_after["flushed_lines"] = 3
    state_file.write_text(json.dumps(state_after), encoding="utf-8")
    assert cct.pending_spool_flush(session_id, cfg) is None


# ---------------------------------------------------------------------------
# 4. handlers.session_start()
# ---------------------------------------------------------------------------


def test_session_start_activates_spool_and_advises_when_otlp_unset(tmp_path):
    session_id = "sess-start-spool"
    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id=session_id,
        cwd=str(tmp_path),
    )

    result = handlers.session_start(ctx)
    assert result is not None
    assert result.kind is dispatch.Kind.ADVISE
    assert "phoenix_createSpans" in result.inject_text
    assert "project_identifier" in result.inject_text
    assert f"{session_id}.state.json" in result.inject_text

    cfg = cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None
    assert cfg["mode"] == "mcp_spool"


def test_session_start_refuses_when_mode_is_block(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "block")
    session_id = "sess-start-block"
    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id=session_id,
        cwd=str(tmp_path),
    )

    result = handlers.session_start(ctx)
    assert result is not None
    assert result.kind is dispatch.Kind.REFUSE
    assert cct.discover_config({"session_id": session_id, "cwd": str(tmp_path)}) is None


# ---------------------------------------------------------------------------
# 5. hearsay_verdict.record_verdict()
# ---------------------------------------------------------------------------


class _SpoolModeStubTracer:
    def __init__(self, spool_dir: Path) -> None:
        self._spool_dir = spool_dir

    def discover_config(self) -> dict[str, Any]:
        return {"mode": "mcp_spool", "spool_dir": str(self._spool_dir), "project_name": "test"}

    def _new_trace_id(self) -> str:
        return "1" * 32

    def _new_span_id(self) -> str:
        return "2" * 16

    def _load_state(self, session_id: str) -> dict[str, Any]:
        return {}

    def _redact_secrets(self, value: Any) -> str:
        return json.dumps(value) if not isinstance(value, str) else value

    def _truncate(self, value: Any) -> str:
        return value if isinstance(value, str) else str(value)

    def _build_tool_span_record(self, **kwargs: Any) -> dict[str, Any]:
        return {
            "trace_id_hex": kwargs["trace_id"],
            "span_id_hex": self._new_span_id(),
            "parent_span_id_hex": kwargs["root_span_id"],
            "name": kwargs["tool_name"],
            "kind": None,
            "start_ns": kwargs["start_ns"],
            "end_ns": kwargs["end_ns"],
            "attributes": {"openinference.span.kind": "TOOL", "tool.name": kwargs["tool_name"]},
            "force_span_id": False,
        }

    def _build_and_export_spans(self, **_kwargs: Any) -> bool:
        return True


def test_record_verdict_treats_mcp_spool_as_untraced_via_stub(tmp_path):
    stub = _SpoolModeStubTracer(tmp_path / "spool")
    result = hv.record_verdict(
        session_id="sess-verdict-spool-stub",
        report_id="task_fixture_01",
        verdict="PASS",
        reason="Verified against primary output.",
        tracer_mod=stub,
    )

    assert result["span_emitted"] is False
    assert result["untraced"] is True
    ledger = tmp_path / "gate_state" / "untraced_verdicts.jsonl"
    assert ledger.is_file()
    entries = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines() if line]
    assert any(e["report_id"] == "task_fixture_01" and e["untraced"] is True for e in entries)


def test_record_verdict_treats_mcp_spool_as_untraced_with_real_tracer(tmp_path, monkeypatch):
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(tmp_path / "spool"))
    cfg = cct.discover_config()
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    result = hv.record_verdict(
        session_id="sess-verdict-spool-real",
        report_id="task_fixture_02",
        verdict="PASS",
        reason="Verified against primary output.",
        tracer_mod=cct,
    )

    assert result["span_emitted"] is False
    assert result["untraced"] is True
    ledger = tmp_path / "gate_state" / "untraced_verdicts.jsonl"
    assert ledger.is_file()
    entries = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines() if line]
    assert any(e["report_id"] == "task_fixture_02" and e["untraced"] is True for e in entries)
