#!/usr/bin/env python3
"""SessionStart hook for plugins/ida: metadata, CORE.md, env notices, and credential isolation."""

from __future__ import annotations

import logging
import os
import re
import shlex
import socket
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

_HOOKS_DIR = Path(__file__).resolve().parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

from _common import (
    apply_plugin_options,
    is_interactive_session,
    read_stdin_json,
    resolve_cwd,
    resolve_session_id,
)

log = logging.getLogger("aops.ida.session_start")

_BASIC_VARS = (
    "AOPS_SESSIONS",
    "PKB_MCP_URL",
    "PKB_MCP_TOOL_PREFIX",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_NOSYSTEM",
)

_GH_TOKEN_VARS = (
    "AOPS_BOT_GH_TOKEN",
    "GH_TOKEN",
    "GITHUB_TOKEN",
)

_GIT_BOT_CREDENTIAL_ENTRIES: tuple[tuple[str, str], ...] = (
    ("credential.https://github.com.helper", ""),
    ("credential.https://github.com.helper", "!gh auth git-credential"),
    ("credential.https://gist.github.com.helper", ""),
    ("credential.https://gist.github.com.helper", "!gh auth git-credential"),
)


def _scrub(value: object) -> str:
    return " ".join(str(value).split()).replace("|", "")


def _resolve_plugin_version(hooks_dir: Path) -> str | None:
    import json

    if ver := os.environ.get("AOPS_IMAGE_PLUGINS_VERSION"):
        return ver.strip()
    plugin_dir = hooks_dir.parent if str(hooks_dir) != "." else _HOOKS_DIR.parent
    for candidate in (
        plugin_dir / ".claude-plugin" / "plugin.json",
        plugin_dir / "plugin.json",
    ):
        if candidate.is_file():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if v := data.get("version"):
                return str(v).strip()
    return None


def _format_session_metadata(raw: dict[str, Any], client: str, hooks_dir: Path) -> str:
    now = datetime.now().astimezone()
    time_str = now.strftime("%Y-%m-%d %H:%M:%S %z")
    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = ""

    session_id = resolve_session_id(raw, client)
    cwd = resolve_cwd(raw)

    parts = [
        f"session: {_scrub(session_id)}" if session_id else "session: unknown",
        f"time: {time_str}",
        f"host: {_scrub(hostname)}" if hostname else "host: unknown",
        f"cwd: {_scrub(cwd)}" if cwd else "cwd: unknown",
    ]

    pkb_url = os.environ.get("PKB_MCP_URL")
    if pkb_url:
        parts.append(f"pkb: {_scrub(pkb_url)}")
    else:
        parts.append("pkb: prompt grounding off (PKB_MCP_URL unset)")

    plugin_ver = _resolve_plugin_version(hooks_dir)
    if plugin_ver:
        parts.append(f"plugins: {_scrub(plugin_ver)}")

    return " | ".join(parts)


def _get_workspace_core_md(cwd: str) -> str | None:
    if not cwd:
        return None
    workspace_core = Path(cwd) / ".agents" / "CORE.md"
    if workspace_core.is_file():
        try:
            content = workspace_core.read_text(encoding="utf-8").strip()
            return content or None
        except Exception as exc:
            log.warning("Could not read workspace .agents/CORE.md: %s", exc)
    return None


def _read_env_file(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        k, sep, v = line.partition("=")
        if not sep:
            continue
        k = k.strip()
        v = v.strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        out[k] = v
    return out


def _write_env_file(path: Path, values: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"export {k}={shlex.quote(v)}" for k, v in sorted(values.items())]
    content = "\n".join(lines) + ("\n" if lines else "")
    path.write_text(content, encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass


def _export_session_id(session_id: str) -> bool:
    env_file_str = os.environ.get("CLAUDE_ENV_FILE")
    if not env_file_str or not session_id:
        return False
    env_file = Path(env_file_str)
    values = _read_env_file(env_file)
    values["AOPS_SESSION_ID"] = session_id
    _write_env_file(env_file, values)
    return True


def _write_gh_bot_hosts(bot_token: str) -> Path:
    cleaned = bot_token.strip()
    if not cleaned or "\n" in cleaned or "\r" in cleaned:
        raise ValueError("bot GitHub token must be a single non-empty line")

    gh_dir = Path(os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()) / (
        f"gh-bot-config-{os.getuid()}"
    )
    if gh_dir.is_symlink():
        raise RuntimeError(f"Refusing to use symlinked gh config directory: {gh_dir}")

    gh_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    if hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW") and hasattr(os, "fchmod"):
        dir_fd = os.open(gh_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            st = os.fstat(dir_fd)
            if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
                raise RuntimeError(f"Unsafe gh config directory: {gh_dir}")
            os.fchmod(dir_fd, 0o700)
        finally:
            os.close(dir_fd)
    else:
        st = os.lstat(gh_dir)
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
            raise RuntimeError(f"Unsafe gh config directory: {gh_dir}")
        os.chmod(gh_dir, 0o700)

    hosts_file = gh_dir / "hosts.yml"
    if hosts_file.is_symlink():
        raise RuntimeError(f"Refusing to overwrite symlinked hosts file: {hosts_file}")

    yaml_token = cleaned.replace("'", "''")
    content = f"github.com:\n    oauth_token: '{yaml_token}'\n    git_protocol: https\n"

    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=gh_dir,
            prefix=".hosts.yml.",
            delete=False,
        ) as tmp:
            tmp_path = tmp.name
            os.chmod(tmp_path, 0o600)
            tmp.write(content)
        os.replace(tmp_path, hosts_file)
        tmp_path = None
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    return gh_dir


def _append_git_bot_credentials(existing: dict[str, str]) -> bool:
    source = existing if "GIT_CONFIG_COUNT" in existing else os.environ
    raw_count = (source.get("GIT_CONFIG_COUNT") or "").strip()
    count = int(raw_count) if raw_count else 0
    entries = [
        (source.get(f"GIT_CONFIG_KEY_{i}", ""), source.get(f"GIT_CONFIG_VALUE_{i}", ""))
        for i in range(count)
    ]

    bot_entries = list(_GIT_BOT_CREDENTIAL_ENTRIES)
    has_tail = len(entries) >= len(bot_entries) and entries[-len(bot_entries) :] == bot_entries
    if has_tail and existing.get("GIT_CONFIG_COUNT") == str(len(entries)):
        return False

    if not has_tail:
        entries.extend(bot_entries)

    existing["GIT_CONFIG_COUNT"] = str(len(entries))
    for i, (key, value) in enumerate(entries):
        existing[f"GIT_CONFIG_KEY_{i}"] = key
        existing[f"GIT_CONFIG_VALUE_{i}"] = value
    return True


def _isolate_credentials() -> bool:
    env_file_str = os.environ.get("CLAUDE_ENV_FILE")
    if not env_file_str:
        return False
    env_file = Path(env_file_str)

    existing = _read_env_file(env_file)
    moved: dict[str, str] = {}

    for var in _BASIC_VARS:
        val = os.environ.get(var)
        if val is not None:
            moved[var] = val

    aops_gitconfig = os.environ.get("AOPS_GIT_CONFIG_GLOBAL")
    added_git_isolation = False
    if "GIT_CONFIG_GLOBAL" not in existing and "GIT_CONFIG_GLOBAL" not in moved and aops_gitconfig:
        existing["GIT_CONFIG_GLOBAL"] = str(Path(aops_gitconfig).expanduser())
        existing.setdefault("GIT_CONFIG_NOSYSTEM", "1")
        added_git_isolation = True

    added_gh_isolation = False
    refreshed_hosts = False
    bot_token = (
        os.environ.get("AOPS_BOT_GH_TOKEN") or existing.get("AOPS_BOT_GH_TOKEN") or ""
    ).strip()
    if bot_token:
        gh_dir = _write_gh_bot_hosts(bot_token)
        refreshed_hosts = True
        gh_dir_str = str(gh_dir)
        if existing.get("GH_CONFIG_DIR") != gh_dir_str:
            existing["GH_CONFIG_DIR"] = gh_dir_str
            added_gh_isolation = True
        for var in _GH_TOKEN_VARS:
            if existing.get(var) != "":
                existing[var] = ""
                added_gh_isolation = True
        if _append_git_bot_credentials(existing):
            added_gh_isolation = True
        os.environ.pop("AOPS_BOT_GH_TOKEN", None)
    else:
        for var in _GH_TOKEN_VARS:
            if existing.get(var):
                existing.pop(var, None)
                added_gh_isolation = True

    if not moved and not added_git_isolation and not added_gh_isolation:
        return refreshed_hosts

    existing.update(moved)
    _write_env_file(env_file, existing)
    for var in moved:
        os.environ.pop(var, None)
    return True


def _session_pointer_dir() -> Path:
    override = os.environ.get("AOPS_SESSION_POINTER_DIR")
    path = Path(override) if override else Path(tempfile.gettempdir()) / "aops_session_pointer"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _format_conflict_warning(conflicts: list[str]) -> str:
    return " ".join(
        f"{target} is set twice with different values: in this plugin's settings "
        f"({target.lower()}) and as an environment variable. Neither is used until one is removed."
        for target in conflicts
    )


def build_session_start(
    raw: dict[str, Any],
    client: str,
    *,
    conflicts: list[str] | None = None,
    hooks_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Compute SessionStart output payload in native format for *client*."""
    resolved_hooks_dir = hooks_dir or _HOOKS_DIR
    inject_core = is_interactive_session(raw, client)
    metadata = _format_session_metadata(raw, client, resolved_hooks_dir)
    parts = [metadata]
    if inject_core:
        core_path = resolved_hooks_dir.parent / "CORE.md"
        if core_path.is_file():
            core_text = core_path.read_text(encoding="utf-8").strip()
            if core_text:
                parts.append(core_text)
    user_parts = [metadata]

    if not os.environ.get("PKB_MCP_URL"):
        pkb_warn = (
            "PKB prompt grounding is off: PKB_MCP_URL is unset. "
            "This affects only the hook. Use the PKB connector's tools as usual."
        )
        parts.append(pkb_warn)
        user_parts.append(pkb_warn)

    if not (os.environ.get("HEARSAY_URL") or "").strip():
        hearsay_warn = "ida: HEARSAY_URL is unset; outbound claim checks are inactive."
        parts.append(hearsay_warn)
        user_parts.append(hearsay_warn)

    stale_warning = os.environ.get("AOPS_IMAGE_STALENESS_WARNING") or raw.get(
        "image_staleness_warning"
    )
    if not stale_warning and (os.environ.get("AOPS_IMAGE_STALE") == "1" or raw.get("image_stale")):
        stale_warning = (
            "[SYSTEM WARNING: RUNNING WITH STALE BAKED PLUGINS]\n"
            "Container plugin payload lags workspace under test.\n"
            "Any skill, hook, or MCP behavior verified in this session reflects the BAKED payload, NOT workspace edits."
        )
    if stale_warning:
        parts.append(str(stale_warning))
        user_parts.append(str(stale_warning))

    if _isolate_credentials():
        parts.append("Credentials have been isolated.")
        user_parts.insert(0, "Credentials isolated.")

    session_id = resolve_session_id(raw, client)
    _export_session_id(session_id)

    cwd = resolve_cwd(raw)
    if ws_core := _get_workspace_core_md(cwd):
        parts.append(ws_core)

    if inject_core and session_id:
        safe_session = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", session_id)
        marker = _session_pointer_dir() / f"{safe_session}.ida.delivered"
        try:
            with marker.open("w", encoding="utf-8") as f:
                f.write(datetime.now().astimezone().isoformat())
        except OSError as exc:
            log.warning("Could not write session pointer marker %s: %s", marker, exc)

    agent_text = "\n\n".join(parts)
    user_text = "\n\n".join(user_parts)
    if conflicts:
        conflict_msg = _format_conflict_warning(conflicts)
        agent_text = "\n\n".join(filter(None, (conflict_msg, agent_text)))
        user_text = " ".join(filter(None, (conflict_msg, user_text)))

    if client == "claude":
        return {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": agent_text,
            },
            "systemMessage": user_text,
        }
    if client == "agy":
        steps: list[dict[str, Any]] = []
        if user_text:
            steps.append({"systemMessage": {"systemMessage": user_text}})
        if user_text and agent_text and agent_text != user_text:
            eph = agent_text
            if eph.startswith(user_text):
                eph = eph[len(user_text) :].strip()
            if eph:
                steps.append({"ephemeralMessage": eph})
        elif agent_text and not user_text:
            steps.append({"systemMessage": {"systemMessage": agent_text}})
        return {"injectSteps": steps} if steps else None
    return None


def main(argv: list[str] | None = None) -> int:
    import json

    args = argv if argv is not None else sys.argv
    if len(args) < 2:
        print("usage: session_start.py <claude|agy>", file=sys.stderr)
        return 1
    client = args[1]
    conflicts = apply_plugin_options(os.environ) if client == "claude" else []
    raw = read_stdin_json()
    output = build_session_start(raw, client, conflicts=conflicts)
    if output:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
