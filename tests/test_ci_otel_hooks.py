"""scripts/ci_otel_hooks.py: Claude Code settings that trace a GitHub Actions agent run to Phoenix."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "ci_otel_hooks.py"
TRACER = REPO_ROOT / "lib" / "hooks" / "claude_code_tracer.py"

_CONFIGURED = {
    "GENAI_ENGINE_TRACE_ENDPOINT": "https://otel.example.test/v1/traces",
    "CF_ACCESS_CLIENT_ID": "abc.access",
    "CF_ACCESS_CLIENT_SECRET": "s3cr3t'x",
    "GENAI_ENGINE_TRACE_PROTOCOL": "http/protobuf",
    "GITHUB_ACTIONS": "true",
    "GITHUB_REPOSITORY": "nicsuzor/academicOps",
    "GITHUB_RUN_ID": "42",
}

_EVENTS = {
    "UserPromptSubmit": "user_prompt_submit",
    "PreToolUse": "pre_tool",
    "PostToolUse": "post_tool",
    "PostToolUseFailure": "post_tool_failure",
    "Stop": "stop",
}


def _run(tmp_path: Path, env: dict[str, str], *extra: str) -> subprocess.CompletedProcess:
    gh_output = tmp_path / "gh_output"
    base_env = {"PATH": os.environ["PATH"], "GITHUB_OUTPUT": str(gh_output)}
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--aops-root",
            str(REPO_ROOT),
            "--out-dir",
            str(tmp_path / "otel"),
            "--python",
            sys.executable,
            *extra,
        ],
        env={**base_env, **env},
        capture_output=True,
        text=True,
        check=False,
    )


def _settings(tmp_path: Path) -> dict:
    return json.loads((tmp_path / "otel" / "settings.json").read_text())


def _gh_output(tmp_path: Path) -> str:
    return (tmp_path / "gh_output").read_text()


def test_unconfigured_writes_empty_settings_and_succeeds(tmp_path):
    proc = _run(tmp_path, {})

    assert proc.returncode == 0, proc.stderr
    assert _settings(tmp_path) == {}
    assert f"settings={tmp_path / 'otel' / 'settings.json'}" in _gh_output(tmp_path)
    assert "::notice::" in proc.stdout
    assert not (tmp_path / "otel" / "hook.sh").exists()


def test_unconfigured_keeps_base_settings(tmp_path):
    base = tmp_path / "base.json"
    base.write_text(json.dumps({"env": {"CLAUDE_CODE_ENABLE_TELEMETRY": "1"}}))

    proc = _run(tmp_path, {}, "--base-settings", str(base))

    assert proc.returncode == 0, proc.stderr
    assert _settings(tmp_path) == {"env": {"CLAUDE_CODE_ENABLE_TELEMETRY": "1"}}


def test_missing_base_settings_file_warns_and_passes_base_unchanged(tmp_path):
    missing = tmp_path / "nonexistent.json"
    proc = _run(tmp_path, {}, "--base-settings", str(missing))

    assert proc.returncode == 0, proc.stderr
    assert "::warning::" in proc.stdout
    assert "Traceback" not in proc.stderr
    assert _settings(tmp_path) == {}


def test_invalid_json_base_settings_file_warns_and_passes_base_unchanged(tmp_path):
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{not valid json")
    proc = _run(tmp_path, {}, "--base-settings", str(invalid))

    assert proc.returncode == 0, proc.stderr
    assert "::warning::" in proc.stdout
    assert "Traceback" not in proc.stderr
    assert _settings(tmp_path) == {}


def test_configured_settings_never_contain_the_api_key(tmp_path):
    _run(tmp_path, _CONFIGURED)

    text = (tmp_path / "otel" / "settings.json").read_text()
    assert "s3cr3t" not in text
    assert "abc.access" not in text
    assert "CF_ACCESS_CLIENT" not in text


def test_hook_wrapper_is_private_and_runs_a_copy_of_the_tracer(tmp_path):
    _run(tmp_path, _CONFIGURED)

    out = tmp_path / "otel"
    hook_sh = out / "hook.sh"
    mode = stat.S_IMODE(hook_sh.stat().st_mode)
    assert mode == 0o700
    copied = out / "claude_code_tracer.py"
    assert copied.read_bytes() == TRACER.read_bytes()
    assert str(copied) in hook_sh.read_text()


def test_hook_wrapper_exports_config_and_run_identity(tmp_path):
    _run(tmp_path, _CONFIGURED, "--project", "gh-test")
    hook_sh = tmp_path / "otel" / "hook.sh"

    probe = tmp_path / "probe.py"
    probe.write_text(
        "import json, os, sys\n"
        "keys = ['GENAI_ENGINE_TRACE_ENDPOINT', 'CF_ACCESS_CLIENT_ID', 'CF_ACCESS_CLIENT_SECRET',"
        " 'GENAI_ENGINE_TRACE_PROTOCOL',"
        " 'PHOENIX_PROJECT_NAME', 'GITHUB_ACTIONS', 'GITHUB_REPOSITORY', 'GITHUB_RUN_ID']\n"
        "print(json.dumps({'argv': sys.argv[1:], 'stdin': sys.stdin.read(),"
        " 'env': {k: os.environ.get(k) for k in keys}}))\n"
    )
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(probe.read_text())

    proc = subprocess.run(
        [str(hook_sh), "stop"],
        input='{"session_id": "x"}',
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, proc.stderr
    seen = json.loads(proc.stdout)
    assert seen["argv"] == ["stop"]
    assert seen["stdin"] == '{"session_id": "x"}'
    assert seen["env"] == {
        "GENAI_ENGINE_TRACE_ENDPOINT": _CONFIGURED["GENAI_ENGINE_TRACE_ENDPOINT"],
        "CF_ACCESS_CLIENT_ID": _CONFIGURED["CF_ACCESS_CLIENT_ID"],
        "CF_ACCESS_CLIENT_SECRET": _CONFIGURED["CF_ACCESS_CLIENT_SECRET"],
        "GENAI_ENGINE_TRACE_PROTOCOL": "http/protobuf",
        "PHOENIX_PROJECT_NAME": "gh-test",
        "GITHUB_ACTIONS": "true",
        "GITHUB_REPOSITORY": "nicsuzor/academicOps",
        "GITHUB_RUN_ID": "42",
    }


def test_hook_wrapper_never_fails_the_agent(tmp_path):
    _run(tmp_path, _CONFIGURED)
    (tmp_path / "otel" / "claude_code_tracer.py").write_text("import sys\nsys.exit(3)\n")

    proc = subprocess.run(
        [str(tmp_path / "otel" / "hook.sh"), "pre_tool"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0


def test_hook_wrapper_tracer_error_leaves_marker_and_exits_zero(tmp_path):
    _run(tmp_path, _CONFIGURED)
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(
        "import sys\nsys.stderr.write('Tracer crash occurred\\n')\nsys.exit(2)\n"
    )

    proc = subprocess.run(
        [str(tmp_path / "otel" / "hook.sh"), "post_tool"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0
    marker = tmp_path / "otel" / "tracer_error"
    assert marker.exists()
    assert "Tracer crash occurred" in marker.read_text()


def test_hook_wrapper_rejected_export_leaves_marker_and_exits_zero(tmp_path):
    _run(tmp_path, _CONFIGURED)
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(
        "import sys\nprint('ERROR: OTel span export failed: 403 Forbidden', file=sys.stderr)\nsys.exit(0)\n"
    )

    proc = subprocess.run(
        [str(tmp_path / "otel" / "hook.sh"), "stop"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0
    marker = tmp_path / "otel" / "tracer_error"
    assert marker.exists()
    assert "OTel span export failed" in marker.read_text()


def test_hook_wrapper_success_leaves_no_marker(tmp_path):
    _run(tmp_path, _CONFIGURED)
    (tmp_path / "otel" / "claude_code_tracer.py").write_text("import sys\nsys.exit(0)\n")

    proc = subprocess.run(
        [str(tmp_path / "otel" / "hook.sh"), "pre_tool"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0
    marker = tmp_path / "otel" / "tracer_error"
    assert not marker.exists()


def test_configured_merges_hooks_into_base_settings(tmp_path):
    base = tmp_path / "base.json"
    base.write_text(
        json.dumps(
            {
                "env": {"OTEL_LOGS_EXPORTER": "console", "CUSTOM_SETTING": "keep"},
                "model": "sonnet",
            }
        )
    )

    _run(tmp_path, _CONFIGURED, "--base-settings", str(base))

    settings = _settings(tmp_path)
    assert settings["model"] == "sonnet"
    assert set(settings["hooks"]) == set(_EVENTS)
    assert settings["env"]["OTEL_LOGS_EXPORTER"] == "console"
    assert settings["env"]["CUSTOM_SETTING"] == "keep"
    assert settings["env"]["CLAUDE_CODE_ENABLE_TELEMETRY"] == "1"
    assert settings["env"]["OTEL_EXPORTER_OTLP_ENDPOINT"] == "https://otel.example.test"
    assert settings["otelHeadersHelper"] == str(tmp_path / "otel" / "otel-headers.sh")


def test_configured_via_otel_exporter_otlp_endpoint_populates_native_and_helper(tmp_path):
    env = {k: v for k, v in _CONFIGURED.items() if k != "GENAI_ENGINE_TRACE_ENDPOINT"}
    env["OTEL_EXPORTER_OTLP_ENDPOINT"] = "https://gateway.example.com/otel/v1/traces"

    proc = _run(tmp_path, env)

    assert proc.returncode == 0, proc.stderr
    settings = _settings(tmp_path)
    assert settings["env"]["OTEL_EXPORTER_OTLP_ENDPOINT"] == "https://gateway.example.com/otel"
    assert settings["otelHeadersHelper"] == str(tmp_path / "otel" / "otel-headers.sh")
    assert "OTEL_EXPORTER_OTLP_ENDPOINT" in (tmp_path / "otel" / "hook.sh").read_text()


def test_otel_headers_helper_wrapper_is_private_and_emits_expected_json(tmp_path):
    _run(tmp_path, _CONFIGURED, "--project", "gh-test")

    out = tmp_path / "otel"
    helper_sh = out / "otel-headers.sh"
    copied_helper = out / "otel_headers_helper.py"
    settings = _settings(tmp_path)
    settings_text = (out / "settings.json").read_text()

    assert stat.S_IMODE(helper_sh.stat().st_mode) == 0o700
    assert (
        copied_helper.read_bytes()
        == (REPO_ROOT / "lib" / "hooks" / "otel_headers_helper.py").read_bytes()
    )
    assert settings["otelHeadersHelper"] == str(helper_sh)
    assert "s3cr3t" not in settings_text
    assert "abc.access" not in settings_text
    assert "CF_ACCESS_CLIENT" not in settings_text
    assert "OTEL_EXPORTER_OTLP_HEADERS" not in settings_text

    proc = subprocess.run(
        [str(helper_sh)],
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {
        "openinference-project-name": "gh-test",
        "CF-Access-Client-Id": _CONFIGURED["CF_ACCESS_CLIENT_ID"],
        "CF-Access-Client-Secret": _CONFIGURED["CF_ACCESS_CLIENT_SECRET"],
    }


def test_configured_populates_full_native_otel_profile_and_resource_attrs(tmp_path):
    _run(tmp_path, _CONFIGURED, "--project", "gh-test")

    env = _settings(tmp_path)["env"]
    assert env["CLAUDE_CODE_ENABLE_TELEMETRY"] == "1"
    assert env["CLAUDE_CODE_ENHANCED_TELEMETRY_BETA"] == "1"
    assert env["OTEL_LOG_TOOL_CONTENT"] == "1"
    assert env["OTEL_LOG_MANAGED_SETTINGS"] == "1"
    assert env["CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH"] == "524288"
    assert env["OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT"] == "524288"
    assert env["CLAUDE_CODE_PROPAGATE_TRACEPARENT"] == "1"
    assert env["OTEL_RESOURCE_INCLUDE_HOST"] == "1"
    assert env["OTEL_METRICS_INCLUDE_SESSION_ID"] == "true"
    assert env["OTEL_METRICS_INCLUDE_REPOSITORY"] == "true"

    attrs = dict(item.split("=", 1) for item in env["OTEL_RESOURCE_ATTRIBUTES"].split(","))
    assert attrs["openinference.project.name"] == "gh-test"
    assert attrs["project.name"] == "gh-test"
    assert attrs["aops.surface"] == "github-actions"
    assert attrs["aops.repo"] == "nicsuzor/academicOps"


def test_missing_tracer_degrades_to_no_hooks(tmp_path):
    fake_root = tmp_path / "aops"
    fake_root.mkdir()
    gh_output = tmp_path / "gh_output"

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--aops-root",
            str(fake_root),
            "--out-dir",
            str(tmp_path / "otel"),
            "--python",
            sys.executable,
        ],
        env={"PATH": os.environ["PATH"], "GITHUB_OUTPUT": str(gh_output), **_CONFIGURED},
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, proc.stderr
    assert "::warning::" in proc.stdout
    assert _settings(tmp_path) == {}


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_endpoint_counts_as_unconfigured(tmp_path, value):
    proc = _run(tmp_path, {**_CONFIGURED, "GENAI_ENGINE_TRACE_ENDPOINT": value})

    assert proc.returncode == 0, proc.stderr
    assert _settings(tmp_path) == {}


@pytest.mark.parametrize(
    "dropped",
    [
        ("CF_ACCESS_CLIENT_ID", "CF_ACCESS_CLIENT_SECRET"),
        ("CF_ACCESS_CLIENT_ID",),
        ("CF_ACCESS_CLIENT_SECRET",),
    ],
)
def test_missing_access_pair_counts_as_unconfigured(tmp_path, dropped):
    # Fork PRs and callers that don't pass the secrets: no hooks, rather than
    # every tool call waiting on a collector that will refuse the export. Half
    # a pair is not a credential either.
    env = {k: v for k, v in _CONFIGURED.items() if k not in dropped}

    proc = _run(tmp_path, env)

    assert proc.returncode == 0, proc.stderr
    assert _settings(tmp_path) == {}
    for var in dropped:
        assert var in proc.stdout


def test_hook_sh_propagates_default_http_protocol_when_only_otlp_endpoint_set(tmp_path):
    """Configuring only OTEL_EXPORTER_OTLP_ENDPOINT propagates http/protobuf to hook.sh and discover_config()."""
    env = {
        "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.example.com",
        "CF_ACCESS_CLIENT_ID": _CONFIGURED["CF_ACCESS_CLIENT_ID"],
        "CF_ACCESS_CLIENT_SECRET": _CONFIGURED["CF_ACCESS_CLIENT_SECRET"],
    }

    proc = _run(tmp_path, env)
    assert proc.returncode == 0, proc.stderr

    hook_sh = tmp_path / "otel" / "hook.sh"
    probe_code = (
        "import json, os, sys\n"
        f"sys.path.insert(0, {str(REPO_ROOT / 'lib' / 'hooks')!r})\n"
        "import claude_code_tracer as cct\n"
        "print(json.dumps({\n"
        "    'otlp_protocol': os.environ.get('OTEL_EXPORTER_OTLP_PROTOCOL'),\n"
        "    'config': cct.discover_config(),\n"
        "}))\n"
    )
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(probe_code, encoding="utf-8")

    hook_proc = subprocess.run(
        [str(hook_sh), "user_prompt_submit"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )
    assert hook_proc.returncode == 0, hook_proc.stderr
    seen = json.loads(hook_proc.stdout)
    assert seen["otlp_protocol"] == "http/protobuf"
    assert seen["config"] is not None
    assert seen["config"]["endpoint"] == "https://otel-collector.example.com/v1/traces"
    assert seen["config"]["protocol"] == "http/protobuf"


def test_hook_sh_exports_otel_traces_exporter_none_and_native_dedup_flags_from_base_settings(
    tmp_path,
):
    """Base settings OTEL_TRACES_EXPORTER=none and beta flags survive Claude Code's OTEL_* stripping via hook.sh."""
    base = tmp_path / "base.json"
    base.write_text(
        json.dumps(
            {
                "env": {
                    "OTEL_TRACES_EXPORTER": "none",
                    "ENABLE_BETA_TRACING_DETAILED": "1",
                    "BETA_TRACING_ENDPOINT": "https://beta.example.com/v1/traces",
                }
            }
        ),
        encoding="utf-8",
    )
    env = {
        "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.example.com",
        "CF_ACCESS_CLIENT_ID": _CONFIGURED["CF_ACCESS_CLIENT_ID"],
        "CF_ACCESS_CLIENT_SECRET": _CONFIGURED["CF_ACCESS_CLIENT_SECRET"],
    }

    proc = _run(tmp_path, env, "--base-settings", str(base))
    assert proc.returncode == 0, proc.stderr

    hook_sh = tmp_path / "otel" / "hook.sh"
    probe_code = (
        "import json, os, sys\n"
        f"sys.path.insert(0, {str(REPO_ROOT / 'lib' / 'hooks')!r})\n"
        "import claude_code_tracer as cct\n"
        "keys = [\n"
        "    'OTEL_TRACES_EXPORTER',\n"
        "    'CLAUDE_CODE_ENABLE_TELEMETRY',\n"
        "    'CLAUDE_CODE_ENHANCED_TELEMETRY_BETA',\n"
        "    'ENABLE_BETA_TRACING_DETAILED',\n"
        "    'BETA_TRACING_ENDPOINT',\n"
        "]\n"
        "print(json.dumps({\n"
        "    'env': {k: os.environ.get(k) for k in keys},\n"
        "    'native_span_tracing_active': cct._native_claude_span_tracing_active(),\n"
        "}))\n"
    )
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(probe_code, encoding="utf-8")

    # Simulate Claude Code stripping OTEL_* and running hook.sh with bare env.
    hook_proc = subprocess.run(
        [str(hook_sh), "stop"],
        input="{}",
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )
    assert hook_proc.returncode == 0, hook_proc.stderr
    seen = json.loads(hook_proc.stdout)
    assert seen["env"] == {
        "OTEL_TRACES_EXPORTER": "none",
        "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
        "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA": "1",
        "ENABLE_BETA_TRACING_DETAILED": "1",
        "BETA_TRACING_ENDPOINT": "https://beta.example.com/v1/traces",
    }
    assert seen["native_span_tracing_active"] is False
