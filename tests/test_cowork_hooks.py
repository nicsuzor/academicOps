"""Plugin hooks do nothing in a Claude Cowork session.

Cowork, in the Claude desktop app, lacks the environment ``SessionStart``
needs. So the hook entry point -- ``dispatch.py`` -- exits silently, emitting
nothing, when the environment carries the signal Claude Code's own process sets
for a Cowork session, and behaves normally without it.

The signal is read from the Claude Code 2.1.314 binary: the host-set variable
``CLAUDE_CODE_IS_COWORK``, and the ``CLAUDE_CODE_ENTRYPOINT`` values the
client itself labels "Cowork" (``local-agent``, ``remote_cowork``, plus the
``remote_cowork_trigger`` scheduled-run entrypoint and the ``local_agent``
spelling it normalises to ``local-agent``). A hook inherits the parent
environment (hooks reference, "Inherited environment").
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
# ida owns SessionStart metadata, the control signal that hooks still run
# outside Cowork, and handles every event exercised here.
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"


def _staged_dispatch(tmp_path: Path) -> Path:
    hooks = tmp_path / "staged_hooks"
    shutil.copytree(IDA_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks / "dispatch.py"


COWORK_ENVS = [
    pytest.param({"CLAUDE_CODE_IS_COWORK": "1"}, id="is-cowork-1"),
    pytest.param({"CLAUDE_CODE_IS_COWORK": "true"}, id="is-cowork-true"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "local-agent"}, id="entrypoint-local-agent"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "local_agent"}, id="entrypoint-local_agent"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "remote_cowork"}, id="entrypoint-remote_cowork"),
    pytest.param(
        {"CLAUDE_CODE_ENTRYPOINT": "remote_cowork_trigger"},
        id="entrypoint-remote_cowork_trigger",
    ),
]

NOT_COWORK_ENVS = [
    pytest.param({}, id="no-marker"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "cli"}, id="entrypoint-cli"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "claude-vscode"}, id="entrypoint-vscode"),
    # The desktop app's Code tab is not Cowork.
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "claude-desktop"}, id="entrypoint-desktop"),
    pytest.param({"CLAUDE_CODE_ENTRYPOINT": "remote_desktop"}, id="entrypoint-remote_desktop"),
    # A cloud session is remote but keeps its hooks.
    pytest.param(
        {"CLAUDE_CODE_REMOTE": "true", "CLAUDE_CODE_ENTRYPOINT": "remote"},
        id="cloud-session",
    ),
    pytest.param({"CLAUDE_CODE_IS_COWORK": ""}, id="is-cowork-empty"),
    pytest.param({"CLAUDE_CODE_IS_COWORK": "0"}, id="is-cowork-0"),
    pytest.param({"CLAUDE_CODE_IS_COWORK": "false"}, id="is-cowork-false"),
]

# One payload per event the Cowork failure was observed on, plus Stop.
_PAYLOADS = {
    "SessionStart": {"hook_event_name": "SessionStart", "session_id": "test-session"},
    "UserPromptSubmit": {
        "hook_event_name": "UserPromptSubmit",
        "session_id": "test-session",
        "prompt": "what did we decide about the build?",
    },
    "PreToolUse": {
        "hook_event_name": "PreToolUse",
        "session_id": "test-session",
        "tool_name": "mcp__pkb__search",
        "tool_input": {"query": "observability"},
    },
    "Stop": {"hook_event_name": "Stop", "session_id": "test-session"},
}


def _hook_env(tmp_path: Path, extra: dict[str, str]) -> dict[str, str]:
    """A hook environment with every Claude Code marker removed, then ``extra``.

    ``PKB_MCP_URL`` points at a host that does not resolve, so a SessionStart
    that runs emits its metadata line and a UserPromptSubmit that runs fails
    loudly in its output rather than reaching anything. ``CLAUDE_ENV_FILE`` is
    dropped so SessionStart cannot write into the developer's own session file.
    """
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("CLAUDE_CODE_") and k not in ("CLAUDE_ENV_FILE", "AOPS_HOOK_LOG_PATH")
    }
    env["PKB_MCP_URL"] = "http://pkb.invalid/mcp"
    env["AOPS_HOOK_LOG_PATH"] = str(tmp_path / "fires.jsonl")
    env.update(extra)
    return env


def _run(script: Path, args: list[str], payload: dict, env: dict[str, str]):
    return subprocess.run(
        [sys.executable, str(script), *args],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        env=env,
        timeout=60,
    )


# ---------------------------------------------------------------------------
# The one decision, as a function
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("extra", COWORK_ENVS)
def test_is_cowork_recognises_the_client_signal(extra):
    from dispatch import is_cowork

    assert is_cowork(extra) is True


@pytest.mark.parametrize("extra", NOT_COWORK_ENVS)
def test_is_cowork_is_false_on_every_other_surface(extra):
    from dispatch import is_cowork

    assert is_cowork(extra) is False


# ---------------------------------------------------------------------------
# dispatch.py: every event is silent in Cowork
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("extra", COWORK_ENVS)
@pytest.mark.parametrize("event", sorted(_PAYLOADS))
def test_dispatch_emits_nothing_in_cowork(tmp_path, event, extra):
    env = _hook_env(tmp_path, extra)
    proc = _run(_staged_dispatch(tmp_path), ["claude", event], _PAYLOADS[event], env)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == "", f"{event} emitted in Cowork: {proc.stdout!r}"
    assert not (tmp_path / "fires.jsonl").exists(), "the dispatcher logged a fire in Cowork"


@pytest.mark.parametrize("extra", NOT_COWORK_ENVS)
def test_dispatch_session_start_still_speaks_elsewhere(tmp_path, extra):
    """The control: without the signal SessionStart emits its metadata as before."""
    env = _hook_env(tmp_path, extra)
    proc = _run(
        _staged_dispatch(tmp_path), ["claude", "SessionStart"], _PAYLOADS["SessionStart"], env
    )
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    context = out["hookSpecificOutput"]["additionalContext"]
    assert "session: test-session" in context
    assert "pkb: http://pkb.invalid/mcp" in context
    assert (tmp_path / "fires.jsonl").exists()


def _load_handlers():
    for path in (REPO_ROOT / "plugins" / "crew" / "hooks", REPO_ROOT / "lib" / "hooks"):
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)
    import handlers

    return handlers


def test_bot_token_pins_gh_to_the_bot(tmp_path, monkeypatch):
    """With AOPS_BOT_GH_TOKEN set, SessionStart writes hosts.yml instead of CLAUDE_ENV_FILE."""
    handlers = _load_handlers()

    dummy_token = "dummy-bot-token-value"
    env_file = tmp_path / "env"
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", dummy_token)
    monkeypatch.delenv("AOPS_GIT_CONFIG_GLOBAL", raising=False)
    monkeypatch.delenv("GIT_CONFIG_COUNT", raising=False)

    assert handlers._isolate_credentials(None) is True

    raw_env = env_file.read_text(encoding="utf-8")
    assert dummy_token not in raw_env

    values = handlers._read_env_file(env_file)
    assert values["AOPS_BOT_GH_TOKEN"] == ""
    assert values["GH_TOKEN"] == ""
    assert values["GITHUB_TOKEN"] == ""

    gh_dir = Path(values["GH_CONFIG_DIR"])
    assert gh_dir.is_dir()
    assert stat.S_IMODE(gh_dir.stat().st_mode) == 0o700
    hosts_file = gh_dir / "hosts.yml"
    assert hosts_file.is_file()
    assert stat.S_IMODE(hosts_file.stat().st_mode) == 0o600
    assert dummy_token in hosts_file.read_text(encoding="utf-8")

    assert values["GIT_CONFIG_COUNT"] == "4"
    pairs = [(values[f"GIT_CONFIG_KEY_{i}"], values[f"GIT_CONFIG_VALUE_{i}"]) for i in range(4)]
    assert pairs == [
        ("credential.https://github.com.helper", ""),
        ("credential.https://github.com.helper", "!gh auth git-credential"),
        ("credential.https://gist.github.com.helper", ""),
        ("credential.https://gist.github.com.helper", "!gh auth git-credential"),
    ]


def test_isolate_credentials_scrubs_existing_literal_tokens(tmp_path, monkeypatch):
    """Pre-existing literal token exports in CLAUDE_ENV_FILE are scrubbed."""
    handlers = _load_handlers()

    dummy_token = "dummy-existing-bot-token"
    env_file = tmp_path / "env"
    env_file.write_text(
        f"export AOPS_BOT_GH_TOKEN='{dummy_token}'\n"
        f"export GH_TOKEN='{dummy_token}'\n"
        f"export GITHUB_TOKEN='{dummy_token}'\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.delenv("AOPS_BOT_GH_TOKEN", raising=False)
    monkeypatch.delenv("GIT_CONFIG_COUNT", raising=False)

    assert handlers._isolate_credentials(None) is True

    raw_env = env_file.read_text(encoding="utf-8")
    assert dummy_token not in raw_env
    values = handlers._read_env_file(env_file)
    assert values["AOPS_BOT_GH_TOKEN"] == ""
    assert values["GH_TOKEN"] == ""
    assert values["GITHUB_TOKEN"] == ""
    hosts_file = Path(values["GH_CONFIG_DIR"]) / "hosts.yml"
    assert dummy_token in hosts_file.read_text(encoding="utf-8")


def test_isolate_credentials_scrubs_stale_tokens_when_bot_token_unset(tmp_path, monkeypatch):
    """Stale GH_TOKEN/GITHUB_TOKEN lines in CLAUDE_ENV_FILE are removed without a bot token."""
    handlers = _load_handlers()

    stale_token = "dummy-stale-token-value"
    env_file = tmp_path / "env"
    env_file.write_text(
        f"export GH_TOKEN='{stale_token}'\nexport GITHUB_TOKEN='{stale_token}'\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.delenv("AOPS_BOT_GH_TOKEN", raising=False)
    monkeypatch.delenv("GIT_CONFIG_COUNT", raising=False)

    assert handlers._isolate_credentials(None) is True

    assert stale_token not in env_file.read_text(encoding="utf-8")
    values = handlers._read_env_file(env_file)
    assert "GH_TOKEN" not in values
    assert "GITHUB_TOKEN" not in values
    assert "GH_CONFIG_DIR" not in values


@pytest.mark.skipif(
    shutil.which("gh") is None or shutil.which("git") is None,
    reason="gh and git required for credential resolution check",
)
def test_session_start_resolves_gh_and_git_without_token_in_env_file(tmp_path):
    """End-to-end SessionStart keeps token out of CLAUDE_ENV_FILE and wires gh + git."""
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
    proc = _run(
        _staged_dispatch(tmp_path), ["claude", "SessionStart"], _PAYLOADS["SessionStart"], env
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


def test_isolate_credentials_preserves_existing_git_config_count_and_is_idempotent(
    tmp_path, monkeypatch
):
    """Existing GIT_CONFIG_COUNT entries are kept and repeated runs do not duplicate helpers."""
    handlers = _load_handlers()

    first_token = "dummy-first-token"
    rotated_token = "dummy-rotated-token"
    env_file = tmp_path / "env"
    env_file.write_text(
        "export GIT_CONFIG_COUNT='1'\n"
        "export GIT_CONFIG_KEY_0='safe.directory'\n"
        "export GIT_CONFIG_VALUE_0='*'\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.delenv("AOPS_GIT_CONFIG_GLOBAL", raising=False)
    monkeypatch.delenv("GIT_CONFIG_COUNT", raising=False)

    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", first_token)
    assert handlers._isolate_credentials(None) is True

    values = handlers._read_env_file(env_file)
    assert values["GIT_CONFIG_COUNT"] == "5"
    assert values["GIT_CONFIG_KEY_0"] == "safe.directory"
    assert values["GIT_CONFIG_VALUE_0"] == "*"

    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", rotated_token)
    assert handlers._isolate_credentials(None) is True

    values_after = handlers._read_env_file(env_file)
    assert values_after["GIT_CONFIG_COUNT"] == "5"
    assert values_after["GIT_CONFIG_KEY_0"] == "safe.directory"
    assert values_after["GIT_CONFIG_VALUE_0"] == "*"
    hosts_text = (Path(values_after["GH_CONFIG_DIR"]) / "hosts.yml").read_text(encoding="utf-8")
    assert rotated_token in hosts_text
    assert first_token not in hosts_text


@pytest.mark.skipif(shutil.which("gh") is None, reason="gh required to verify YAML escaping")
def test_isolate_credentials_escapes_single_quotes_in_hosts_yml(tmp_path, monkeypatch):
    """Single quotes inside a token are escaped in hosts.yml so gh reads it back intact."""
    handlers = _load_handlers()

    quoted_token = "dummy'bot-token"
    env_file = tmp_path / "env"
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", quoted_token)
    monkeypatch.delenv("AOPS_GIT_CONFIG_GLOBAL", raising=False)
    monkeypatch.delenv("GIT_CONFIG_COUNT", raising=False)

    assert handlers._isolate_credentials(None) is True
    raw_env = env_file.read_text(encoding="utf-8")
    assert quoted_token not in raw_env
    assert "bot-token" not in raw_env
    values = handlers._read_env_file(env_file)
    assert values["AOPS_BOT_GH_TOKEN"] == ""
    assert values["GH_TOKEN"] == ""
    assert values["GITHUB_TOKEN"] == ""

    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("AOPS_BOT_GH_TOKEN", "GH_TOKEN", "GITHUB_TOKEN")
    }
    gh_proc = subprocess.run(
        ["sh", "-c", '. "$1" && gh auth token', "_", str(env_file)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert gh_proc.returncode == 0, gh_proc.stderr
    assert gh_proc.stdout.strip() == quoted_token


def test_isolate_credentials_refuses_symlinked_gh_dir(tmp_path, monkeypatch):
    """Refuse to write credentials when gh-bot-config-<uid> is a symlink."""
    handlers = _load_handlers()

    target = tmp_path / "target"
    target.mkdir(mode=0o755)
    target.chmod(0o755)
    (tmp_path / f"gh-bot-config-{os.getuid()}").symlink_to(target)
    env_file = tmp_path / "env"
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", "dummy-bot-token")

    with pytest.raises(RuntimeError, match="symlink"):
        handlers._isolate_credentials(None)

    assert stat.S_IMODE(target.stat().st_mode) == 0o755
    assert not any(target.iterdir())


def test_isolate_credentials_refuses_symlinked_hosts_file(tmp_path, monkeypatch):
    """Refuse to write credentials when hosts.yml inside gh-bot-config-<uid> is a symlink."""
    handlers = _load_handlers()

    gh_dir = tmp_path / f"gh-bot-config-{os.getuid()}"
    gh_dir.mkdir(mode=0o700)
    target = tmp_path / "decoy.yml"
    target.write_text("keep-me\n", encoding="utf-8")
    (gh_dir / "hosts.yml").symlink_to(target)
    env_file = tmp_path / "env"
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setenv("AOPS_BOT_GH_TOKEN", "dummy-bot-token")

    with pytest.raises(RuntimeError, match="symlink"):
        handlers._isolate_credentials(None)

    assert target.read_text(encoding="utf-8") == "keep-me\n"


def test_no_bot_token_leaves_gh_alone(tmp_path, monkeypatch):
    handlers = _load_handlers()

    env_file = tmp_path / "env"
    monkeypatch.setenv("CLAUDE_ENV_FILE", str(env_file))
    monkeypatch.setenv("PKB_MCP_URL", "https://example.invalid/mcp")
    monkeypatch.delenv("AOPS_BOT_GH_TOKEN", raising=False)

    handlers._isolate_credentials(None)
    values = handlers._read_env_file(env_file)
    assert "GH_TOKEN" not in values
    assert "GITHUB_TOKEN" not in values
    assert "AOPS_BOT_GH_TOKEN" not in values
    assert "GH_CONFIG_DIR" not in values
    assert "GIT_CONFIG_COUNT" not in values
