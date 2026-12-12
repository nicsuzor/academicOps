"""Tests for OpenTelemetry failure surfacing across emitters and hooks.

Covers specs/observability/observability.md ("Telemetry failure surfacing and session gating").
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from opentelemetry.sdk.trace.export import SpanExportResult

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
SCRIPTS_DIR = REPO_ROOT / "scripts"

# IDA_HOOKS goes first: other test modules import ida's handlers.py by its bare name.
for p in (str(SCRIPTS_DIR), str(IDA_HOOKS)):
    if p in sys.path:
        sys.path.remove(p)
    sys.path.insert(0, p)

import ci_otel_hooks
import claude_code_tracer
import dispatch
import hearsay_gate
import hearsay_verdict

# ida owns session setup and the telemetry diagnostic handler.
_handlers_spec = importlib.util.spec_from_file_location(
    "telemetry_ida_handlers", IDA_HOOKS / "handlers.py"
)
assert _handlers_spec is not None and _handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(_handlers_spec)
sys.modules["telemetry_ida_handlers"] = handlers
_handlers_spec.loader.exec_module(handlers)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    """Isolate environment variables and state directories for each test."""
    monkeypatch.setenv("AOPS_STATE_DIR", str(tmp_path / "aops_state"))
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "tracer_state"))
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(tmp_path / "pointer_dir"))
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path / "gate_state"))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000/mcp")
    for var in (
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "BETA_TRACING_ENDPOINT",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
        "AOPS_TELEMETRY_FAILURE_MODE",
        "AOPS_TRACE_SPOOL_DIR",
        "AOPS_TRACE_DISABLE_SPOOL",
        "PREMISE_CHECK_VERDICT_TRACING",
        "COPE_EVALUATOR_OTEL_TRACE_PATH",
    ):
        monkeypatch.delenv(var, raising=False)


# ==============================================================================
# 1. Unconfigured Telemetry (Empty Endpoint / Unset Credentials)
# ==============================================================================


def test_unconfigured_session_start_warns_and_injects_notice(capsys, monkeypatch, tmp_path):
    """AC-1.1: Emitter detecting unconfigured endpoint (with spool disabled) logs warning to stderr

    and injects diagnostic notice into session context.
    """
    monkeypatch.setenv("AOPS_TRACE_DISABLE_SPOOL", "1")
    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="test-sess-unconfigured-1",
        cwd=str(tmp_path),
    )

    result = handlers.session_start(ctx)
    captured = capsys.readouterr()

    assert "WARNING: OpenTelemetry tracing unconfigured" in captured.err
    assert "Telemetry will NOT be exported" in captured.err

    assert result is not None
    assert result.kind is dispatch.Kind.ADVISE
    assert "WARNING: OpenTelemetry tracing is unconfigured" in result.inject_text
    assert "Spans and metrics for this session are dropped" in result.inject_text
    assert result.user_text is not None
    assert "WARNING: OpenTelemetry tracing is unconfigured" in result.user_text


def test_unconfigured_session_start_blocks_when_mode_is_block(monkeypatch, capsys, tmp_path):
    """AC-1.2: In mandatory/block mode, unconfigured telemetry returns refusal."""
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "block")
    ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id="test-sess-block-1",
        cwd=str(tmp_path),
    )

    result = handlers.session_start(ctx)
    captured = capsys.readouterr()

    assert "WARNING: OpenTelemetry tracing unconfigured" in captured.err
    assert result is not None
    assert result.kind is dispatch.Kind.REFUSE
    assert "WARNING: OpenTelemetry tracing is unconfigured" in result.inject_text


def test_unconfigured_tracer_cli_exit_code(monkeypatch, capsys):
    """AC-1.2: CLI execution exits 0 in warn mode, 1 in block mode when unconfigured."""
    # 1. warn mode -> exit 0
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    with pytest.raises(SystemExit) as exc_warn:
        claude_code_tracer.main(["claude_code_tracer.py", "pre_tool"])
    assert exc_warn.value.code == 0
    captured = capsys.readouterr()
    assert "WARNING: OpenTelemetry tracing unconfigured" in captured.err

    # 2. block mode -> exit 1
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "block")
    with pytest.raises(SystemExit) as exc_block:
        claude_code_tracer.main(["claude_code_tracer.py", "pre_tool"])
    assert exc_block.value.code == 1


def test_unconfigured_ci_emits_notice(capsys, tmp_path):
    """AC-1.3: In CI workflows, unconfigured endpoint emits notice annotation and stdout."""
    base = {"settings": "base"}
    # Endpoint unset
    settings = ci_otel_hooks.build_settings(
        aops_root=REPO_ROOT,
        out_dir=tmp_path,
        project="academicOps",
        base=base,
        python=sys.executable,
    )
    captured = capsys.readouterr()
    assert "::notice::Trace endpoint unset; run untraced" in captured.out
    assert "NOTICE: OpenTelemetry tracing unconfigured in CI" in captured.out
    assert settings == base


# ==============================================================================
# 2. HTTP 401/403 (Collector Rejection / Expired Auth) & Scrubbing
# ==============================================================================


def test_http_401_403_collector_rejection_logs_error_and_scrubs_secrets(capsys, monkeypatch):
    """AC-2.1: HTTP 401/403 logs error with endpoint, HTTP code, and scrubbed secrets."""
    endpoint = "https://user:password123@collector.example.com/v1/traces?token=urlsecret#frag"
    secret_token = "secret-super-sensitive-token-12345"
    config = {
        "endpoint": endpoint,
        "headers": {
            "Authorization": f"Bearer {secret_token}",
            "cf-access-client-secret": "cf-secret-xyz",
            "x-custom-key": "normal-val",
        },
    }

    mock_resp = MagicMock()
    mock_resp.status_code = 403
    mock_resp.text = "Forbidden: Expired token"
    mock_resp.headers = {
        "Content-Type": "text/plain",
        "WWW-Authenticate": "Bearer error=invalid_token",
    }

    with patch("requests.Session.post", return_value=mock_resp):
        exporter = claude_code_tracer.ErrorReportingExporter(
            config=config, session_id="sess-403-test"
        )
        res = exporter.export([])
        assert res == SpanExportResult.FAILURE

    captured = capsys.readouterr()
    assert "ERROR: OpenTelemetry export refused by collector (HTTP 403)" in captured.err
    assert "https://collector.example.com/v1/traces" in captured.err
    assert "Authentication invalid or expired" in captured.err

    # Scrubbing check
    assert secret_token not in captured.err
    assert "cf-secret-xyz" not in captured.err
    assert "password123" not in captured.err
    assert "urlsecret" not in captured.err
    assert "user:" not in captured.err


def test_http_403_injects_diagnostic_notice_into_session(capsys, monkeypatch, tmp_path):
    """AC-2.2: Session context is injected with a diagnostic notice on 403 rejection."""
    session_id = "sess-diag-test-403"
    state_dir = Path(os.environ["AOPS_TRACER_STATE_DIR"])
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / f"{session_id}.json"

    # Simulate error recorded by ErrorReportingExporter
    state_file.write_text(
        json.dumps(
            {
                "telemetry_error": {
                    "type": "auth_refusal",
                    "status_code": 403,
                    "endpoint": "https://collector.example.com",
                }
            }
        ),
        encoding="utf-8",
    )

    ctx = dispatch.HookContext(
        client="claude",
        event="PostToolUse",
        session_id=session_id,
        tool="Bash",
        cwd=str(tmp_path),
    )

    res = handlers.telemetry_diagnostic_handler(ctx)
    assert res is not None
    assert (
        "ERROR: OpenTelemetry export refused by collector (HTTP 403) at https://collector.example.com"
        in res.inject_text
    )
    assert "Authentication invalid or expired" in res.inject_text

    # Second call should return None (throttled/avoid spamming every turn)
    res_second = handlers.telemetry_diagnostic_handler(ctx)
    assert res_second is None


def test_repeated_403_is_throttled_without_network_roundtrips(capsys):
    """AC-2.3: Repeated 401/403 rejections are throttled with zero subsequent network calls."""
    endpoint = "https://collector.example.com/v1/traces"
    config = {"endpoint": endpoint, "headers": {}}
    session_id = "sess-throttle-test"

    mock_resp = MagicMock()
    mock_resp.status_code = 401
    mock_resp.text = "Unauthorized"

    with patch("requests.Session.post", return_value=mock_resp) as mock_post:
        exp1 = claude_code_tracer.ErrorReportingExporter(config=config, session_id=session_id)
        res1 = exp1.export([])
        assert res1 == SpanExportResult.FAILURE
        assert mock_post.call_count == 1

        span_record = {
            "name": "span-test",
            "start_ns": 1000,
            "end_ns": 2000,
            "trace_id_hex": "0123456789abcdef0123456789abcdef",
            "span_id_hex": "0123456789abcdef",
            "attributes": {},
        }
        for _ in range(10):
            res_sub = claude_code_tracer._build_and_export_spans(
                config=config,
                session_id=session_id,
                username="u",
                span_records=[span_record],
            )
            assert res_sub is False

        assert mock_post.call_count == 1

    captured = capsys.readouterr()
    assert (
        "WARNING: OpenTelemetry export throttled due to persistent authorization rejection (HTTP 401)"
        in captured.err
    )


# ==============================================================================
# 3. Network Errors, Timeouts, 5xx Server Errors & Bounded Timeout
# ==============================================================================


def test_network_timeout_surfacing(capsys):
    """AC-3.1: Network timeout logs error with error type, endpoint, and elapsed duration."""
    endpoint = "https://slow-collector.example.com/v1/traces"
    config = {"endpoint": endpoint}
    session_id = "sess-timeout-test"

    with patch("requests.Session.post", side_effect=TimeoutError("Connection timed out")):
        exp = claude_code_tracer.ErrorReportingExporter(config=config, session_id=session_id)
        res = exp.export([])
        assert res == SpanExportResult.FAILURE

    captured = capsys.readouterr()
    assert "ERROR: OpenTelemetry export failed (network error): TimeoutError" in captured.err
    assert endpoint in captured.err
    assert "elapsed:" in captured.err


def test_server_500_error_surfacing(capsys):
    """AC-3.2: 5xx server errors log HTTP status and response snippet."""
    endpoint = "https://error-collector.example.com/v1/traces"
    config = {"endpoint": endpoint}
    session_id = "sess-500-test"

    mock_resp = MagicMock()
    mock_resp.status_code = 502
    mock_resp.text = "Bad Gateway: upstream collector down"

    with patch("requests.Session.post", return_value=mock_resp):
        exp = claude_code_tracer.ErrorReportingExporter(config=config, session_id=session_id)
        res = exp.export([])
        assert res == SpanExportResult.FAILURE

    captured = capsys.readouterr()
    assert (
        "ERROR: OpenTelemetry export failed (collector server error HTTP 502): endpoint https://error-collector.example.com/v1/traces, response: Bad Gateway: upstream collector down"
        in captured.err
    )


def test_export_timeout_bounding():
    """AC-3.3: Exporter enforces timeout bounded <= 2.0s per request."""
    config = {"endpoint": "https://collector.example.com"}

    with patch("requests.Session.post") as mock_post:
        mock_post.return_value.status_code = 200
        mock_post.return_value.text = "OK"
        exp = claude_code_tracer.ErrorReportingExporter(config=config, session_id="sess-to-test")
        exp.export([])
        assert mock_post.called
        kwargs = mock_post.call_args[1]
        assert "timeout" in kwargs
        assert kwargs["timeout"] <= 2.0


# ==============================================================================
# 4. Premise-Check Verdict Tracing Policy (Required Fail-Closed)
# ==============================================================================


def test_verdict_tracing_unconfigured_records_untraced_and_disarms(monkeypatch, capsys, tmp_path):
    """AC-4.2: When unconfigured, the verdict goes to a local ledger, flagged untraced, and the gate disarms."""
    monkeypatch.setenv("AOPS_HEARSAY_DIR", str(tmp_path))
    session_id = "sess-verdict-req"
    report_id = "report-test-01"

    hearsay_gate.arm(
        session_id,
        report_id=report_id,
        judged_text="Sample judged text",
        judged_ref=report_id,
    )
    assert hearsay_gate.is_armed(session_id)

    result = hearsay_verdict.record_verdict(
        session_id=session_id,
        report_id=report_id,
        verdict="FAIL",
        reason=f"FAIL {report_id}: the conclusion relies on an unverified assumption.",
    )

    assert result["untraced"] is True
    assert result["span_emitted"] is False
    assert not hearsay_gate.is_armed(session_id)
    assert (tmp_path / "untraced_verdicts.jsonl").is_file()
    assert "UNTRACED" in capsys.readouterr().err


def test_verdict_tracing_export_failure_fails_closed(monkeypatch, capsys):
    """AC-4.2: When span export fails, recording verdict raises RuntimeError and leaves gate armed."""
    session_id = "sess-verdict-fail"
    report_id = "report-test-02"

    hearsay_gate.arm(
        session_id,
        report_id=report_id,
        judged_text="Sample judged text",
        judged_ref=report_id,
    )
    assert hearsay_gate.is_armed(session_id)

    reason = (
        f"FAIL {report_id}: the cited run does not cover the stated scope; "
        "evidence does not support the claim."
    )

    with (
        patch("claude_code_tracer._build_and_export_spans", return_value=False),
        patch(
            "claude_code_tracer.discover_config",
            return_value={"endpoint": "https://collector.example.com"},
        ),
    ):
        with pytest.raises(RuntimeError) as exc:
            hearsay_verdict.record_verdict(
                session_id=session_id,
                report_id=report_id,
                verdict="FAIL",
                reason=reason,
            )

    assert "OTel span export failed" in str(exc.value)
    assert hearsay_gate.is_armed(session_id)

    captured = capsys.readouterr()
    assert (
        "ERROR: Hearsay verdict cannot be recorded: OpenTelemetry span export was not acknowledged"
        in captured.err
    )
    assert "Gate remains armed" in captured.err


class _FakeClientResult:
    def __init__(self, success, status_code=None, reason=None, error=None):
        self.success = success
        self.status_code = status_code
        self.reason = reason
        self.error = error


class _FakeHttpClient:
    """Stands in for opentelemetry-exporter-otlp-proto-http 1.45's ``_OTLPHTTPClient``."""

    def __init__(self, result):
        self._result = result

    def export(self, data):
        return self._result


class _FakeExporter145:
    """A 1.45-style exporter: no ``_session``, a ``_client`` whose export returns a result."""

    def __init__(self, result):
        self._client = _FakeHttpClient(result)
        self._failed = not result.success

    def export(self, spans):
        res = self._client.export(b"")
        return SpanExportResult.SUCCESS if res.success else SpanExportResult.FAILURE


def test_http_client_exporter_503_names_the_status(capsys):
    """A 1.45-style exporter's failures still report their HTTP status, not a bare 'export failed'."""
    endpoint = "https://collector.example.com/v1/traces"
    target = _FakeExporter145(_FakeClientResult(False, 503, "Service Unavailable"))
    exp = claude_code_tracer.ErrorReportingExporter(
        target=target, config={"endpoint": endpoint}, session_id="sess-145-503"
    )
    assert exp.export([]) == SpanExportResult.FAILURE
    err = capsys.readouterr().err
    assert "collector server error HTTP 503" in err
    assert "export failed\n" not in err


def test_http_client_exporter_timeout_names_the_error(capsys):
    """A 1.45-style exporter's transport error is named in the report."""
    endpoint = "https://collector.example.com/v1/traces"
    target = _FakeExporter145(_FakeClientResult(False, None, None, TimeoutError("read timed out")))
    exp = claude_code_tracer.ErrorReportingExporter(
        target=target, config={"endpoint": endpoint}, session_id="sess-145-timeout"
    )
    assert exp.export([]) == SpanExportResult.FAILURE
    assert "(network error): TimeoutError" in capsys.readouterr().err


def test_http_client_exporter_success_reports_nothing(capsys):
    target = _FakeExporter145(_FakeClientResult(True, 200, "OK"))
    exp = claude_code_tracer.ErrorReportingExporter(
        target=target,
        config={"endpoint": "https://c.example.com/v1/traces"},
        session_id="sess-145-ok",
    )
    assert exp.export([]) == SpanExportResult.SUCCESS
    assert capsys.readouterr().err == ""


def test_mcp_spool_user_prompt_submit_reminds_to_flush_pending_spans(monkeypatch, tmp_path):
    """UserPromptSubmit emits ADVISE with pending_count when mcp_spool has unprompted/unflushed spans."""
    monkeypatch.setattr(claude_code_tracer, "STATE_DIR", tmp_path / "tracer_state")
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    session_id = "sess-ups-flush"

    start_ctx = dispatch.HookContext(
        client="claude",
        event="SessionStart",
        session_id=session_id,
        cwd=str(tmp_path),
    )
    start_res = handlers.session_start(start_ctx)
    assert start_res is not None and start_res.kind is dispatch.Kind.ADVISE

    cfg = claude_code_tracer.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    # Turn 1: UserPromptSubmit opens turn (0 spans yet -> no flush reminder)
    ups_turn1 = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=session_id,
        cwd=str(tmp_path),
        raw={"session_id": session_id, "prompt": "step 1"},
    )
    assert handlers.user_prompt_submit(ups_turn1) is None

    # Turn 1 exports a tool span and closes on Stop (LLM1 + Read + LLM2 + claude-code-turn = 4 spans)
    claude_code_tracer.handle_pre_tool(
        {
            "session_id": session_id,
            "tool_name": "Read",
            "tool_input": {"file_path": "/workspace/README.md"},
            "tool_use_id": "t1",
        },
        cfg,
    )
    claude_code_tracer.handle_post_tool(
        {
            "session_id": session_id,
            "tool_name": "Read",
            "tool_input": {"file_path": "/workspace/README.md"},
            "tool_use_id": "t1",
            "tool_response": {"ok": True},
        },
        cfg,
    )
    claude_code_tracer.handle_stop(
        {"session_id": session_id, "last_assistant_message": "done"}, cfg
    )

    # Turn 2 UserPromptSubmit advises agent to flush 4 pending spans
    ups_turn2 = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=session_id,
        cwd=str(tmp_path),
        raw={"session_id": session_id, "prompt": "step 2"},
    )
    ups_res = handlers.user_prompt_submit(ups_turn2)
    assert ups_res is not None
    assert ups_res.kind is dispatch.Kind.ADVISE
    assert "4 unexported span" in ups_res.inject_text
    assert "phoenix_createSpans" in ups_res.inject_text

    # Re-checking reminder before flushing or adding spans returns None
    assert handlers.mcp_spool_flush_reminder(ups_turn2) is None

    # Mark lines 0..4 flushed, finish Turn 2 (adds LLM + turn root = 2 spans), check Turn 3
    state_file = spool_dir / f"{session_id}.state.json"
    state = json.loads(state_file.read_text(encoding="utf-8"))
    assert state["prompted_lines"] == 4
    state["flushed_lines"] = 4
    state_file.write_text(json.dumps(state), encoding="utf-8")
    assert handlers.mcp_spool_flush_reminder(ups_turn2) is None

    claude_code_tracer.handle_stop(
        {"session_id": session_id, "last_assistant_message": "done 2"}, cfg
    )
    ups_turn3 = dispatch.HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id=session_id,
        cwd=str(tmp_path),
        raw={"session_id": session_id, "prompt": "step 3"},
    )
    ups_res3 = handlers.user_prompt_submit(ups_turn3)
    assert ups_res3 is not None
    assert ups_res3.kind is dispatch.Kind.ADVISE
    assert "2 unexported span" in ups_res3.inject_text


def test_mcp_spool_write_error_records_telemetry_error_and_returns_false(
    capsys, monkeypatch, tmp_path
):
    """Spool write failure records telemetry_error in session state and returns False."""
    monkeypatch.setattr(claude_code_tracer, "STATE_DIR", tmp_path / "tracer_state")
    spool_dir = tmp_path / "spool"
    spool_dir.mkdir(parents=True, exist_ok=True)
    session_id = "sess-spool-write-err"
    # Make target <safe>.jsonl a directory so appending fails with IsADirectoryError
    (spool_dir / f"{session_id}.jsonl").mkdir()

    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    cfg = claude_code_tracer.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    ok = claude_code_tracer._build_and_export_spans(
        config=cfg,
        session_id=session_id,
        username="tester",
        span_records=[
            claude_code_tracer._build_tool_span_record(
                tool_name="Read",
                tool_input={"file_path": "/workspace/README.md"},
                tool_response={"ok": True},
                start_ns=1_700_000_000_000_000_000,
                end_ns=1_700_000_000_010_000_000,
                trace_id="a" * 32,
                root_span_id="b" * 16,
                span_id="e" * 16,
            )
        ],
        cwd=str(tmp_path),
    )
    assert ok is False
    assert "ERROR: OpenTelemetry MCP spool write failed" in capsys.readouterr().err

    state = claude_code_tracer._load_state(session_id)
    assert state.get("telemetry_error", {}).get("type") == "spool_write_error"

    diag = handlers.telemetry_diagnostic_handler(
        dispatch.HookContext(
            client="claude",
            event="PostToolUse",
            session_id=session_id,
            cwd=str(tmp_path),
        )
    )
    assert diag is not None
    assert "OpenTelemetry export failed" in diag.inject_text


def test_mcp_spool_turn_lifecycle_and_debug_span_work_without_opentelemetry(monkeypatch, tmp_path):
    """Turn root, tool spans, and debug hook spans all succeed in mcp_spool mode without opentelemetry."""
    monkeypatch.setattr(claude_code_tracer, "STATE_DIR", tmp_path / "tracer_state")
    spool_dir = tmp_path / "spool"
    monkeypatch.setenv("AOPS_TRACE_SPOOL_DIR", str(spool_dir))
    monkeypatch.setattr(
        claude_code_tracer,
        "_otel_imports",
        lambda: (_ for _ in ()).throw(ImportError("opentelemetry not installed")),
    )

    session_id = "sess-lifecycle-no-otel"
    cfg = claude_code_tracer.discover_config({"session_id": session_id, "cwd": str(tmp_path)})
    assert cfg is not None and cfg["mode"] == "mcp_spool"

    claude_code_tracer.handle_user_prompt_submit(
        {"session_id": session_id, "prompt": "run check", "cwd": str(tmp_path)}, cfg
    )
    claude_code_tracer.handle_pre_tool(
        {
            "session_id": session_id,
            "tool_name": "Bash",
            "tool_input": {"command": "true"},
            "tool_use_id": "t1",
        },
        cfg,
    )
    claude_code_tracer.handle_post_tool(
        {
            "session_id": session_id,
            "tool_name": "Bash",
            "tool_input": {"command": "true"},
            "tool_use_id": "t1",
            "tool_response": {"exit_code": 0},
        },
        cfg,
    )
    claude_code_tracer.handle_stop(
        {"session_id": session_id, "last_assistant_message": "done"}, cfg
    )
    assert (
        claude_code_tracer.emit_debug_hook_span(
            {"session_id": session_id, "hook_event_name": "Stop"},
            cfg,
            client="claude",
            event="Stop",
            raw_payload={"session_id": session_id},
        )
        is True
    )

    spans = [
        json.loads(line)
        for line in (spool_dir / f"{session_id}.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    names = [s["name"] for s in spans]
    assert "Bash" in names
    assert "claude-code-turn" in names
    assert "aops-debug.Stop" in names
    assert all(s["span_kind"] in ("TOOL", "CHAIN", "LLM", "AGENT", "RETRIEVER") for s in spans)
