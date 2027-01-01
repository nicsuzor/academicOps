"""Executable check for plugins/tracing_claude/hooks/otel_headers_helper.py auth header emission."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HELPER = REPO_ROOT / "plugins" / "tracing_claude" / "hooks" / "otel_headers_helper.py"


def _run_helper(env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(HELPER)],
        env={"PATH": os.environ["PATH"], **env},
        capture_output=True,
        text=True,
        check=False,
    )


def test_otel_headers_helper_executable_emits_auth_headers_only_when_pair_complete():
    """Standalone helper is executable and emits CF Access headers only when both values are set."""
    assert os.access(HELPER, os.X_OK), f"{HELPER} must have executable permission (100755)"

    both = _run_helper(
        {
            "CF_ACCESS_CLIENT_ID": "client-id-123",
            "CF_ACCESS_CLIENT_SECRET": "client-secret-456",
            "PHOENIX_PROJECT_NAME": "research-proj",
        }
    )
    assert both.returncode == 0, both.stderr
    assert json.loads(both.stdout) == {
        "openinference-project-name": "research-proj",
        "CF-Access-Client-Id": "client-id-123",
        "CF-Access-Client-Secret": "client-secret-456",
    }

    partial = _run_helper({"CF_ACCESS_CLIENT_ID": "id-only"})
    assert partial.returncode == 0, partial.stderr
    parsed = json.loads(partial.stdout)
    assert parsed == {"openinference-project-name": "academicOps"}
    assert "CF-Access-Client-Id" not in parsed
    assert "CF-Access-Client-Secret" not in parsed
