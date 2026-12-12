"""Tests for MCP spool tracing route when OTLP endpoints are unset (e.g. Duet)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_HOOKS_DIR = Path(__file__).resolve().parents[1] / "plugins" / "ida" / "hooks"
_LIB_HOOKS_DIR = Path(__file__).resolve().parents[1] / "lib" / "hooks"
for _d in (_HOOKS_DIR, _LIB_HOOKS_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

import claude_code_tracer  # noqa: E402
import handlers  # noqa: E402
import premise_check_gate as pcg  # noqa: E402
import premise_check_verdict as pcv  # noqa: E402
import report_argument as ra  # noqa: E402
from dispatch import HookContext, Kind  # noqa: E402

_ANY_BASIS = ra.load_vocabulary().basis[0].phrase

_OTLP_VARS = (
    "GENAI_ENGINE_TRACE_ENDPOINT",
    "GENAI_ENGINE_API_KEY",
    "GENAI_ENGINE_TRACE_PROTOCOL",
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    "OTEL_EXPORTER_OTLP_HEADERS",
    "OTEL_EXPORTER_OTLP_TRACES_HEADERS",
    "OTEL_EXPORTER_OTLP_PROTOCOL",
    "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
)


@pytest.fixture()
def unconfigured_otel_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for var in _OTLP_VARS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.delenv("AOPS_SESSION_ID", raising=False)
    monkeypatch.delenv("AOPS_TRACE_DISABLE_SPOOL", raising=False)
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    monkeypatch.setenv("AOPS_PREMISE_CHECK_STATE_DIR", str(tmp_path / "gate"))
    monkeypatch.setenv("PKB_MCP_URL", "http://pkb.invalid/mcp")
    return spool_dir


def test_discover_config_returns_mcp_spool_when_otel_unset(unconfigured_otel_env: Path) -> None:
    cfg = claude_code_tracer.discover_config()
    assert cfg is not None
    assert cfg["mode"] == "mcp_spool"
    assert cfg["spool_dir"] == str(unconfigured_otel_env)


def test_discover_config_returns_none_when_spool_disabled(
    unconfigured_otel_env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("AOPS_TRACE_DISABLE_SPOOL", "1")
    assert claude_code_tracer.discover_config() is None


def test_build_and_export_spans_writes_phoenix_jsonl(unconfigured_otel_env: Path) -> None:
    cfg = claude_code_tracer.discover_config()
    assert cfg is not None
    session_id = "11111111-2222-3333-4444-555555555555"
    trace_id = claude_code_tracer._new_trace_id()
    root_id = claude_code_tracer._new_span_id()
    rec = claude_code_tracer._build_tool_span_record(
        tool_name="Read",
        tool_input={"file_path": "/workspace/README.md"},
        tool_response={"content": "ok"},
        start_ns=1_700_000_000_000_000_000,
        end_ns=1_700_000_000_500_000_000,
        trace_id=trace_id,
        root_span_id=root_id,
    )
    ok = claude_code_tracer._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[rec],
    )
    assert ok is True

    spool_file = claude_code_tracer.spool_path_for_session(cfg["spool_dir"], session_id)
    assert spool_file.is_file()
    lines = [
        json.loads(line) for line in spool_file.read_text(encoding="utf-8").splitlines() if line
    ]
    assert len(lines) == 1
    span = lines[0]
    assert span["context"]["trace_id"] == trace_id
    assert len(span["context"]["span_id"]) == 16
    assert span["parent_id"] == root_id
    assert span["span_kind"] == "TOOL"
    assert span["status_code"] == "OK"
    assert span["start_time"].endswith("+00:00")
    assert span["end_time"].endswith("+00:00")
    assert span["attributes"]["session.id"] == session_id
    assert span["attributes"]["openinference.project.name"] == cfg["project_name"]
    assert span["attributes"]["tool.name"] == "Read"


def test_record_verdict_succeeds_via_mcp_spool_and_disarms_gate(
    unconfigured_otel_env: Path,
) -> None:
    session_id = "22222222-3333-4444-5555-666666666666"
    pcg.arm(session_id, claim_id="report-1")
    reason = "\n".join(
        [
            "Judged: report-1; asks tg-1",
            "Valid: (2) holds -- verified directly",
            f"Supported: weakest {_ANY_BASIS} -- (1)",
            "Answered: tg-1 ← (2)",
            "Sufficient: (2) material; sufficiency obvious",
            "Waived: block -- test",
            "Relay: none",
        ]
    )
    res = pcv.record_verdict(
        session_id=session_id,
        claim_id="report-1",
        verdict="PASS",
        reason=reason,
    )
    assert res["ok"] is True
    assert res["disarmed"] is True
    assert res["transport"] == "mcp_spool"
    assert pcg.is_armed(session_id) is False

    spool_file = Path(res["spool_path"])
    assert spool_file.is_file()
    lines = [
        json.loads(line) for line in spool_file.read_text(encoding="utf-8").splitlines() if line
    ]
    assert any(s["attributes"].get("premise_check.claim_id") == "report-1" for s in lines)


def test_session_start_mentions_spool_when_otel_unset(
    unconfigured_otel_env: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(tmp_path / "env"))
    ctx = HookContext(client="claude", event="SessionStart", session_id="sess-spool-start")
    res = handlers.session_start(ctx)
    assert res is not None
    assert "phoenix_createSpans" in (res.inject_text or "")


def test_stop_blocks_once_for_unflushed_spool_and_does_not_loop(
    unconfigured_otel_env: Path,
) -> None:
    cfg = claude_code_tracer.discover_config()
    assert cfg is not None
    session_id = "33333333-4444-5555-6666-777777777777"
    trace_id = claude_code_tracer._new_trace_id()
    root_id = claude_code_tracer._new_span_id()

    # Turn 1: real work span spooled
    rec1 = claude_code_tracer._build_tool_span_record(
        tool_name="Bash",
        tool_input={"command": "echo hi"},
        tool_response={"stdout": "hi"},
        start_ns=1_700_000_000_000_000_000,
        end_ns=1_700_000_000_500_000_000,
        trace_id=trace_id,
        root_span_id=root_id,
    )
    claude_code_tracer._build_and_export_spans(
        config=cfg, session_id=session_id, username=None, span_records=[rec1]
    )

    ctx = HookContext(
        client="claude", event="Stop", session_id=session_id, raw={"session_id": session_id}
    )
    first_stop = handlers.stop(ctx)
    assert first_stop is not None
    assert first_stop.kind == Kind.BLOCK
    assert "phoenix_createSpans" in (first_stop.inject_text or "")

    # Agent flushes lines 0..2 and marks flushed_lines = 2, while flush turn emits portal_codemode_execute span
    claude_code_tracer.mark_spool_flushed(cfg["spool_dir"], session_id, flushed_lines=2)
    flush_rec = claude_code_tracer._build_tool_span_record(
        tool_name="mcp__services__portal_codemode_execute",
        tool_input={"code": "phoenix_createSpans"},
        tool_response={"total_queued": 1},
        start_ns=1_700_000_001_000_000_000,
        end_ns=1_700_000_001_500_000_000,
        trace_id=claude_code_tracer._new_trace_id(),
        root_span_id=claude_code_tracer._new_span_id(),
    )
    claude_code_tracer._build_and_export_spans(
        config=cfg, session_id=session_id, username=None, span_records=[flush_rec]
    )

    second_stop = handlers.stop(ctx)
    assert second_stop is None or second_stop.kind != Kind.BLOCK
