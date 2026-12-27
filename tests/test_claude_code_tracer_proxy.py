"""The OTLP HTTP span exporter honours the environment proxy when exporting real hook spans."""

from __future__ import annotations

import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import claude_code_tracer as cct

_ENV_VARS = (
    "HTTPS_PROXY",
    "https_proxy",
    "HTTP_PROXY",
    "http_proxy",
    "ALL_PROXY",
    "all_proxy",
    "NO_PROXY",
    "no_proxy",
    "REQUESTS_CA_BUNDLE",
    "CURL_CA_BUNDLE",
    "SSL_CERT_FILE",
    "OTEL_EXPORTER_OTLP_TRACES_CERTIFICATE",
    "OTEL_EXPORTER_OTLP_CERTIFICATE",
)


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for var in _ENV_VARS:
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def recording_server():
    """A local HTTP server that answers 200 and records each request line's target."""
    seen: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            seen.append(self.path)
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", seen
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.integration
def test_export_goes_through_env_proxy(monkeypatch, tmp_path, recording_server):
    proxy_url, seen = recording_server
    monkeypatch.setattr(cct, "STATE_DIR", tmp_path / "tracer")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("HTTP_PROXY", proxy_url)
    endpoint = "http://collector.example.invalid/v1/traces"
    config = {"endpoint": endpoint, "protocol": "http/protobuf", "project_name": "proxy-test"}
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("", encoding="utf-8")

    cct.handle_user_prompt_submit(
        {"session_id": "sess-proxy", "transcript_path": str(transcript), "prompt": "hi"},
        config,
    )
    cct.handle_stop(
        {
            "session_id": "sess-proxy",
            "transcript_path": str(transcript),
            "last_assistant_message": "hello",
        },
        config,
    )

    # A forward proxy receives the absolute URL of the real destination.
    assert endpoint in seen
