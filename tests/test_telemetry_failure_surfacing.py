"""Secret scrubbing and 401/403 retry throttling in OpenTelemetry export error reporting."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from opentelemetry.sdk.trace.export import SpanExportResult

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import claude_code_tracer


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    monkeypatch.setenv("AOPS_STATE_DIR", str(tmp_path / "aops_state"))
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "tracer_state"))
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(tmp_path / "pointer_dir"))
    for var in (
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "BETA_TRACING_ENDPOINT",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
        "AOPS_TELEMETRY_FAILURE_MODE",
    ):
        monkeypatch.delenv(var, raising=False)


def test_http_401_403_collector_rejection_logs_error_and_scrubs_secrets(capsys):
    """HTTP 401/403 logs endpoint and status while scrubbing auth headers and URL credentials."""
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
    assert secret_token not in captured.err
    assert "cf-secret-xyz" not in captured.err
    assert "password123" not in captured.err
    assert "urlsecret" not in captured.err
    assert "user:" not in captured.err


def test_repeated_403_is_throttled_without_network_roundtrips(capsys):
    """Repeated 401/403 rejections are throttled with zero subsequent network calls."""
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
