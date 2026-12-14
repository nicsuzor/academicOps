"""The Claude Code Stop wrapper forwards the hook payload to the claim-checking service.

Every case runs the shipped script as a subprocess, the way Claude Code runs a
command hook, against a mock HTTP server on a free local port. Nothing here
reaches a real service.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import tomllib
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
WRAPPER = REPO_ROOT / "plugins" / "crew" / "hooks" / "claude_stop.py"
POLICY = tomllib.loads((REPO_ROOT / "tests" / "policy.toml").read_text(encoding="utf-8"))["hearsay"]

PAYLOAD = {
    "hook_event_name": "Stop",
    "session_id": "s-stop-wrapper",
    "stop_hook_active": False,
    "last_assistant_message": "The build passed.",
}


class _Service:
    def __init__(self, status: int, body: str) -> None:
        self.status = status
        self.body = body
        self.requests: list[tuple[str, dict]] = []
        service = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                service.requests.append((self.path, json.loads(self.rfile.read(length))))
                self.send_response(service.status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(service.body.encode())

            def log_message(self, *args: object) -> None:
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def service() -> Iterator[_Service]:
    svc = _Service(200, "{}")
    yield svc
    svc.close()


def _run(hearsay_url: str | None) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if k != "HEARSAY_URL"}
    if hearsay_url is not None:
        env["HEARSAY_URL"] = hearsay_url
    return subprocess.run(
        [sys.executable, str(WRAPPER)],
        input=json.dumps(PAYLOAD),
        text=True,
        capture_output=True,
        timeout=30,
        env=env,
    )


def test_wrapper_stays_within_its_line_budget():
    lines = WRAPPER.read_text(encoding="utf-8").splitlines()
    assert len(lines) <= POLICY["stop_wrapper_max_lines"]


@pytest.mark.parametrize("hearsay_url", [None, "", "   "])
def test_unset_url_is_a_silent_no_op(service: _Service, hearsay_url: str | None):
    proc = _run(hearsay_url)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
    assert service.requests == []


@pytest.mark.parametrize("suffix", ["", "/"])
def test_forwards_the_payload_without_a_wait_field(service: _Service, suffix: str):
    proc = _run(service.url + suffix)
    assert proc.returncode == 0, proc.stderr
    assert len(service.requests) == 1
    path, body = service.requests[0]
    assert path == POLICY["stop_path"]
    assert body == {**PAYLOAD, "provider_override": POLICY["provider_override"]}
    assert "wait" not in body


@pytest.mark.parametrize(
    "decision",
    [
        {},
        {"decision": "block", "reason": "The reply states a build result with no source."},
    ],
)
def test_passes_the_services_decision_through(service: _Service, decision: dict):
    service.body = json.dumps(decision)
    proc = _run(service.url)
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == decision


def test_http_error_is_surfaced_not_swallowed(service: _Service):
    service.status = 503
    service.body = json.dumps({"decision": "block", "reason": "should not be relayed"})
    proc = _run(service.url)
    assert proc.returncode != 0
    assert "503" in proc.stderr
    assert proc.stdout == ""


def test_unreachable_service_is_surfaced_not_swallowed(service: _Service):
    url = service.url
    service.close()
    proc = _run(url)
    assert proc.returncode != 0
    assert proc.stderr.strip()
    assert proc.stdout == ""


def test_stop_wrapper_is_registered_for_claude_only():
    manifest = json.loads(
        (REPO_ROOT / "plugins" / "crew" / "manifest" / "hooks.json").read_text(encoding="utf-8")
    )

    def registrations(client: str) -> list[tuple[str, dict]]:
        return [
            (event, hook)
            for event, groups in manifest["clients"].get(client, {}).get("hooks", {}).items()
            for group in groups
            for hook in group["hooks"]
            if WRAPPER.name in json.dumps(hook)
        ]

    claude = registrations("claude")
    assert [event for event, _ in claude] == ["Stop"]
    assert claude[0][1]["type"] == "command"
    for client in manifest["clients"]:
        if client != "claude":
            assert registrations(client) == []
