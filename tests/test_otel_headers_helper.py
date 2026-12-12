"""Behavioral tests for lib/hooks/otel_headers_helper.py and plugin build staging."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
HELPER = REPO_ROOT / "lib" / "hooks" / "otel_headers_helper.py"


def _run_helper(env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HELPER)],
        env={"PATH": os.environ["PATH"], **env},
        capture_output=True,
        text=True,
        check=False,
    )


def test_otel_headers_helper_source_is_executable():
    """Source helper must be directly executable as a standalone otelHeadersHelper command."""
    assert os.access(HELPER, os.X_OK), f"{HELPER} must have executable permission (100755)"
    proc = subprocess.run(
        [str(HELPER)],
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {"openinference-project-name": "academicOps"}


def test_script_emits_default_project_header_when_cf_access_unset():
    proc = _run_helper({})

    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {"openinference-project-name": "academicOps"}


def test_script_uses_phoenix_project_name_env():
    proc = _run_helper({"PHOENIX_PROJECT_NAME": "custom-project"})

    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {"openinference-project-name": "custom-project"}


@pytest.mark.parametrize(
    "env",
    [
        {"CF_ACCESS_CLIENT_ID": "id-only"},
        {"CF_ACCESS_CLIENT_SECRET": "secret-only"},
        {"CF_ACCESS_CLIENT_ID": "   ", "CF_ACCESS_CLIENT_SECRET": "secret"},
        {"CF_ACCESS_CLIENT_ID": "id", "CF_ACCESS_CLIENT_SECRET": ""},
    ],
)
def test_script_omits_both_cf_access_headers_unless_both_non_blank(env: dict[str, str]):
    proc = _run_helper(env)

    assert proc.returncode == 0, proc.stderr
    parsed = json.loads(proc.stdout)
    assert parsed == {"openinference-project-name": "academicOps"}
    assert "CF-Access-Client-Id" not in parsed
    assert "CF-Access-Client-Secret" not in parsed


def test_script_emits_cf_access_and_project_headers_when_both_set():
    proc = _run_helper(
        {
            "CF_ACCESS_CLIENT_ID": "client-id-123",
            "CF_ACCESS_CLIENT_SECRET": "client-secret-456",
            "PHOENIX_PROJECT_NAME": "research-proj",
        }
    )

    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {
        "openinference-project-name": "research-proj",
        "CF-Access-Client-Id": "client-id-123",
        "CF-Access-Client-Secret": "client-secret-456",
    }


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("https://otel-collector.example.com/v1/traces", "https://otel-collector.example.com"),
        ("https://otel-collector.example.com/v1/traces/", "https://otel-collector.example.com"),
        ("https://otel-collector.example.com/v1/logs", "https://otel-collector.example.com"),
        ("https://otel-collector.example.com/v1/metrics", "https://otel-collector.example.com"),
        ("https://gateway.example.com/otel/v1/traces", "https://gateway.example.com/otel"),
        ("https://gateway.example.com/otel/v1/logs/", "https://gateway.example.com/otel"),
        ("https://otel-collector.example.com/", "https://otel-collector.example.com"),
        ("https://otel-collector.example.com", "https://otel-collector.example.com"),
        ("   ", ""),
    ],
)
def test_normalize_collector_base_endpoint(raw: str, expected: str):
    from lib.hooks.otel_headers_helper import normalize_collector_base_endpoint

    assert normalize_collector_base_endpoint(raw) == expected


def test_build_claude_native_otel_env_sets_full_profile_and_normalizes_endpoint():
    from lib.hooks.otel_headers_helper import build_claude_native_otel_env

    env = build_claude_native_otel_env("https://otel-collector.example.com/v1/traces")

    expected_keys = {
        "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
        "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA": "1",
        "OTEL_TRACES_EXPORTER": "otlp",
        "OTEL_LOGS_EXPORTER": "otlp",
        "OTEL_METRICS_EXPORTER": "otlp",
        "OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf",
        "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.example.com",
        "OTEL_LOG_USER_PROMPTS": "1",
        "OTEL_LOG_ASSISTANT_RESPONSES": "1",
        "OTEL_LOG_TOOL_DETAILS": "1",
        "OTEL_LOG_TOOL_CONTENT": "1",
        "OTEL_LOG_RAW_API_BODIES": "1",
        "OTEL_LOG_MANAGED_SETTINGS": "1",
        "CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH": "524288",
        "OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT": "524288",
        "CLAUDE_CODE_PROPAGATE_TRACEPARENT": "1",
        "OTEL_RESOURCE_INCLUDE_HOST": "1",
        "OTEL_METRICS_INCLUDE_SESSION_ID": "true",
        "OTEL_METRICS_INCLUDE_VERSION": "true",
        "OTEL_METRICS_INCLUDE_ACCOUNT_UUID": "true",
        "OTEL_METRICS_INCLUDE_ENTRYPOINT": "true",
        "OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES": "true",
        "OTEL_METRICS_INCLUDE_REPOSITORY": "true",
        "OTEL_TRACES_EXPORT_INTERVAL": "5000",
        "OTEL_LOGS_EXPORT_INTERVAL": "5000",
        "OTEL_METRIC_EXPORT_INTERVAL": "60000",
        "CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS": "5000",
        "CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS": "2000",
    }
    for key, val in expected_keys.items():
        assert env[key] == val

    attrs = dict(item.split("=", 1) for item in env["OTEL_RESOURCE_ATTRIBUTES"].split(","))
    assert attrs == {
        "openinference.project.name": "academicOps",
        "project.name": "academicOps",
    }
    assert "OTEL_SERVICE_NAME" not in env
    assert "OTEL_EXPORTER_OTLP_HEADERS" not in env


def test_build_claude_native_otel_env_includes_non_empty_correlation_attrs():
    from lib.hooks.otel_headers_helper import build_claude_native_otel_env

    env = build_claude_native_otel_env(
        "https://gateway.example.com/otel/v1/traces",
        project="customProj",
        surface="github-actions",
        repo="example/repo",
        task_id="task-999",
    )

    assert env["OTEL_EXPORTER_OTLP_ENDPOINT"] == "https://gateway.example.com/otel"
    attrs = dict(item.split("=", 1) for item in env["OTEL_RESOURCE_ATTRIBUTES"].split(","))
    assert attrs == {
        "openinference.project.name": "customProj",
        "project.name": "customProj",
        "aops.surface": "github-actions",
        "aops.repo": "example/repo",
        "task.id": "task-999",
    }


def test_build_claude_native_otel_env_honors_base_env_overrides_and_merges_attrs():
    from lib.hooks.otel_headers_helper import build_claude_native_otel_env

    env = build_claude_native_otel_env(
        "https://otel-collector.example.com/v1/traces",
        surface="ci",
        base_env={
            "OTEL_LOG_RAW_API_BODIES": "0",
            "OTEL_RESOURCE_ATTRIBUTES": "aops.surface=override-ci,deployment.env=prod",
            "EXTRA_ENV": "preserved",
        },
    )

    assert env["OTEL_LOG_RAW_API_BODIES"] == "0"
    assert env["EXTRA_ENV"] == "preserved"
    raw_items = env["OTEL_RESOURCE_ATTRIBUTES"].split(",")
    keys = [item.split("=", 1)[0] for item in raw_items]
    assert len(keys) == len(set(keys))
    attrs = dict(item.split("=", 1) for item in raw_items)
    assert attrs == {
        "openinference.project.name": "academicOps",
        "project.name": "academicOps",
        "aops.surface": "override-ci",
        "deployment.env": "prod",
    }


def test_build_injects_otel_headers_helper_into_crew_hooks(tmp_path: Path):
    from build.build import build_all

    dist_root = tmp_path / "dist"
    build_all(
        REPO_ROOT,
        dist_root,
        marketplace_path=REPO_ROOT / "build" / "marketplace.toml",
        clients=("claude",),
        plugins=["crew"],
        version="0.0.0.dev0",
    )

    staged = dist_root / "crew-claude" / "hooks" / "otel_headers_helper.py"
    assert staged.is_file()
    assert staged.read_bytes() == HELPER.read_bytes()
