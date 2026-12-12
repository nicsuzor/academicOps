#!/usr/bin/env python3
"""Trace a claude-code-action run to Phoenix with native OTel and the shared tracer.

Writes a Claude Code settings file for claude-code-action's ``settings`` input.
When tracing is configured, the settings enable full-text correlated native
Claude Code OTel via ``settings["env"]`` and ``settings["otelHeadersHelper"]``,
and register ``lib/hooks/claude_code_tracer.py`` as the hooks for every traced
event (and nothing else from any plugin, so a CI agent is traced without
inheriting plugin gates).

Configuration comes from the same variables every other surface uses
(``GENAI_ENGINE_TRACE_ENDPOINT`` or ``OTEL_EXPORTER_OTLP_ENDPOINT``,
``GENAI_ENGINE_TRACE_PROTOCOL`` / ``OTEL_EXPORTER_OTLP_PROTOCOL``, and the
Cloudflare Access pair ``CF_ACCESS_CLIENT_ID`` / ``CF_ACCESS_CLIENT_SECRET``).
Without an endpoint and both halves of the Access pair the settings carry no
hooks or helper and the run is untraced. Tracing never fails the run: setup
problems degrade to no hooks with a ``::warning::``, and the hook wrapper
always exits 0.

The Access token never enters settings.json, which claude-code-action logs on
a second invocation in the same job. It lives in ``hook.sh`` and
``otel-headers.sh`` (both mode 0700), which export the configuration and run
private copies of the tracer and ``otel_headers_helper.py``, so a branch
checkout during the run can't change them. Note that mode 0700 does not stop a
same-user agent from reading CF_ACCESS_CLIENT_SECRET in those scripts, as the
agent runs as the same OS user. When the collector is unreachable, each tool
call hook incurs a ~4s latency cost from OTel export timeouts.

Usage (stdlib only, so any runner python3 can run it):

    python3 scripts/ci_otel_hooks.py --aops-root <academicOps checkout> \\
        --out-dir "$RUNNER_TEMP/aops-otel" [--project NAME] \\
        [--base-settings FILE] [--python PY]

Writes ``settings=<path>`` to ``$GITHUB_OUTPUT``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType
from typing import Any

TRACER_RELPATH = Path("lib") / "hooks" / "claude_code_tracer.py"
HEADERS_HELPER_RELPATH = Path("lib") / "hooks" / "otel_headers_helper.py"
DEFAULT_PROJECT = "academicOps"

# Versions locked in uv.lock; the tracer needs nothing else.
TRACER_DEPS = (
    "opentelemetry-sdk==1.44.0",
    "opentelemetry-exporter-otlp-proto-http==1.44.0",
    "requests==2.32.5",
)

# Claude Code hook event -> claude_code_tracer.py event argument.
TRACED_EVENTS = {
    "UserPromptSubmit": "user_prompt_submit",
    "PreToolUse": "pre_tool",
    "PostToolUse": "post_tool",
    "PostToolUseFailure": "post_tool_failure",
    "Stop": "stop",
}
TOOL_EVENTS = {"PreToolUse", "PostToolUse", "PostToolUseFailure"}

CONFIG_ENV = (
    "GENAI_ENGINE_TRACE_ENDPOINT",
    "GENAI_ENGINE_TRACE_PROTOCOL",
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "OTEL_EXPORTER_OTLP_PROTOCOL",
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
    "CF_ACCESS_CLIENT_ID",
    "CF_ACCESS_CLIENT_SECRET",
)
# Native OTel & deduplication flags propagated from settings["env"] into hook.sh so
# Claude Code's OTEL_* subprocess stripping does not hide them from the hook tracer.
HOOK_NATIVE_ENV = (
    "OTEL_EXPORTER_OTLP_PROTOCOL",
    "OTEL_TRACES_EXPORTER",
    "CLAUDE_CODE_ENABLE_TELEMETRY",
    "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA",
    "ENABLE_ENHANCED_TELEMETRY_BETA",
    "ENABLE_BETA_TRACING_DETAILED",
    "BETA_TRACING_ENDPOINT",
    "AOPS_HOOK_EMIT_LLM_SPANS",
    "AOPS_TELEMETRY_FAILURE_MODE",
)
# Captured at setup so spans carry the run's identity even if the agent's
# environment drops them.
RUN_ENV = (
    "GITHUB_ACTIONS",
    "GITHUB_REPOSITORY",
    "GITHUB_RUN_ID",
    "GITHUB_RUN_ATTEMPT",
    "GITHUB_WORKFLOW",
    "GITHUB_JOB",
    "GITHUB_EVENT_NAME",
    "GITHUB_REF",
    "GITHUB_SHA",
    "GITHUB_SERVER_URL",
)
NATIVE_ENV_OVERRIDES = (
    "CLAUDE_CODE_ENABLE_TELEMETRY",
    "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA",
    "OTEL_TRACES_EXPORTER",
    "OTEL_LOGS_EXPORTER",
    "OTEL_METRICS_EXPORTER",
    "OTEL_EXPORTER_OTLP_PROTOCOL",
    "OTEL_RESOURCE_ATTRIBUTES",
    "OTEL_LOG_USER_PROMPTS",
    "OTEL_LOG_ASSISTANT_RESPONSES",
    "OTEL_LOG_TOOL_DETAILS",
    "OTEL_LOG_TOOL_CONTENT",
    "OTEL_LOG_RAW_API_BODIES",
    "OTEL_LOG_MANAGED_SETTINGS",
    "CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH",
    "OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT",
    "CLAUDE_CODE_PROPAGATE_TRACEPARENT",
    "OTEL_RESOURCE_INCLUDE_HOST",
    "OTEL_METRICS_INCLUDE_SESSION_ID",
    "OTEL_METRICS_INCLUDE_VERSION",
    "OTEL_METRICS_INCLUDE_ACCOUNT_UUID",
    "OTEL_METRICS_INCLUDE_ENTRYPOINT",
    "OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES",
    "OTEL_METRICS_INCLUDE_REPOSITORY",
    "OTEL_TRACES_EXPORT_INTERVAL",
    "OTEL_LOGS_EXPORT_INTERVAL",
    "OTEL_METRIC_EXPORT_INTERVAL",
    "CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS",
    "CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS",
)


def _load_base(path: str | None) -> dict[str, Any]:
    if not path:
        return {}
    try:
        loaded = json.loads(Path(path).read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, dict) else {}
    except (OSError, ValueError) as exc:
        print(
            f"::warning::Failed to load base settings from {path} ({exc}); ignoring base settings."
        )
        return {}


def _load_headers_helper(helper_path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("otel_headers_helper", helper_path)
    if spec is None or spec.loader is None:
        raise OSError(f"Cannot load helper module from {helper_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tracer_python(out_dir: Path, python: str | None) -> str:
    """The interpreter the hooks run the tracer with; builds a venv unless given one."""
    if python:
        return python
    venv = out_dir / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    venv_python = venv / "bin" / "python"
    subprocess.run(
        [
            str(venv_python),
            "-m",
            "pip",
            "install",
            "--quiet",
            "--disable-pip-version-check",
            *TRACER_DEPS,
        ],
        check=True,
    )
    return str(venv_python)


def _hook_script(
    python: str,
    tracer: Path,
    project: str,
    native_env: Mapping[str, str] | None = None,
) -> str:
    lines = [
        "#!/bin/sh",
        "# Generated by scripts/ci_otel_hooks.py. Runs the shared tracer for one hook event.",
    ]
    exports = {var: os.environ.get(var, "") for var in (*CONFIG_ENV, *RUN_ENV)}
    for var in HOOK_NATIVE_ENV:
        value = (str(native_env.get(var, "")).strip() if native_env else "") or os.environ.get(
            var, ""
        ).strip()
        if value:
            exports[var] = value
    exports["PHOENIX_PROJECT_NAME"] = project
    for var, value in exports.items():
        if value:
            lines.append(f"export {var}={shlex.quote(value)}")
    lines.append('MARKER="${0%/*}/tracer_error"')
    lines.append(
        'TMP_OUT=$(mktemp "${TMPDIR:-/tmp}/otel_out.XXXXXX" 2>/dev/null || echo "${0%/*}/.tracer_out.$$")'
    )
    lines.append(
        'TMP_ERR=$(mktemp "${TMPDIR:-/tmp}/otel_err.XXXXXX" 2>/dev/null || echo "${0%/*}/.tracer_err.$$")'
    )
    lines.append(
        f'{shlex.quote(python)} {shlex.quote(str(tracer))} "$1" > "$TMP_OUT" 2> "$TMP_ERR"'
    )
    lines.append("STATUS=$?")
    lines.append("if [ $STATUS -ne 0 ]; then")
    lines.append('    echo "Tracer failed for event \'$1\' (exit status $STATUS):" >> "$MARKER"')
    lines.append('    cat "$TMP_ERR" >> "$MARKER"')
    lines.append('    cat "$TMP_OUT" >> "$MARKER"')
    lines.append(
        'elif grep -qE "export refused \\(HTTP 40[13]\\)|refused by collector" "$TMP_ERR" "$TMP_OUT" 2>/dev/null; then'
    )
    lines.append('    echo "::error::OTel export refused by collector (HTTP 401/403)"')
    lines.append('    echo "Tracer export refused (HTTP 401/403) for event \'$1\':" >> "$MARKER"')
    lines.append('    cat "$TMP_ERR" >> "$MARKER"')
    lines.append('    cat "$TMP_OUT" >> "$MARKER"')
    lines.append(
        'elif grep -qE "OpenTelemetry export failed|OTel span export failed|timed out|unreachable" "$TMP_ERR" "$TMP_OUT" 2>/dev/null; then'
    )
    lines.append('    echo "::warning::OTel export failed (network error or timeout)"')
    lines.append('    echo "Tracer export failed for event \'$1\':" >> "$MARKER"')
    lines.append('    cat "$TMP_ERR" >> "$MARKER"')
    lines.append('    cat "$TMP_OUT" >> "$MARKER"')
    lines.append("fi")
    lines.append('cat "$TMP_OUT"')
    lines.append('cat "$TMP_ERR" >&2')
    lines.append('rm -f "$TMP_OUT" "$TMP_ERR"')
    lines.append("exit 0")
    return "\n".join(lines) + "\n"


def _headers_script(python: str, helper: Path, project: str) -> str:
    lines = [
        "#!/bin/sh",
        "# Generated by scripts/ci_otel_hooks.py. Emits OTLP auth and project headers JSON.",
    ]
    for var in ("CF_ACCESS_CLIENT_ID", "CF_ACCESS_CLIENT_SECRET"):
        value = os.environ.get(var, "")
        if value:
            lines.append(f"export {var}={shlex.quote(value)}")
    lines.append(f"export PHOENIX_PROJECT_NAME={shlex.quote(project)}")
    lines.append(f"exec {shlex.quote(python)} {shlex.quote(str(helper))}")
    return "\n".join(lines) + "\n"


def _hooks(hook_sh: Path) -> dict[str, list[dict[str, Any]]]:
    hooks: dict[str, list[dict[str, Any]]] = {}
    for event, tracer_event in TRACED_EVENTS.items():
        entry: dict[str, Any] = {
            "hooks": [{"type": "command", "command": f"{shlex.quote(str(hook_sh))} {tracer_event}"}]
        }
        if event in TOOL_EVENTS:
            entry["matcher"] = "*"
        hooks[event] = [entry]
    return hooks


def _collect_base_env(base: dict[str, Any]) -> dict[str, str]:
    merged: dict[str, str] = {}
    for var in NATIVE_ENV_OVERRIDES:
        value = os.environ.get(var, "").strip()
        if value:
            merged[var] = value

    raw_base_env = base.get("env")
    if isinstance(raw_base_env, dict):
        for key, value in raw_base_env.items():
            val_str = str(value)
            if val_str != "":
                merged[str(key)] = val_str
    return merged


def build_settings(
    aops_root: Path, out_dir: Path, project: str, base: dict[str, Any], python: str | None
) -> dict[str, Any]:
    endpoint = (
        os.environ.get("GENAI_ENGINE_TRACE_ENDPOINT", "").strip()
        or os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip()
    )
    if not endpoint:
        print(
            "::notice::Trace endpoint unset; run untraced "
            "(GENAI_ENGINE_TRACE_ENDPOINT / OTEL_EXPORTER_OTLP_ENDPOINT is not set)."
        )
        print(
            "NOTICE: OpenTelemetry tracing unconfigured in CI "
            "(GENAI_ENGINE_TRACE_ENDPOINT / OTEL_EXPORTER_OTLP_ENDPOINT unset). Run is untraced."
        )
        return base
    missing = [
        var
        for var in ("CF_ACCESS_CLIENT_ID", "CF_ACCESS_CLIENT_SECRET")
        if not os.environ.get(var, "").strip()
    ]
    if missing:
        # A fork PR or a caller that doesn't pass the secrets: the collector would
        # refuse every export, after making each tool call wait for it.
        names = " and ".join(missing)
        print(f"::notice::Cloudflare Access pair incomplete; run untraced ({names} not set).")
        print(f"NOTICE: OpenTelemetry tracing unconfigured in CI ({names} unset). Run is untraced.")
        return base

    tracer_src = aops_root / TRACER_RELPATH
    if not tracer_src.is_file():
        print(f"::warning::OTel tracer not found at {tracer_src}; this agent run is not traced.")
        return base

    helper_src = aops_root / HEADERS_HELPER_RELPATH
    if not helper_src.is_file():
        print(
            f"::warning::OTel headers helper not found at {helper_src}; this agent run is not traced."
        )
        return base

    try:
        helper_mod = _load_headers_helper(helper_src)
        tracer = out_dir / tracer_src.name
        shutil.copyfile(tracer_src, tracer)
        helper = out_dir / helper_src.name
        shutil.copyfile(helper_src, helper)
        tracer_python = _tracer_python(out_dir, python)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"::warning::OTel tracer setup failed ({exc}); this agent run is not traced.")
        return base

    surface = os.environ.get("AOPS_SURFACE", "").strip() or (
        "github-actions" if os.environ.get("GITHUB_ACTIONS") else ""
    )
    repo = (
        os.environ.get("AOPS_REPO", "").strip() or os.environ.get("GITHUB_REPOSITORY", "").strip()
    )
    task_id = (
        os.environ.get("AOPS_TASK_ID", "").strip()
        or os.environ.get("GENAI_ENGINE_TASK_ID", "").strip()
    )

    native_env = helper_mod.build_claude_native_otel_env(
        endpoint,
        project=project,
        surface=surface,
        repo=repo,
        task_id=task_id,
        base_env=_collect_base_env(base),
    )

    hook_sh = out_dir / "hook.sh"
    hook_sh.write_text(
        _hook_script(tracer_python, tracer, project, native_env=native_env),
        encoding="utf-8",
    )
    hook_sh.chmod(0o700)

    headers_sh = out_dir / "otel-headers.sh"
    headers_sh.write_text(_headers_script(tracer_python, helper, project), encoding="utf-8")
    headers_sh.chmod(0o700)

    settings = dict(base)
    settings["env"] = native_env
    settings["otelHeadersHelper"] = str(headers_sh)

    hooks = dict(settings.get("hooks", {}))
    for event, entries in _hooks(hook_sh).items():
        hooks[event] = [*hooks.get(event, []), *entries]
    settings["hooks"] = hooks
    print(f"OTel tracing enabled: project {project}, hooks {', '.join(TRACED_EVENTS)}.")
    return settings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write claude-code-action settings that trace the run to Phoenix."
    )
    parser.add_argument(
        "--aops-root", required=True, type=Path, help="academicOps checkout holding the tracer"
    )
    parser.add_argument(
        "--out-dir", required=True, type=Path, help="Where settings.json and wrappers are written"
    )
    parser.add_argument(
        "--project",
        default=os.environ.get("AOPS_OTEL_PROJECT") or DEFAULT_PROJECT,
        help=f"Phoenix project (default: $AOPS_OTEL_PROJECT or {DEFAULT_PROJECT})",
    )
    parser.add_argument("--base-settings", help="Settings JSON to extend rather than replace")
    parser.add_argument(
        "--python", help="Interpreter with the tracer's dependencies; default builds a venv"
    )
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    settings = build_settings(
        args.aops_root.resolve(),
        args.out_dir.resolve(),
        args.project,
        _load_base(args.base_settings),
        args.python,
    )
    settings_path = args.out_dir.resolve() / "settings.json"
    settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    if gh_output := os.environ.get("GITHUB_OUTPUT"):
        with open(gh_output, "a", encoding="utf-8") as f:
            f.write(f"settings={settings_path}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
