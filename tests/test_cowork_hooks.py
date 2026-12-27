"""SessionStart bot-token isolation for gh and git without leaking tokens into CLAUDE_ENV_FILE."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
SESSION_START = {"hook_event_name": "SessionStart", "session_id": "test-session"}


def _staged_dispatch(tmp_path: Path) -> Path:
    hooks = tmp_path / "staged_hooks"
    shutil.copytree(CREW_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    shutil.copy2(
        REPO_ROOT / "lib" / "hooks" / "claude_code_tracer.py",
        hooks / "claude_code_tracer.py",
    )
    return hooks / "dispatch.py"


def _hook_env(tmp_path: Path, extra: dict[str, str]) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("CLAUDE_CODE_", "CLAUDE_PLUGIN_OPTION_", "OTEL_"))
        and k not in ("AOPS_BOT_GH_TOKEN", "GH_TOKEN", "GITHUB_TOKEN", "CLAUDE_ENV_FILE")
    }
    env["HOME"] = str(tmp_path / "home")
    env["PKB_MCP_URL"] = "http://pkb.invalid/mcp"
    env.update(extra)
    return env


@pytest.mark.skipif(
    shutil.which("gh") is None or shutil.which("git") is None,
    reason="gh and git required for credential resolution check",
)
def test_session_start_resolves_gh_and_git_without_token_in_env_file(tmp_path: Path) -> None:
    """End-to-end SessionStart keeps token out of CLAUDE_ENV_FILE and wires gh + git to the bot."""
    dummy_token = "dummy-e2e-bot-token"
    personal_token = "personal-token-should-be-shadowed"
    env_file = tmp_path / "env"
    runtime_dir = tmp_path / "runtime"
    runtime_dir.mkdir(mode=0o700)
    personal_gitconfig = tmp_path / "personal.gitconfig"
    personal_gitconfig.write_text(
        f'[credential]\n\thelper = "!f() {{ echo username=personal; echo password={personal_token}; }}; f"\n',
        encoding="utf-8",
    )

    env = _hook_env(
        tmp_path,
        {
            "CLAUDE_ENV_FILE": str(env_file),
            "XDG_RUNTIME_DIR": str(runtime_dir),
            "AOPS_BOT_GH_TOKEN": dummy_token,
            "GH_TOKEN": personal_token,
            "GITHUB_TOKEN": personal_token,
            "GIT_CONFIG_GLOBAL": str(personal_gitconfig),
            "GIT_CONFIG_NOSYSTEM": "1",
        },
    )
    proc = subprocess.run(
        [sys.executable, str(_staged_dispatch(tmp_path)), "claude", "SessionStart"],
        input=json.dumps(SESSION_START),
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    assert dummy_token not in proc.stdout
    assert dummy_token not in proc.stderr
    assert dummy_token not in env_file.read_text(encoding="utf-8")

    gh_proc = subprocess.run(
        ["sh", "-c", '. "$1" && gh auth token', "_", str(env_file)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert gh_proc.returncode == 0, gh_proc.stderr
    assert gh_proc.stdout.strip() == dummy_token

    for host in ("github.com", "gist.github.com"):
        git_proc = subprocess.run(
            ["sh", "-c", '. "$1" && git credential fill', "_", str(env_file)],
            input=f"protocol=https\nhost={host}\n\n",
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert git_proc.returncode == 0, git_proc.stderr
        assert personal_token not in git_proc.stdout
        assert "username=x-access-token" in git_proc.stdout
        assert f"password={dummy_token}" in git_proc.stdout


def test_no_bot_token_leaves_gh_alone(tmp_path: Path) -> None:
    env_file = tmp_path / "env"
    env = _hook_env(tmp_path, {"CLAUDE_ENV_FILE": str(env_file)})
    proc = subprocess.run(
        [sys.executable, str(_staged_dispatch(tmp_path)), "claude", "SessionStart"],
        input=json.dumps(SESSION_START),
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    written = env_file.read_text(encoding="utf-8") if env_file.exists() else ""
    for var in (
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "AOPS_BOT_GH_TOKEN",
        "GH_CONFIG_DIR",
        "GIT_CONFIG_COUNT",
    ):
        assert var not in written
