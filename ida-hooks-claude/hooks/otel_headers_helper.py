#!/usr/bin/env python3
"""Emit dynamic OTLP HTTP headers JSON for Claude Code's otelHeadersHelper.

Stdlib-only helper invoked by Claude Code via ``settings["otelHeadersHelper"]``
(or a private ``0700`` wrapper script). Prints a flat JSON object mapping HTTP
header names to string values on stdout and always exits 0 so an unauthenticated
local collector without ``CF_ACCESS_*`` still receives project routing headers.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping

DEFAULT_PROJECT = "academicOps"

_SIGNAL_SUFFIXES = ("/v1/traces", "/v1/logs", "/v1/metrics")


def normalize_collector_base_endpoint(raw: str | None) -> str:
    """Strip trailing signal paths (/v1/traces, /v1/logs, /v1/metrics) and slashes."""
    if not raw:
        return ""
    endpoint = raw.strip().rstrip("/")
    for suffix in _SIGNAL_SUFFIXES:
        if endpoint.endswith(suffix):
            endpoint = endpoint[: -len(suffix)].rstrip("/")
            break
    return endpoint


def build_headers(env: Mapping[str, str] | None = None) -> dict[str, str]:
    """Build dynamic OTLP headers from runtime environment variables."""
    source = os.environ if env is None else env
    raw_project = (source.get("PHOENIX_PROJECT_NAME") or "").strip()
    project = raw_project if raw_project and raw_project.lower() != "default" else DEFAULT_PROJECT
    headers: dict[str, str] = {"openinference-project-name": project}

    client_id = (source.get("CF_ACCESS_CLIENT_ID") or "").strip()
    client_secret = (source.get("CF_ACCESS_CLIENT_SECRET") or "").strip()
    if client_id and client_secret:
        headers["CF-Access-Client-Id"] = client_id
        headers["CF-Access-Client-Secret"] = client_secret
    return headers


def _parse_resource_attributes(raw: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for item in raw.split(","):
        part = item.strip()
        if not part or "=" not in part:
            continue
        key, value = part.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key and value:
            attrs[key] = value
    return attrs


def build_claude_native_otel_env(
    endpoint: str,
    *,
    project: str = DEFAULT_PROJECT,
    surface: str = "",
    repo: str = "",
    task_id: str = "",
    base_env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return the full-text correlated native Claude Code OTel env profile."""
    base_url = normalize_collector_base_endpoint(endpoint)
    resolved_project = (
        project.strip()
        if project and project.strip() and project.strip().lower() != "default"
        else DEFAULT_PROJECT
    )

    env: dict[str, str] = {
        "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
        "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA": "1",
        "OTEL_TRACES_EXPORTER": "otlp",
        "OTEL_LOGS_EXPORTER": "otlp",
        "OTEL_METRICS_EXPORTER": "otlp",
        "OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf",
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
    if base_url:
        env["OTEL_EXPORTER_OTLP_ENDPOINT"] = base_url

    resource_attrs: dict[str, str] = {
        "openinference.project.name": resolved_project,
        "project.name": resolved_project,
    }
    if surface.strip():
        resource_attrs["aops.surface"] = surface.strip()
    if repo.strip():
        resource_attrs["aops.repo"] = repo.strip()
    if task_id.strip():
        resource_attrs["task.id"] = task_id.strip()

    if base_env:
        for key, value in base_env.items():
            val_str = str(value)
            if not val_str:
                continue
            if key == "OTEL_RESOURCE_ATTRIBUTES":
                resource_attrs.update(_parse_resource_attributes(val_str))
            elif key == "OTEL_EXPORTER_OTLP_ENDPOINT":
                normalized = normalize_collector_base_endpoint(val_str)
                if normalized:
                    env[key] = normalized
            else:
                env[key] = val_str

    env["OTEL_RESOURCE_ATTRIBUTES"] = ",".join(f"{k}={v}" for k, v in resource_attrs.items())
    return env


def main() -> int:
    print(json.dumps(build_headers(os.environ)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
