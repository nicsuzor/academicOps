"""SessionStart bot-token isolation for gh and git without leaking tokens into CLAUDE_ENV_FILE."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
SESSION_START = {"hook_event_name": "SessionStart", "session_id": "test-session"}

_STRIP_PREFIXES = (
    "CLAUDE_CODE_",
    "CLAUDE_PLUGIN_OPTION_",
    "OTEL_",
    "GH_",
    "GITHUB_",
    "GIT_CONFIG_",
)
_STRIP_KEYS = {
    "AOPS_BOT_GH_TOKEN",
    "AOPS_GIT_CONFIG_GLOBAL",
    "CLAUDE_ENV_FILE",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "http_proxy",
    "https_proxy",
    "ALL_PROXY",
    "all_proxy",
    "NO_PROXY",
    "no_proxy",
    "GIT_ASKPASS",
    "SSH_ASKPASS",
}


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
        if not k.startswith(_STRIP_PREFIXES) and k not in _STRIP_KEYS
    }
    env["HOME"] = str(tmp_path / "home")
    env["PKB_MCP_URL"] = "http://pkb.invalid/mcp"
    env.update(extra)
    return env


def _install_fake_gh(bin_dir: Path) -> None:
    bin_dir.mkdir(parents=True, exist_ok=True)
    gh_script = bin_dir / "gh"
    gh_script.write_text(
        f"#!{sys.executable}\n"
        "import os, sys, yaml\n"
        "from pathlib import Path\n"
        "if sys.argv[1:] == ['auth', 'git-credential', 'get']:\n"
        "    assert os.environ.get('GH_TOKEN') == '', f'GH_TOKEN not shadowed: {os.environ.get(\"GH_TOKEN\")!r}'\n"
        "    assert os.environ.get('GITHUB_TOKEN') == '', f'GITHUB_TOKEN not shadowed: {os.environ.get(\"GITHUB_TOKEN\")!r}'\n"
        "    cfg = Path(os.environ['GH_CONFIG_DIR']) / 'hosts.yml'\n"
        "    token = yaml.safe_load(cfg.read_text(encoding='utf-8'))['github.com']['oauth_token']\n"
        "    sys.stdout.write(f'username=x-access-token\\npassword={token}\\n')\n"
        "    sys.exit(0)\n"
        "sys.stderr.write(f'unexpected gh args: {sys.argv[1:]!r}\\n')\n"
        "sys.exit(2)\n",
        encoding="utf-8",
    )
    gh_script.chmod(0o755)


@pytest.mark.skipif(
    shutil.which("git") is None,
    reason="git required for credential resolution check",
)
def test_session_start_resolves_gh_and_git_without_token_in_env_file(tmp_path: Path) -> None:
    """End-to-end SessionStart keeps token out of CLAUDE_ENV_FILE and wires gh + git to the bot."""
    dummy_token = "dummy-e2e-bot-token"
    personal_token = "personal-token-should-be-shadowed"
    env_file = tmp_path / "env"
    runtime_dir = tmp_path / "runtime"
    runtime_dir.mkdir(mode=0o700)
    bin_dir = tmp_path / "bin"
    _install_fake_gh(bin_dir)
    personal_gitconfig = tmp_path / "personal.gitconfig"
    personal_gitconfig.write_text(
        f'[credential]\n\thelper = "!f() {{ echo username=personal; echo password={personal_token}; }}; f"\n',
        encoding="utf-8",
    )

    env = _hook_env(
        tmp_path,
        {
            "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}",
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

    probe_proc = subprocess.run(
        [
            "sh",
            "-c",
            '. "$1" && printf "%s\\n%s\\n%s\\n" "${GH_TOKEN-<unset>}" "${GITHUB_TOKEN-<unset>}" "${GH_CONFIG_DIR-<unset>}"',
            "_",
            str(env_file),
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert probe_proc.returncode == 0, probe_proc.stderr
    gh_token, github_token, gh_config_dir_str = probe_proc.stdout.split("\n")[:3]
    assert gh_token == ""
    assert github_token == ""
    assert gh_config_dir_str != "<unset>"

    gh_config_dir = Path(gh_config_dir_str)
    hosts_file = gh_config_dir / "hosts.yml"
    assert stat.S_IMODE(gh_config_dir.stat().st_mode) == 0o700
    assert stat.S_IMODE(hosts_file.stat().st_mode) == 0o600
    assert yaml.safe_load(hosts_file.read_text(encoding="utf-8")) == {
        "github.com": {"oauth_token": dummy_token, "git_protocol": "https"}
    }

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
