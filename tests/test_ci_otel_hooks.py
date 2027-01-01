"""scripts/ci_otel_hooks.py: secret isolation, private wrappers, and error marker output."""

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

_CONFIGURED = {
    "GENAI_ENGINE_TRACE_ENDPOINT": "https://otel.example.test/v1/traces",
    "CF_ACCESS_CLIENT_ID": "abc.access",
    "CF_ACCESS_CLIENT_SECRET": "s3cr3t'x",
    "GENAI_ENGINE_TRACE_PROTOCOL": "http/protobuf",
    "GITHUB_ACTIONS": "true",
    "GITHUB_REPOSITORY": "nicsuzor/academicOps",
    "GITHUB_RUN_ID": "42",
}


def _run(tmp_path: Path, env: dict[str, str], *extra: str) -> subprocess.CompletedProcess[str]:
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
    return json.loads((tmp_path / "otel" / "settings.json").read_text(encoding="utf-8"))


def test_configured_keeps_secrets_out_of_settings_and_runs_private_wrappers(tmp_path: Path) -> None:
    proc = _run(tmp_path, _CONFIGURED, "--project", "gh-test")
    assert proc.returncode == 0, proc.stderr

    out = tmp_path / "otel"
    settings_text = (out / "settings.json").read_text(encoding="utf-8")
    assert "s3cr3t" not in settings_text
    assert "abc.access" not in settings_text
    assert "CF_ACCESS_CLIENT" not in settings_text
    assert "OTEL_EXPORTER_OTLP_HEADERS" not in settings_text

    hook_sh = out / "hook.sh"
    helper_sh = out / "otel-headers.sh"
    assert stat.S_IMODE(hook_sh.stat().st_mode) == 0o700
    assert stat.S_IMODE(helper_sh.stat().st_mode) == 0o700

    helper_proc = subprocess.run(
        [str(helper_sh)],
        env={"PATH": os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=False,
    )
    assert helper_proc.returncode == 0, helper_proc.stderr
    assert json.loads(helper_proc.stdout) == {
        "openinference-project-name": "gh-test",
        "CF-Access-Client-Id": _CONFIGURED["CF_ACCESS_CLIENT_ID"],
        "CF-Access-Client-Secret": _CONFIGURED["CF_ACCESS_CLIENT_SECRET"],
    }


def test_hook_wrapper_tracer_error_leaves_marker_and_exits_zero(tmp_path: Path) -> None:
    _run(tmp_path, _CONFIGURED)
    (tmp_path / "otel" / "claude_code_tracer.py").write_text(
        "import sys\nsys.stderr.write('Tracer crash occurred\\n')\nsys.exit(2)\n",
        encoding="utf-8",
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
    assert "Tracer crash occurred" in marker.read_text(encoding="utf-8")


def test_missing_access_pair_counts_as_unconfigured(tmp_path: Path) -> None:
    env = {k: v for k, v in _CONFIGURED.items() if k != "CF_ACCESS_CLIENT_SECRET"}

    proc = _run(tmp_path, env)

    assert proc.returncode == 0, proc.stderr
    assert _settings(tmp_path) == {}
    assert not (tmp_path / "otel" / "hook.sh").exists()
    assert "CF_ACCESS_CLIENT_SECRET" in proc.stdout


def test_ci_otel_hooks_copies_tracer_and_helper_from_tracing_claude(tmp_path: Path) -> None:
    proc = _run(tmp_path, _CONFIGURED)
    assert proc.returncode == 0, proc.stderr
    assert (tmp_path / "otel" / "claude_code_tracer.py").is_file()
    assert (tmp_path / "otel" / "otel_headers_helper.py").is_file()
