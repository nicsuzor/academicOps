"""Minimal shared utilities for plugins/ida native hook scripts."""

from __future__ import annotations

import json
import os
import re
import sys
from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

_PLUGIN_OPTION_PREFIX = "CLAUDE_PLUGIN_OPTION_"
_TOKEN_ID_VAR = "CF_ACCESS_CLIENT_ID"
_TOKEN_SECRET_VAR = "CF_ACCESS_CLIENT_SECRET"

_PROC_ROOT = Path("/proc")
_MAX_PROC_ANCESTORS = 12

AGY_USER_REQUEST_RE = re.compile(r"<USER_REQUEST>\s*(.*)\s*</USER_REQUEST>", re.DOTALL)
_AGY_MESSAGE_RE = re.compile(
    r"\[Message\][^\n]*?\bsender=(\S+)[^\n]*?\bcontent=(.*?)\s*(?:</SYSTEM_MESSAGE>\s*)?$",
    re.DOTALL,
)

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
_PEER_PREAMBLE_RE = re.compile(
    r"^(?:Another Claude session sent a message:\s*)+",
    re.IGNORECASE,
)
_NON_CHANNEL_WRAPPER_RE = re.compile(
    r"^\s*<(?:"
    r"(?:cross-session-message|teammate-message|task-notification|subagent-handback|"
    r"agent-message|coordinator-relay|relay|handback|command-message|system-reminder|subagent_reminder|subagent-reminder)(?=[\s>/]|$)"
    r"|local-command-"
    r"|scheduled-"
    r")",
    re.IGNORECASE,
)
CHANNEL_PREFIX_RE = re.compile(r"^\s*<channel\b", re.IGNORECASE)
CLAUDE_TURN_CONTINUATION_RE = re.compile(
    r"^\s*<(?:task-notification|system-reminder)(?=[\s>/]|$)",
    re.IGNORECASE,
)


def has_non_channel_wrapper(text: str) -> bool:
    """Return True if text begins with a non-channel Claude wrapper or peer preamble."""
    return bool(_PEER_PREAMBLE_RE.match(text) or _NON_CHANNEL_WRAPPER_RE.match(text))


def apply_plugin_options(environ: MutableMapping[str, str]) -> list[str]:
    """Set each variable from CLAUDE_PLUGIN_OPTION_<KEY>, returning conflicting variable names."""
    conflicts: list[str] = []
    for name in sorted(environ):
        if not name.startswith(_PLUGIN_OPTION_PREFIX):
            continue
        option = environ[name].strip()
        if not option:
            continue
        target = name.removeprefix(_PLUGIN_OPTION_PREFIX)
        current = environ.get(target, "").strip()
        if current and current != option:
            environ[f"UNUSED_{target}"] = environ.pop(target).strip()
            conflicts.append(target)
        else:
            environ[target] = option
    return conflicts


def cf_access_headers() -> dict[str, str]:
    """Return Cloudflare Access HTTP headers only when both env vars are set."""
    cf_id = (os.environ.get(_TOKEN_ID_VAR) or "").strip()
    cf_secret = (os.environ.get(_TOKEN_SECRET_VAR) or "").strip()
    if cf_id and cf_secret:
        return {
            "CF-Access-Client-Id": cf_id,
            "CF-Access-Client-Secret": cf_secret,
        }
    return {}


def read_stdin_json() -> dict[str, Any]:
    """Read JSON object from stdin if non-interactive and valid, else empty dict."""
    if sys.stdin.isatty():
        return {}
    try:
        loaded = json.load(sys.stdin)
        return loaded if isinstance(loaded, dict) else {}
    except (json.JSONDecodeError, ValueError):
        return {}


def resolve_session_id(raw: dict[str, Any], client: str) -> str:
    """Resolve session identifier from client env vars first, then hook payload."""
    if client == "claude":
        env_sid = (
            os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CLAUDE_SESSION_ID") or ""
        ).strip()
        if env_sid:
            return env_sid
    elif client == "agy":
        env_sid = (os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or "").strip()
        if env_sid:
            return env_sid

    stdin_sid = (
        raw.get("session_id") or raw.get("conversationId") or raw.get("conversation_id") or ""
    )
    return str(stdin_sid).strip() if stdin_sid else ""


def resolve_cwd(raw: dict[str, Any]) -> str:
    """Resolve working directory from payload cwd or workspacePaths."""
    cwd = raw.get("cwd") or ""
    if not cwd:
        wp = raw.get("workspacePaths") or raw.get("workspace_paths")
        if isinstance(wp, (list, tuple)) and wp:
            cwd = str(wp[0]).strip()
        elif isinstance(wp, str) and wp.strip():
            cwd = wp.strip()
    return str(cwd)


def _parse_proc_ppid(stat_text: str) -> int:
    rparen = stat_text.rfind(")")
    if rparen == -1:
        return 0
    fields_after = stat_text[rparen + 1 :].split()
    if len(fields_after) < 2:
        return 0
    return int(fields_after[1])


def _extract_agent_flag(args: list[str]) -> str:
    for idx, arg in enumerate(args):
        if arg.startswith("--agent="):
            val = arg.split("=", 1)[1].strip()
            if val:
                return val
        elif arg == "--agent" and idx + 1 < len(args):
            val = args[idx + 1].strip()
            if val and not val.startswith("-"):
                return val
    return ""


def _agy_ancestor_agent_name() -> str:
    if not (_PROC_ROOT / "self" / "stat").is_file():
        return ""
    pid = os.getpid()
    visited: set[int] = set()
    for _ in range(_MAX_PROC_ANCESTORS):
        if pid <= 1 or pid in visited:
            break
        visited.add(pid)
        proc_dir = _PROC_ROOT / str(pid)
        try:
            raw_cmdline = (proc_dir / "cmdline").read_bytes()
        except (FileNotFoundError, ProcessLookupError):
            raw_cmdline = b""
        if raw_cmdline:
            args = [
                part.decode("utf-8", errors="replace")
                for part in raw_cmdline.rstrip(b"\x00").split(b"\x00")
            ]
            if args and args[0] and (args[0] == "agy" or args[0].endswith("/agy")):
                return _extract_agent_flag(args)
        try:
            stat_text = (proc_dir / "stat").read_text(encoding="utf-8", errors="replace")
        except (FileNotFoundError, ProcessLookupError):
            break
        if not stat_text:
            break
        ppid = _parse_proc_ppid(stat_text)
        if ppid <= 1:
            break
        pid = ppid
    return ""


def resolve_agent_type(raw: dict[str, Any], client: str) -> str:
    """Resolve agent type/name from payload fields, agy process ancestry, or env."""
    candidates = (
        raw.get("agent_type"),
        raw.get("agentType"),
        raw.get("agent_name"),
        raw.get("agentName"),
        raw.get("agent"),
        raw.get("subagent_type"),
        raw.get("subagentType"),
        raw.get("subagent_name"),
        raw.get("subagentName"),
    )
    for cand in candidates:
        if isinstance(cand, str) and cand.strip():
            return cand.strip()
    if client == "agy":
        anc = _agy_ancestor_agent_name()
        if anc:
            return anc
    for env_var in ("CLAUDE_AGENT_NAME", "AGY_AGENT_NAME", "AOPS_AGENT_NAME"):
        val = (os.environ.get(env_var) or "").strip()
        if val:
            return val
    return ""


def is_agent(agent_type: str | None, *targets: str) -> bool:
    """Check if agent_type matches any target agent names."""
    agent = (agent_type or "").strip().lower()
    if not agent:
        return False
    for target in targets:
        t = target.strip().lower()
        if not t:
            continue
        if (
            agent == t
            or agent.endswith(f":{t}")
            or agent in (f"{t}-prime", f"{t}_prime")
            or f":{t}:" in agent
        ):
            return True
    return False


def is_ida(agent_type: str | None) -> bool:
    """Return True when agent_type identifies Ida."""
    return is_agent(agent_type, "ida")


def is_interactive_session(raw: dict[str, Any], client: str) -> bool:
    """Return True for a session a user talks to: Ida, a crew container, or an unnamed session."""
    polecat_role = os.environ.get("POLECAT_ROLE", "").strip().lower()
    if polecat_role and polecat_role != "crew":
        return False

    agent_type = resolve_agent_type(raw, client)
    if agent_type and not is_ida(agent_type):
        return False
    if is_ida(agent_type):
        return True
    if polecat_role == "crew":
        return True

    container = os.environ.get("AOPS_POLECAT_CONTAINER", "").strip().lower()
    if container in {"1", "true", "yes"}:
        return False

    if any(
        os.environ.get(var, "").strip()
        for var in ("POLECAT_TARGET_TASK", "POLECAT_TASK", "AOPS_TASK_ID")
    ):
        return False

    return True


def is_session_start_or_harness_injection(content: str) -> bool:
    """True if a SYSTEM_MESSAGE is a SessionStart hook message or harness banner."""
    s = content.lower()
    return "injected by a sessionstart hook" in s or (
        "session:" in s and "host:" in s and "cwd:" in s
    )


def agy_arrival(content: str) -> str:
    """The report or direction an agy SYSTEM_MESSAGE delivers, or '' when it delivers none."""
    m = _AGY_MESSAGE_RE.search(content)
    if not m:
        return ""
    sender, body = m.group(1), m.group(2).strip()
    if sender == "system" or "/" in sender:
        return ""
    return body


def read_agy_entries(raw: dict[str, Any]) -> list[dict[str, Any]]:
    """Read merged agy transcript entries keyed by step_index."""
    raw_path = raw.get("transcript_path") or raw.get("transcriptPath") or ""
    if not raw_path:
        return []
    p = Path(str(raw_path))
    candidates: list[Path] = []
    if p.is_file():
        candidates.append(p)
    for alt_name in ("transcript.jsonl", "transcript_full.jsonl"):
        alt_path = p.parent / alt_name
        if alt_path.is_file() and alt_path not in candidates:
            candidates.append(alt_path)
    if not candidates:
        return []

    entries_by_index: dict[int, dict[str, Any]] = {}
    fallback_entries: list[dict[str, Any]] = []
    for path in candidates:
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(entry, dict):
                        continue
                    step_idx = entry.get("step_index")
                    if isinstance(step_idx, int):
                        existing = entries_by_index.get(step_idx)
                        if existing is None:
                            entries_by_index[step_idx] = entry
                        elif "content" in existing.get(
                            "truncated_fields", []
                        ) and "content" not in entry.get("truncated_fields", []):
                            entries_by_index[step_idx] = entry
                    else:
                        fallback_entries.append(entry)
        except OSError:
            continue

    if entries_by_index:
        return [entries_by_index[idx] for idx in sorted(entries_by_index.keys())]
    return fallback_entries


def _initial_agy_turn_entry(raw: dict[str, Any]) -> dict[str, Any] | None:
    for entry in read_agy_entries(raw):
        entry_type = entry.get("type")
        if entry_type == "USER_INPUT":
            return entry
        if entry_type == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            if is_session_start_or_harness_injection(content):
                continue
            return entry
    return None


def _has_subagent_marker(text: str) -> bool:
    return "<subagent_reminder>" in text or "invoked by a caller agent" in text


def is_agy_subagent(raw: dict[str, Any]) -> bool:
    """True if payload or agy transcript indicates a subagent conversation."""
    if (
        raw.get("caller_id")
        or raw.get("parent_conversation_id")
        or raw.get("is_subagent")
        or raw.get("caller_session")
    ):
        return True
    direct_prompt = raw.get("prompt")
    if isinstance(direct_prompt, dict):
        direct_prompt = direct_prompt.get("text") or direct_prompt.get("content") or ""
    if _has_subagent_marker(str(direct_prompt or "")):
        return True

    initial = _initial_agy_turn_entry(raw)
    if initial is not None:
        init_content = str(initial.get("content") or "")
        if _has_subagent_marker(init_content):
            return True
        if initial.get("type") == "SYSTEM_MESSAGE" and agy_arrival(init_content):
            return True
    return False
