"""Secret scrubbing and 401/403 retry throttling in OpenTelemetry export error reporting."""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import claude_code_tracer as cct
import pytest


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("HOME", str(tmp_path))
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
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "http_proxy",
        "https_proxy",
        "ALL_PROXY",
        "all_proxy",
        "NO_PROXY",
        "no_proxy",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def rejecting_collector():
    """Local HTTP server that records POST requests and returns a configured rejection status."""
    state = {"status": 403, "body": b"Forbidden: Expired token"}
    requests_seen: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            requests_seen.append(self.path)
            self.send_response(state["status"])
            self.send_header("Content-Type", "text/plain")
            self.send_header("WWW-Authenticate", "Bearer error=invalid_token")
            self.send_header("Content-Length", str(len(state["body"])))
            self.end_headers()
            self.wfile.write(state["body"])

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    class Collector:
        def __init__(self) -> None:
            self.port = port
            self.requests = requests_seen

        def respond(self, status: int, body: str) -> None:
            state["status"] = status
            state["body"] = body.encode("utf-8")

    try:
        yield Collector()
    finally:
        server.shutdown()
        server.server_close()


def _run_turn(session_id: str, transcript: Path, config: dict, prompt: str) -> None:
    cct.handle_user_prompt_submit(
        {"session_id": session_id, "transcript_path": str(transcript), "prompt": prompt},
        config,
    )
    cct.handle_stop(
        {
            "session_id": session_id,
            "transcript_path": str(transcript),
            "last_assistant_message": "done",
        },
        config,
    )


def test_http_403_collector_rejection_logs_error_and_scrubs_secrets(
    capsys, tmp_path: Path, rejecting_collector
) -> None:
    """HTTP 403 logs endpoint and status while scrubbing auth headers and URL credentials."""
    rejecting_collector.respond(403, "Forbidden: Expired token")
    secret_token = "secret-super-sensitive-token-12345"
    port = rejecting_collector.port
    config = {
        "endpoint": f"http://user:password123@127.0.0.1:{port}/v1/traces?token=urlsecret#frag",
        "protocol": "http/protobuf",
        "project_name": "test",
        "headers": {
            "Authorization": f"Bearer {secret_token}",
            "cf-access-client-secret": "cf-secret-xyz",
            "x-custom-key": "normal-val",
        },
    }
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("", encoding="utf-8")

    _run_turn("sess-403-test", transcript, config, "trigger export")

    assert len(rejecting_collector.requests) == 1
    captured = capsys.readouterr()
    assert "ERROR: OpenTelemetry export refused by collector (HTTP 403)" in captured.err
    assert f"http://127.0.0.1:{port}/v1/traces" in captured.err
    assert "Authentication invalid or expired" in captured.err
    assert secret_token not in captured.err
    assert "cf-secret-xyz" not in captured.err
    assert "password123" not in captured.err
    assert "urlsecret" not in captured.err
    assert "user:" not in captured.err


def test_repeated_401_is_throttled_without_network_roundtrips(
    capsys, tmp_path: Path, rejecting_collector
) -> None:
    """Repeated 401 rejections are throttled with zero subsequent HTTP requests."""
    rejecting_collector.respond(401, "Unauthorized")
    config = {
        "endpoint": f"http://127.0.0.1:{rejecting_collector.port}/v1/traces",
        "protocol": "http/protobuf",
        "project_name": "test",
        "headers": {},
    }
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("", encoding="utf-8")

    _run_turn("sess-throttle-test", transcript, config, "turn 1")
    assert len(rejecting_collector.requests) == 1

    for i in range(2, 5):
        _run_turn("sess-throttle-test", transcript, config, f"turn {i}")

    assert len(rejecting_collector.requests) == 1
    captured = capsys.readouterr()
    assert (
        "WARNING: OpenTelemetry export throttled due to persistent authorization rejection (HTTP 401)"
        in captured.err
    )
