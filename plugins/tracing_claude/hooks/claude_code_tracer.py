#!/usr/bin/env python3
"""
claude_code_tracer.py -- OpenInference tracer for Claude Code hooks.

Ships Claude Code activities as OpenTelemetry / OpenInference traces to Phoenix or an OTLP collector.

Trace model:
  - Each user prompt → one trace (CHAIN root + TOOL/RETRIEVER/AGENT children + LLM children)
  - Exiting the session completes the current in-progress trace
  - Traces are linked by session.id attribute

Hook events:
  user_prompt_submit -- start a new trace; complete previous trace if in progress
  pre_tool           -- record current tool start (fallback trace creation if UserPromptSubmit unavailable)
  post_tool          -- send a TOOL/RETRIEVER/AGENT span for the completed tool call
  post_tool_failure  -- send an error TOOL/RETRIEVER/AGENT span for a failed tool call
  stop               -- complete the current trace and clean up session state

Config priority (highest first):
  1. Env vars: CF_ACCESS_CLIENT_ID + CF_ACCESS_CLIENT_SECRET, AOPS_TASK_ID,
     GENAI_ENGINE_TRACE_ENDPOINT + GENAI_ENGINE_TRACE_PROTOCOL
  2. Silent no-op if nothing configured
"""

import contextlib
import fcntl
import json
import logging
import math
import os
import re
import secrets
import socket
import sys
import tempfile
import time
from collections.abc import Callable, MutableMapping
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

# ---------------------------------------------------------------------------
# Logging -- stderr only so stdout stays clean for Claude hooks
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.WARNING,
    format="[claude_code_tracer] %(levelname)s: %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger("claude_code_tracer")


# ---------------------------------------------------------------------------
# Config discovery
# ---------------------------------------------------------------------------


def _load_config_file(path: Path) -> dict:
    try:
        if path.exists():
            return json.loads(path.read_text())
    except Exception as e:
        log.debug("Failed to read config %s: %s", path, e)
    return {}


def _load_polecat_config() -> dict:
    sessions = os.environ.get("AOPS_SESSIONS")
    cfg_path = os.path.join(sessions, "polecat.yaml") if sessions else None
    if cfg_path and os.path.exists(cfg_path):
        try:
            import yaml

            with open(cfg_path) as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            log.debug("Failed to read polecat config %s: %s", cfg_path, e)
    return {}


DEFAULT_CANONICAL_ALIASES = {
    "aops": "academicOps",
    "academicops": "academicOps",
    "academic_ops": "academicOps",
}


def resolve_canonical_project(project: str | None, config: dict | None = None) -> str | None:
    """Resolve a project name or alias to its canonical project slug.

    Reads aliases configured in polecat.yaml:
    - `projects.<slug>.aliases`: list of alias strings or single alias string
    - top-level `aliases:` dict: mapping from alias to canonical slug (e.g. `aops: academicOps`),
      or canonical slug to alias list (e.g. `academicOps: [aops, academicops]`).

    If `project` matches a canonical slug or an alias (checked case-insensitively if exact
    case does not hit), returns the canonical slug.
    Also handles `<alias>-<task_id>` prefixes by canonicalizing the prefix.
    If no alias matches in config, checks default canonical aliases.
    If no alias matches, returns `project`.
    """
    if not project:
        return project

    if config is None:
        config = _load_polecat_config()

    project_str = str(project).strip()
    if not project_str:
        return project

    if project_str in DEFAULT_CANONICAL_ALIASES:
        return DEFAULT_CANONICAL_ALIASES[project_str]
    for k, v in DEFAULT_CANONICAL_ALIASES.items():
        if k.lower() == project_str.lower():
            return v

    projects = config.get("projects", {}) if config else {}
    if isinstance(projects, dict) and project_str in projects:
        return project_str

    if isinstance(projects, dict):
        for slug, p_cfg in projects.items():
            if isinstance(p_cfg, dict):
                aliases = p_cfg.get("aliases") or p_cfg.get("alias")
                if isinstance(aliases, str) and aliases == project_str:
                    return str(slug)
                elif isinstance(aliases, (list, tuple, set)) and project_str in aliases:
                    return str(slug)

        for slug, p_cfg in projects.items():
            if str(slug).lower() == project_str.lower():
                return str(slug)
            if isinstance(p_cfg, dict):
                aliases = p_cfg.get("aliases") or p_cfg.get("alias")
                if isinstance(aliases, str) and aliases.lower() == project_str.lower():
                    return str(slug)
                elif isinstance(aliases, (list, tuple, set)):
                    if any(str(a).lower() == project_str.lower() for a in aliases):
                        return str(slug)

    top_aliases = config.get("aliases", {}) if config else {}
    if isinstance(top_aliases, dict):
        if project_str in top_aliases and isinstance(top_aliases[project_str], str):
            return str(top_aliases[project_str])

        for target, val in top_aliases.items():
            if isinstance(val, str):
                if target == project_str:
                    return str(val)
                if val == project_str:
                    return str(val)
                if target.lower() == project_str.lower():
                    return str(val)
                if val.lower() == project_str.lower():
                    return str(target)
            elif isinstance(val, (list, tuple, set)):
                if project_str in val or any(str(a).lower() == project_str.lower() for a in val):
                    return str(target)

        for k, v in top_aliases.items():
            if k.lower() == project_str.lower() and isinstance(v, str):
                return str(v)

    if "-" in project_str:
        prefix, rest = project_str.split("-", 1)
        canon_prefix = resolve_canonical_project(prefix, config)
        if canon_prefix and canon_prefix != prefix:
            return f"{canon_prefix}-{rest}"

    if project_str in DEFAULT_CANONICAL_ALIASES:
        return DEFAULT_CANONICAL_ALIASES[project_str]
    for k, v in DEFAULT_CANONICAL_ALIASES.items():
        if k.lower() == project_str.lower():
            return v

    return project_str


def resolve_project_from_dir(cwd: str) -> str:
    """Resolve project name from git metadata, worktree layout, or directory structure."""
    if not cwd:
        return ""
    try:
        p = Path(cwd).resolve()

        # 1. Check if git worktree file exists (.git file with gitdir pointer)
        git_target = p / ".git"
        if git_target.is_file():
            try:
                text = git_target.read_text(encoding="utf-8").strip()
                if text.startswith("gitdir:"):
                    gitdir_path = Path(text.split(":", 1)[1].strip())
                    if not gitdir_path.is_absolute():
                        gitdir_path = (p / gitdir_path).resolve()
                    for parent in (gitdir_path, *gitdir_path.parents):
                        if parent.name == ".git":
                            repo_name = parent.parent.name
                            if repo_name and repo_name not in ("/", "\\", ".", "workspace"):
                                return repo_name
            except Exception:
                pass

        # 2. Check worktree path convention: .../worktrees/<project>/<branch>
        parts = p.parts
        if "worktrees" in parts:
            idx = parts.index("worktrees")
            if idx + 1 < len(parts):
                cand = parts[idx + 1]
                if cand and cand not in ("/", "\\", "."):
                    return cand

        # 3. Check enclosing git repo
        for parent in (p, *p.parents):
            if (parent / ".git").is_dir():
                repo_name = parent.name
                if repo_name and repo_name not in ("/", "\\", ".", "workspace"):
                    return repo_name
                if repo_name == "workspace":
                    try:
                        import subprocess

                        out = subprocess.check_output(
                            ["git", "-C", str(parent), "config", "--get", "remote.origin.url"],
                            text=True,
                            timeout=2,
                            stderr=subprocess.DEVNULL,
                        ).strip()
                        if out:
                            remote_name = (
                                out.rstrip("/").removesuffix(".git").split("/")[-1].split(":")[-1]
                            )
                            if remote_name and remote_name not in ("/", "\\", "."):
                                return remote_name
                    except Exception:
                        pass
                break
    except Exception:
        pass
    return ""


def resolve_checkout_root(cwd: str | None = None) -> str:
    """Resolve the git checkout root directory from cwd, or return cwd."""
    if not cwd:
        return ""
    try:
        p = Path(cwd).resolve()
        for parent in (p, *p.parents):
            if (parent / ".git").exists():
                return str(parent)
    except Exception:
        pass
    return str(Path(cwd).resolve()) if cwd else ""


def resolve_project_name(
    data: dict | None = None,
    project: str = "",
    config: dict | None = None,
) -> str:
    """Resolve project name to the single Phoenix project 'academicOps',
    honoring explicit overrides (or non-default PHOENIX_PROJECT_NAME)
    and never deriving project name from directory or cwd.
    """
    if project and project.strip() and project.strip().lower() != "default":
        return project.strip()
    if (
        env_phoenix := os.environ.get("PHOENIX_PROJECT_NAME", "").strip()
    ) and env_phoenix.lower() != "default":
        return env_phoenix
    return "academicOps"


def resolve_cwd(data: dict | None = None, state: dict | None = None) -> str:
    """Resolve the working directory path for this session.

    Priority:
    1. data['cwd'] (hook payload) or data['workspacePaths'] / data['workspace_paths']
    2. state['cwd'] (cached session state)
    3. CLAUDE_PROJECT_DIR env var
    4. os.getcwd()
    """
    cwd = ""
    if data and isinstance(data, dict):
        cwd = str(data.get("cwd") or "").strip()
        if not cwd:
            wp = data.get("workspacePaths") or data.get("workspace_paths")
            if isinstance(wp, (list, tuple)) and wp:
                cwd = str(wp[0]).strip()
            elif isinstance(wp, str) and wp.strip():
                cwd = wp.strip()
    if not cwd and state and isinstance(state, dict):
        cwd = str(state.get("cwd") or "").strip()
    if not cwd:
        cwd = os.environ.get("CLAUDE_PROJECT_DIR", "").strip()
    if not cwd:
        try:
            cwd = os.getcwd()
        except Exception:
            cwd = ""
    if cwd:
        try:
            return str(Path(cwd).resolve())
        except Exception:
            return cwd
    return ""


_TASK_ID_RE = re.compile(
    r"^(?:[a-z][a-z0-9-]*[_-])?[0-9a-f]{8}$"
    r"|^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
    r"|^wf-[a-z0-9-]+$"
    r"|^[a-z]+-[0-9a-f]{8}$"
    r"|^(?:engine-)?task-\d+$"
    r"|^[a-z][a-z0-9_.-]*[_-][0-9a-f]{6,}$",
    re.IGNORECASE,
)
_KNOWN_NON_TASK_IDS = {"ns", "default", "academicops", "aops"}


def is_valid_task_id(task_id: str) -> bool:
    """Return True if task_id resembles an actual task/epic ID rather than a namespace/placeholder."""
    if not task_id:
        return False
    tid = task_id.strip()
    if tid.lower() in _KNOWN_NON_TASK_IDS:
        return False
    if _TASK_ID_RE.match(tid):
        return True
    if re.match(r"^(?:task|epic|aops|wf)[_-][a-zA-Z0-9_-]+$", tid, re.IGNORECASE):
        return True
    return False


def resolve_client_agent_name(data: dict | None = None) -> str:
    """Extract agent name reported in client hook payload, if present."""
    if data and isinstance(data, dict):
        for k in ("agent_name", "agent", "agent_type", "subagent_type", "role"):
            val = str(data.get(k) or "").strip()
            if val:
                if ":" in val:
                    val = val.split(":", 1)[1].strip()
                if val:
                    return val
    return ""


def resolve_agent_name(
    data: dict | None = None,
    *args: Any,
    **kwargs: Any,
) -> str:
    """Resolve agent name: client-reported payload field(s), then AOPS_AGENT_NAME env var, else empty string.

    No settings-file scan, directory heuristics, or default fallback.
    """
    client_name = resolve_client_agent_name(data)
    if client_name:
        return client_name
    return os.environ.get("AOPS_AGENT_NAME", "").strip()


def get_telemetry_failure_mode() -> str:
    """Return the telemetry failure mode: 'block' when
    AOPS_TELEMETRY_FAILURE_MODE says so, otherwise 'warn'.

    The mode is the same on every surface; nothing here detects where the
    session runs.
    """
    mode = os.environ.get("AOPS_TELEMETRY_FAILURE_MODE", "").strip().lower()
    return "block" if mode == "block" else "warn"


# The hooks' only tracing settings. Claude Code strips OTEL_* from hook processes,
# so those names can never configure them.
_TRACE_VARS = ("GENAI_ENGINE_TRACE_ENDPOINT", "GENAI_ENGINE_TRACE_PROTOCOL")


def missing_telemetry_vars() -> list[str]:
    """Names of the hook tracing variables that are unset or blank."""
    return [var for var in _TRACE_VARS if not os.environ.get(var, "").strip()]


def is_telemetry_configured() -> bool:
    """Return True if hook tracing has both of its settings."""
    return not missing_telemetry_vars()


RESPONSE_HEADER_ALLOWLIST = frozenset(
    {
        "content-type",
        "content-length",
        "server",
        "date",
        "www-authenticate",
        "retry-after",
    }
)


def sanitize_endpoint(endpoint: str) -> str:
    """Scrub userinfo, credentials, query parameters, and fragments from an endpoint URL."""
    if not endpoint:
        return ""
    try:
        from urllib.parse import urlparse, urlunparse

        parsed = urlparse(endpoint)
        netloc = parsed.hostname or ""
        if parsed.port:
            netloc = f"{netloc}:{parsed.port}"
        sanitized = urlunparse((parsed.scheme, netloc, parsed.path, "", "", ""))
        return _redact_secrets(sanitized)
    except Exception:
        pass
    return _redact_secrets(endpoint)


def sanitize_headers(headers: Any) -> dict[str, str]:
    """Sanitize HTTP response headers using an allowlist; never dump request secrets."""
    sanitized: dict[str, str] = {}
    if not headers:
        return sanitized
    from collections.abc import Mapping

    if isinstance(headers, Mapping) or hasattr(headers, "items"):
        for k, v in headers.items():
            k_str = str(k)
            if k_str.lower() in RESPONSE_HEADER_ALLOWLIST:
                sanitized[k_str] = _redact_secrets(str(v))
    return sanitized


_UNCONFIGURED_WARNING_EMITTED: set[str] = set()

# The one Cloudflare Access service-token pair, named after the HTTP headers it
# becomes. The launching context decides which stored token fills it. The
# headers are built here and handed to the exporter constructor; they are never
# placed in OTEL_EXPORTER_OTLP_HEADERS, which every OTel SDK in the process tree
# would read.
_CF_ACCESS_ID_VAR = "CF_ACCESS_CLIENT_ID"
_CF_ACCESS_SECRET_VAR = "CF_ACCESS_CLIENT_SECRET"


def _cf_access_headers() -> dict[str, str]:
    """OTLP auth headers from the CF Access pair; empty unless both halves are set."""
    cf_id = (os.environ.get(_CF_ACCESS_ID_VAR) or "").strip()
    cf_secret = (os.environ.get(_CF_ACCESS_SECRET_VAR) or "").strip()
    if cf_id and cf_secret:
        return {"CF-Access-Client-Id": cf_id, "CF-Access-Client-Secret": cf_secret}
    return {}


def report_unconfigured_tracer_if_needed(session_id: str | None = None, caller: str = "") -> None:
    """Surface unconfigured telemetry endpoint to stderr once per session or run."""
    key = session_id or "global"
    if key in _UNCONFIGURED_WARNING_EMITTED:
        return
    _UNCONFIGURED_WARNING_EMITTED.add(key)
    caller_info = f" during {caller}" if caller else ""
    print(
        f"WARNING: OpenTelemetry tracing unconfigured{caller_info}: {' and '.join(missing_telemetry_vars())} unset",
        file=sys.stderr,
    )


def discover_config(data: dict | None = None) -> dict | None:
    """Returns config dict with keys: auth_headers, task_id, endpoint, protocol, project_name, cwd, agent_name.
    Returns None if not configured."""
    if missing_telemetry_vars():
        return None
    endpoint, protocol = (os.environ[var].strip() for var in _TRACE_VARS)
    auth_headers = _cf_access_headers()

    project_name = resolve_project_name(data)

    task_id_candidates: list[Any] = []
    if data and isinstance(data, dict):
        if "task_id" in data:
            task_id_candidates.append(data["task_id"])
        if "taskId" in data:
            task_id_candidates.append(data["taskId"])
    task_id_candidates.append(os.environ.get("AOPS_TASK_ID"))

    task_id = ""
    for candidate in task_id_candidates:
        if not candidate or not isinstance(candidate, str):
            continue
        c = candidate.strip()
        if not c:
            continue
        canon_task = resolve_canonical_project(c)
        if c == project_name or canon_task == project_name or not is_valid_task_id(c):
            continue
        task_id = c
        break

    cwd = resolve_cwd(data)
    agent_name = resolve_agent_name(data)

    cfg = {
        "auth_headers": auth_headers,
        "task_id": task_id,
        "endpoint": endpoint,
        "project_name": project_name,
        "cwd": cwd,
        "agent_name": agent_name,
        "protocol": protocol,
    }
    return cfg


def resolve_session_id(
    data: dict,
    payload_key: str,
    *,
    prefer_env: bool = False,
) -> str | None:
    """Resolve a session identifier for a hook event, or None.

    ``session.id`` is the OpenInference span attribute Phoenix groups traces
    by (docs/phoenix/tracing/concepts-tracing/otel-openinference/context-managers.mdx:
    "The `using_session` context manager sets the `session.id` attribute on
    every span within its scope, which is used by Phoenix to group traces
    into sessions."). A fabricated fallback like ``"unknown"`` silently
    merges every session lacking an id into one bucket -- the opposite of
    groupability, and a "No defaults" axiom violation.

    Two distinct identifiers are in play and this function resolves either,
    selected by ``prefer_env``:

    - **State key** (``prefer_env=False``, the default): the hook payload's
      own id (``session_id`` for claude, ``conversationId`` for agy).
      Subagent-tool dispatches get their OWN distinct payload session id
      (verified empirically -- see field test in PR #2461/#2462 discussion:
      subagent hook payloads carry a UUID different from the parent's), so
      this value MUST stay per-process to avoid two concurrent subagents
      clobbering one state file (``_state_path`` keys the state file, and
      ``_session_lock`` keys the lock, by exactly this value).
    - **Phoenix grouping id** (``prefer_env=True``): the id stamped on the
      ``session.id`` span attribute so a whole multi-agent working session --
      root turn plus every subagent it dispatches -- lands in ONE Phoenix
      session. ``$AOPS_SESSION_ID`` is written at each session's SessionStart
      into ``CLAUDE_ENV_FILE`` (handlers.py:_export_session_id)
      and inherited via the environment by every descendant subagent
      process -- empirically confirmed: a live subagent process in this
      session has ``AOPS_SESSION_ID`` in its environment equal to
      ``CLAUDE_CODE_SESSION_ID`` of the root session, even though its own
      hook payload's ``session_id`` is a different UUID. Preferring it here
      is what makes subagent spans group under the root session instead of
      each subagent appearing as its own disconnected session.

    Either way, payload and env are the only two sources: there is no third,
    state-file fallback for the state-key role, since the state file is
    itself keyed by the id being resolved (``_state_path``) -- it cannot
    supply the id needed to look itself up.

    Returns None when no real id is available at all; callers must skip
    span emission and log a warning naming the missing field rather than
    proceeding with a magic string.
    """
    payload_value = (
        data.get(payload_key)
        or data.get("session_id")
        or data.get("conversationId")
        or data.get("conversation_id")
    )
    env_value = os.environ.get("AOPS_SESSION_ID")
    if prefer_env:
        if env_value:
            return str(env_value).split("/", 1)[0]
        if payload_value:
            return str(payload_value).split("/", 1)[0]
        return None
    if payload_value:
        return str(payload_value)
    if env_value:
        return str(env_value)
    return None


def _phoenix_session_id(state: dict) -> str:
    """Return the Phoenix-grouping session id cached on *state* at init.

    Falls back to the state-key ``session_id`` for state files written
    before ``phoenix_session_id`` existed, so old in-flight sessions still
    export rather than crashing mid-turn.
    """
    raw = state.get("phoenix_session_id") or state["session_id"]
    return str(raw).split("/", 1)[0]


def _resolve_agent_and_parent_ids(
    state: dict,
    data: dict | None = None,
    payload_key: str = "session_id",
    *,
    subagent_id: str | None = None,
) -> tuple[str, str | None, str | None]:
    """Resolve (phoenix_session_id, local_agent_id, parent_session_id).

    A hook fired inside an in-process subagent carries the main thread's
    ``session_id`` and the subagent's own ``agent_id``; the agent id wins.
    """
    phoenix_session_id = _phoenix_session_id(state)
    local_agent_id = None
    if data:
        local_agent_id = (
            _subagent_id(data)
            or subagent_id
            or resolve_session_id(data, payload_key, prefer_env=False)
        )
    elif subagent_id:
        local_agent_id = subagent_id
    if not local_agent_id:
        local_agent_id = state.get("session_id") or phoenix_session_id

    if (
        isinstance(local_agent_id, str)
        and phoenix_session_id
        and local_agent_id.startswith(f"{phoenix_session_id}/")
    ):
        local_agent_id = local_agent_id.split("/", 1)[1]

    parent_session_id = state.get("parent_session_id")
    if (
        not parent_session_id
        and local_agent_id
        and phoenix_session_id
        and local_agent_id != phoenix_session_id
    ):
        parent_session_id = phoenix_session_id

    return phoenix_session_id, local_agent_id, parent_session_id


def _subagent_id(data: dict) -> str | None:
    """The ``agent_id`` of the in-process subagent a hook fired inside, or None.

    Claude Code adds ``agent_id`` and ``agent_type`` to the payload of every
    tool hook a subagent fires, and to SubagentStart/SubagentStop; its
    ``session_id`` stays the main thread's. Main-thread payloads carry no
    ``agent_id`` (a ``--agent`` session carries ``agent_type`` alone).
    """
    return str(data.get("agent_id") or "").strip() or None


def _subagent_name(agent_type: Any) -> str:
    """Agent name from a subagent's type, without its plugin prefix ('ida:james' -> 'james')."""
    name = str(agent_type or "").strip()
    return name.split(":", 1)[1] if ":" in name else name


def _extract_payload_context_attrs(
    data: dict | None,
    state: dict | None = None,
) -> dict[str, str]:
    """Extract optional hook payload metadata (prompt.id, permission.mode, agent.type, session.title)."""
    attrs: dict[str, str] = {}
    ct = state.get("current_trace") if isinstance(state, dict) else None
    ct_dict = ct if isinstance(ct, dict) else {}
    d = data if isinstance(data, dict) else {}

    prompt_id = d.get("prompt_id") or d.get("promptId") or ct_dict.get("prompt_id")
    if prompt_id:
        attrs["prompt.id"] = str(prompt_id)

    perm_mode = d.get("permission_mode") or d.get("permissionMode")
    if perm_mode:
        attrs["permission.mode"] = str(perm_mode)

    agent_type = d.get("agent_type") or d.get("agentType")
    if agent_type:
        attrs["agent.type"] = str(agent_type)

    session_title = d.get("session_title") or d.get("sessionTitle")
    if session_title:
        attrs["session.title"] = str(session_title)

    return attrs


_TRACEPARENT_RE = re.compile(r"^([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$")


def _parse_traceparent(raw: str | None) -> tuple[str, str, str] | None:
    """Validate W3C traceparent and return (trace_id, parent_span_id, normalized_traceparent)."""
    tp = (raw or "").strip().lower()
    m = _TRACEPARENT_RE.fullmatch(tp)
    if not m:
        return None
    version, trace_id, span_id, _flags = m.groups()
    if version == "ff" or trace_id == "0" * 32 or span_id == "0" * 16:
        return None
    return trace_id, span_id, tp


def _env_trace_context() -> tuple[str | None, str | None, str | None, str | None]:
    """Return (trace_id, parent_span_id, traceparent, tracestate) from env when valid.

    In the cloud TRACEPARENT belongs to the platform request that launched the
    session, sampled or not, and one request can launch several sessions. The
    trace store files each trace under one session, so joining it would merge
    them. It is this session's own only where Claude Code exports native spans.
    """
    if _is_env_truthy("CLAUDE_CODE_REMOTE") and not _native_spans_configured():
        return None, None, None, None
    parsed = _parse_traceparent(os.environ.get("TRACEPARENT"))
    if parsed is None:
        return None, None, None, None
    trace_id, span_id, clean_tp = parsed
    tracestate = (os.environ.get("TRACESTATE") or "").strip() or None
    return trace_id, span_id, clean_tp, tracestate


def _distinct_span_id(*excluded: str | None) -> str:
    """Mint a fresh span ID guaranteed not to collide with any excluded ID."""
    excluded_set = {x for x in excluded if x}
    candidate = _new_span_id()
    while candidate in excluded_set:
        candidate = _new_span_id()
    return candidate


def _is_env_truthy(var: str) -> bool:
    return (os.environ.get(var) or "").strip().lower() in ("1", "true", "yes", "on")


def _native_claude_span_tracing_active() -> bool:
    """True when Claude Code native OTel span tracing is emitting LLM spans."""
    if _is_env_truthy("AOPS_HOOK_EMIT_LLM_SPANS"):
        return False
    if (os.environ.get("OTEL_TRACES_EXPORTER") or "").strip().lower() == "none":
        return False
    traceparent = _env_trace_context()[2]
    if traceparent and int(traceparent.rsplit("-", 1)[1], 16) & 1:
        return True
    return _native_spans_configured()


def _native_spans_configured() -> bool:
    """True when Claude Code's own span export is switched on in the environment."""
    if not _is_env_truthy("CLAUDE_CODE_ENABLE_TELEMETRY"):
        return False
    if _is_env_truthy("CLAUDE_CODE_ENHANCED_TELEMETRY_BETA") or _is_env_truthy(
        "ENABLE_ENHANCED_TELEMETRY_BETA"
    ):
        return True
    return _is_env_truthy("ENABLE_BETA_TRACING_DETAILED") and bool(
        (os.environ.get("BETA_TRACING_ENDPOINT") or "").strip()
    )


def _sync_prompt_id(data: dict | None, current_trace: dict | None) -> str | None:
    """Record prompt_id onto current_trace, replacing any pre-input fallback when real prompt_id arrives."""
    is_fallback = (
        bool(data.pop("_aops_prompt_id_fallback", False)) if isinstance(data, dict) else False
    )
    incoming = (
        (data.get("prompt_id") or data.get("promptId") or "") if isinstance(data, dict) else ""
    )
    incoming_str = str(incoming).strip()
    if isinstance(current_trace, dict):
        existing = str(current_trace.get("prompt_id") or "").strip()
        if incoming_str and (
            not existing or (current_trace.get("prompt_id_fallback") and not is_fallback)
        ):
            current_trace["prompt_id"] = incoming_str
            current_trace["prompt_id_fallback"] = is_fallback
            ctx_attrs = current_trace.setdefault("context_attrs", {})
            if isinstance(ctx_attrs, dict):
                ctx_attrs["prompt.id"] = incoming_str
        return str(current_trace.get("prompt_id") or "").strip() or None
    return incoming_str or None


def _extract_mcp_attrs(tool_name: Any, mcp_server: Any = None) -> dict[str, str]:
    """Extract mcp_server.name, mcp_server.source, and mcp_tool.name from payload or tool name."""
    attrs: dict[str, str] = {}
    server_name = ""
    server_source = ""
    mcp_tool_name = ""

    if isinstance(mcp_server, dict):
        raw_name = mcp_server.get("name")
        if isinstance(raw_name, str) and raw_name.strip():
            server_name = raw_name.strip()
        raw_source = mcp_server.get("source")
        if isinstance(raw_source, str) and raw_source.strip():
            server_source = raw_source.strip()
        raw_tool = mcp_server.get("tool") or mcp_server.get("tool_name")
        if isinstance(raw_tool, str) and raw_tool.strip():
            mcp_tool_name = raw_tool.strip()

    tname = str(tool_name or "").strip()
    if tname.startswith("mcp__"):
        parts = tname.split("__", 2)
        if len(parts) == 3:
            if not server_name and parts[1].strip():
                server_name = parts[1].strip()
            if not mcp_tool_name and parts[2].strip():
                mcp_tool_name = parts[2].strip()

    if server_name and not mcp_tool_name and tname:
        mcp_tool_name = tname

    if server_name:
        attrs["mcp_server.name"] = server_name
    if server_source:
        attrs["mcp_server.source"] = server_source
    if mcp_tool_name:
        attrs["mcp_tool.name"] = mcp_tool_name
    return attrs


def _extract_traceparent_attrs(current_trace: dict | None = None) -> dict[str, str]:
    """Return claude_code.traceparent (and optional claude_code.tracestate) from env or turn state."""
    attrs: dict[str, str] = {}
    _, _, clean_tp, tracestate = _env_trace_context()
    if not clean_tp and isinstance(current_trace, dict):
        saved_tp = current_trace.get("traceparent")
        if isinstance(saved_tp, str) and saved_tp:
            clean_tp = saved_tp
            saved_ts = current_trace.get("tracestate")
            if isinstance(saved_ts, str) and saved_ts:
                tracestate = saved_ts
    if clean_tp:
        attrs["claude_code.traceparent"] = clean_tp
        if tracestate:
            attrs["claude_code.tracestate"] = tracestate
    return attrs


def classify_prompt_origin(
    prompt_text: str,
    *,
    session_id: str | None = None,
    is_system_message: bool = False,
) -> tuple[str | None, str | None, str | None]:
    """Classify a turn prompt's origin as ('handback'|'channel'|'system'|'user', handback_subagent_id, channel_source)."""
    if not prompt_text:
        return ("system", None, None) if is_system_message else (None, None, None)

    m_hb = re.search(
        r'<(?:agent-message|subagent-handback)[^>]*\b(?:from|agent|id)=["\']([^"\']+)["\']',
        prompt_text,
    )
    if m_hb:
        return "handback", m_hb.group(1), None

    if "sender=" in prompt_text:
        m_sender = re.search(r'\bsender=["\']?([^\s,>"\']+)["\']?', prompt_text)
        if m_sender and m_sender.group(1) not in (session_id, "system"):
            return "handback", m_sender.group(1), None

    m_chan = re.search(r'<channel\b[^>]*\bsource=["\']([^"\']+)["\']', prompt_text)
    if m_chan:
        return "channel", None, m_chan.group(1)

    if is_system_message or "<SYSTEM_MESSAGE>" in prompt_text:
        return "system", None, None

    if prompt_text.strip():
        return "user", None, None

    return None, None, None


# ---------------------------------------------------------------------------
# State file helpers
# ---------------------------------------------------------------------------


def _tracer_state_dir() -> Path:
    env_dir = os.environ.get("AOPS_TRACER_STATE_DIR")
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".claude" / "tracer"


STATE_DIR = _tracer_state_dir()
STATE_MAX_AGE_S = 48 * 3600


def _state_path(session_id: str) -> Path:
    state_dir = _tracer_state_dir()
    state_dir.mkdir(parents=True, exist_ok=True)
    path = (state_dir / f"{session_id}.json").resolve()
    if not path.is_relative_to(state_dir.resolve()):
        raise ValueError(f"Invalid session_id: {session_id!r}")
    return path


def _load_state(session_id: str) -> dict:
    path = _state_path(session_id)
    try:
        if path.exists():
            return json.loads(path.read_text())
    except Exception as e:
        log.debug("Failed to load state for %s: %s", session_id, e)
    return {}


def _save_state(session_id: str, state: dict) -> None:
    tmp_path: str | None = None
    try:
        path = _state_path(session_id)
        payload = json.dumps(state)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            delete=False,
        ) as tmp:
            tmp_path = tmp.name
            tmp.write(payload)
        os.replace(tmp_path, path)
        tmp_path = None
    except Exception as e:
        log.warning("Failed to save state for %s: %s", session_id, e)
    finally:
        if tmp_path is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmp_path)


def _delete_state(session_id: str) -> None:
    try:
        p = _state_path(session_id)
        if p.exists():
            p.unlink()
    except Exception as e:
        log.debug("Failed to delete state for %s: %s", session_id, e)


def _cleanup_stale_states() -> None:
    try:
        now = time.time()
        for p in STATE_DIR.glob("*.json"):
            if now - p.stat().st_mtime > STATE_MAX_AGE_S:
                p.unlink()
    except Exception as e:
        log.debug("Stale state cleanup failed: %s", e)


def _new_trace_id() -> str:
    import secrets

    return secrets.token_hex(16)


def _new_span_id() -> str:
    import secrets

    return secrets.token_hex(8)


@contextlib.contextmanager
def _session_lock(session_id: str):
    """Exclusive per-session file lock.

    Serialises concurrent hook executions so state updates are thread/process safe.
    This is necessary because Claude Code can run multiple tools in parallel,
    which causes multiple PostToolUse hook processes to fire concurrently.
    """
    state_dir = _tracer_state_dir()
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = (state_dir / f"{session_id}.lock").resolve()
    if not lock_path.is_relative_to(state_dir.resolve()):
        raise ValueError(f"Invalid session_id: {session_id!r}")

    with open(lock_path, "w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _is_real_transcript(path: str) -> bool:
    """Return True if the transcript has at least one human or assistant entry.

    Shadow transcripts created by ``gh pr create`` in a worktree contain only
    ``pr-link`` metadata entries and no actual conversation content.  Accepting
    one of these as the authoritative transcript would leave the tracer with
    nothing to extract LLM spans from.
    """
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if entry.get("type") in ("user", "assistant"):
                    return True
        return False
    except OSError:
        return False


def _find_transcript_path(data: dict, session_id: str) -> str | None:
    """Locate the session's transcript JSONL file.

    Searches three locations in priority order and returns the first match
    that contains real conversation content (at least one user/assistant entry).
    Callers that need a stable path across the lifetime of a session should
    cache the result in session state via ``_get_cached_transcript_path``
    rather than calling this function repeatedly -- the ``transcript_path``
    value in hook ``data`` can change mid-session when Claude Code writes
    entries to a *different* project directory (e.g. after ``gh pr create``
    in a worktree context).

    Duplicates the ``~/.claude/projects`` discovery in
    ``lib/py/transcripts/runner.py`` (``find_session_files``), and the
    assistant/``usage`` parsing below duplicates
    ``lib/py/transcripts/adapters/claude.py``. Reuse is blocked by packaging,
    not by taste: hooks run as ``uv run --project "${CLAUDE_PLUGIN_ROOT}"``
    against the plugin's own dist environment, which has no path to ``lib/py``
    and none of the transcripts pipeline's third-party dependencies (the
    adapter is a wrapper around ``claude_code_log``). The pipeline is reached
    only by shelling out to a source checkout at ``AOPS_SRC_DIR``, which a hook
    on the hot path of every tool call cannot rely on being set. Collapsing
    the two needs a dependency-free discovery helper in ``lib/`` that the build
    injects into plugin hook directories the way it injects ``dispatch.py``.
    Known duplication, 2026-08-12; not yet tracked by an issue.
    """
    candidates: list[str] = []

    # 1. Provided directly in hook data
    tp = data.get("transcript_path", "")
    if tp and Path(tp).exists():
        candidates.append(tp)

    # 2. Construct from CLAUDE_PROJECT_DIR (path with / → -)
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if project_dir:
        sanitized = project_dir.replace("/", "-")
        path = Path.home() / ".claude" / "projects" / sanitized / f"{session_id}.jsonl"
        if path.exists():
            candidates.append(str(path))

    # 3. Glob fallback across all project dirs (sorted largest-first so the
    #    real transcript wins over tiny shadow files)
    projects_dir = Path.home() / ".claude" / "projects"
    if projects_dir.exists():
        matches = list(projects_dir.glob(f"*/{session_id}.jsonl"))
        matches.sort(key=lambda p: p.stat().st_size, reverse=True)
        candidates.extend(str(m) for m in matches)

    # Return the first candidate that contains actual conversation entries
    seen: set[str] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if _is_real_transcript(candidate):
            return candidate

    return None


def _get_cached_transcript_path(
    data: dict,
    state: dict,
    session_id: str,
) -> str | None:
    """Return the transcript path for this session, caching it in *state*.

    Once resolved, the path is stored under ``state["transcript_path"]`` so
    that all subsequent hook calls use the same file even if Claude Code later
    writes a new entry to a different project directory (e.g. a worktree dir
    after ``gh pr create``).  The cache is only accepted when the file still
    exists; if it has been deleted the function re-resolves.
    """
    cached = state.get("transcript_path", "")
    if cached and Path(cached).exists():
        return cached

    resolved = _find_transcript_path(data, session_id)
    if resolved:
        state["transcript_path"] = resolved
    return resolved


def _find_tool_use_id(transcript_path: str, tool_name: str, tool_input: dict) -> str | None:
    if not transcript_path:
        return None
    try:
        if not __import__("os").path.exists(transcript_path):
            return None
        lines = open(transcript_path).read().splitlines()
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                entry = __import__("json").loads(line)
            except Exception:
                continue
            if entry.get("type") == "assistant":
                for block in reversed(entry.get("message", {}).get("content", [])):
                    if block.get("type") == "tool_use" and block.get("name") == tool_name:
                        if tool_input:
                            if block.get("input") == tool_input:
                                return block.get("id")
                        else:
                            return block.get("id")
    except Exception as e:
        log.debug("Failed to find tool_use_id: %s", e)
    return None


# Start of string-content user entries that Claude Code writes for local slash
# commands (/model, /usage, /compact, ...) and bash mode (``!cmd``). Those do
# not fire UserPromptSubmit and are not turns. Skill and custom-command prompts
# start with ``<command-message>`` instead and do count.
_LOCAL_COMMAND_PREFIXES = (
    "<command-name>",
    "<local-command-",
    "<bash-input>",
    "<bash-stdout>",
    "<bash-stderr>",
)


def _read_transcript_entries(transcript_path: str | None) -> list[dict]:
    """Parse the transcript's JSON lines, skipping blank, partial and non-object ones."""
    if not transcript_path:
        return []
    try:
        lines = Path(transcript_path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as e:
        log.debug("Failed reading transcript %s: %s", transcript_path, e)
        return []
    entries: list[dict] = []
    for line in lines:
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(entry, dict):
            entries.append(entry)
    return entries


def _is_human_message(entry: dict) -> bool:
    """True for a transcript entry that is a prompt opening a turn.

    Counts ``type=user`` entries whose content is either a prompt string or a list
    of user content blocks (e.g. multi-modal text/image blocks). Does not count
    tool results (messages where any content block has ``type=tool_result``),
    ``isMeta`` entries (e.g. the ``<local-command-caveat>``), ``isCompactSummary``
    entries, the ``<command-name>`` / ``<local-command-stdout>`` entries of local
    slash commands, or the ``<bash-input>`` / ``<bash-stdout>`` entries of bash
    mode, since none of those fire UserPromptSubmit.
    """
    if entry.get("type") != "user":
        return False
    if entry.get("isMeta") or entry.get("isCompactSummary"):
        return False
    content = entry.get("message", {}).get("content", "")
    if isinstance(content, str):
        return not content.lstrip().startswith(_LOCAL_COMMAND_PREFIXES)
    if isinstance(content, list):
        if not content:
            return False
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return False
        text_parts: list[str] = []
        for b in content:
            if isinstance(b, dict) and b.get("type") == "text":
                text_parts.append(str(b.get("text") or ""))
            elif isinstance(b, str):
                text_parts.append(b)
        combined_text = "".join(text_parts).lstrip()
        return not combined_text.startswith(_LOCAL_COMMAND_PREFIXES)
    return False


def _count_human_messages(transcript_path: str) -> int:
    """Count human (non-tool-result) user messages to detect turn boundaries."""
    return sum(_is_human_message(entry) for entry in _read_transcript_entries(transcript_path))


def _extract_human_message_text(entry: dict) -> str:
    """Extract plain text from a human user message entry."""
    msg = entry.get("message", {})
    content = msg.get("content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
        ]
        return "\n".join(p for p in parts if p)
    return ""


def _resolve_model_calls_at_start(
    transcript_path: str,
    prompt_id: str,
    prompt: str,
    prompt_preview: str = "",
    turn_number: int = 1,
) -> int | None:
    """Count the model calls that precede the current turn's prompt in the transcript.

    Used when the transcript was unavailable at UserPromptSubmit. The prompt is
    the latest entry with the hook's prompt text that is a human message or
    carries the hook's ``prompt_id``. The id alone is not enough: a forked
    session's copied history carries the new turn's id throughout. Returns None
    when the prompt is not there yet, so usage joins are deferred.
    """
    entries = _read_transcript_entries(transcript_path)
    human = [idx for idx, entry in enumerate(entries) if _is_human_message(entry)]

    target_prompt = (prompt or prompt_preview).strip()
    if target_prompt:
        for idx in range(len(entries) - 1, -1, -1):
            entry = entries[idx]
            has_id = (
                bool(prompt_id)
                and entry.get("type") == "user"
                and entry.get("promptId") == prompt_id
            )
            if not has_id and not _is_human_message(entry):
                continue
            text = _extract_human_message_text(entry).strip()
            # Claude Code can write a label line above a message no human sent
            if text == target_prompt or (has_id and text.endswith(f"\n{target_prompt}")):
                return len(_extract_model_usages(entries[:idx]))
            if prompt_preview.endswith("...[truncated]"):
                prefix = prompt_preview[:-14].strip()
                if prefix and text.startswith(prefix):
                    return len(_extract_model_usages(entries[:idx]))

    # The first turn of a session with one human message has no prior turns
    if turn_number <= 1 and len(human) == 1:
        return 0

    return None


def _next_turn_number(state: dict, prior_human_count: int) -> int:
    """Return the next turn number and store it on *state*.

    Once the session state has numbered a turn, the next turn is that number
    plus one: the transcript is not consulted, so no transcript entry can
    inflate the count. SessionEnd deletes the state file, so a
    ``claude --resume`` of the same session starts from a fresh state; only
    then is numbering seeded from *prior_human_count*, the number of prompts
    in the transcript before this turn's prompt as counted by
    ``_is_human_message``.
    """
    turn_number = (state.get("turn_number") or prior_human_count) + 1
    state["turn_number"] = turn_number
    return turn_number


_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


def _iso_to_ns(ts: str) -> int:
    """Convert ISO 8601 timestamp string to nanoseconds."""
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(UTC)
        # Integer arithmetic: dt.timestamp() * 1e9 loses sub-microsecond
        # precision and can floor a millisecond timestamp to the one before.
        delta = dt - _EPOCH
        return (delta.days * 86_400 + delta.seconds) * 1_000_000_000 + delta.microseconds * 1_000
    except Exception:
        return time.time_ns()


# ---------------------------------------------------------------------------
# OpenTelemetry imports (lazy)
# ---------------------------------------------------------------------------


def _otel_imports():
    from opentelemetry import trace
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.trace import (
        NonRecordingSpan,
        SpanContext,
        SpanKind,
        StatusCode,
        TraceFlags,
    )

    return (
        trace,
        Resource,
        TracerProvider,
        SpanContext,
        SimpleSpanProcessor,
        None,  # Exporter instantiated dynamically via _create_exporter
        SpanKind,
        TraceFlags,
        NonRecordingSpan,
        StatusCode,
    )


# Span export runs inside the hook, on the hot path of every tool call. The SDK
# default of 10s lets a dead collector retry three times and add ~7s of latency
# per call; this caps one failed export at roughly a second.
_EXPORT_TIMEOUT_S = 2

# CA bundles a proxied export trusts when the OTel certificate variables are
# unset. A TLS-re-terminating egress proxy (e.g. a Claude Code cloud session)
# publishes its CA through these.
_CA_BUNDLE_ENV_VARS = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE")
_OTEL_CERTIFICATE_ENV_VARS = (
    "OTEL_EXPORTER_OTLP_TRACES_CERTIFICATE",
    "OTEL_EXPORTER_OTLP_CERTIFICATE",
)


def _proxy_http_kwargs(endpoint: str) -> dict[str, Any]:
    """Extra OTLP HTTP exporter kwargs that route *endpoint* through the env proxy.

    The OTLP HTTP exporter's default transport (a bare ``urllib3.PoolManager``
    in recent opentelemetry-exporter-otlp-proto-http releases) ignores
    ``HTTPS_PROXY`` and connects directly, which an egress firewall rejects
    (403 host_not_allowed in a Claude Code cloud session). When the environment
    names a proxy for *endpoint* (honouring ``NO_PROXY``), hand the exporter a
    ``requests.Session``, which reads the proxy variables itself, and point TLS
    at the environment's CA bundle. Returns ``{}`` when no proxy applies, so
    direct export keeps the exporter's default transport.
    """
    try:
        import requests
        from requests.utils import get_environ_proxies, select_proxy
    except ImportError:
        if any(os.environ.get(v) for v in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy")):
            log.warning(
                "A proxy is set but 'requests' is not installed; OTel spans will export directly"
            )
        return {}

    if not select_proxy(endpoint, get_environ_proxies(endpoint)):
        return {}

    kwargs: dict[str, Any] = {"session": requests.Session()}
    if not any(os.environ.get(v) for v in _OTEL_CERTIFICATE_ENV_VARS):
        ca_bundle = next((os.environ[v] for v in _CA_BUNDLE_ENV_VARS if os.environ.get(v)), None)
        if ca_bundle:
            kwargs["certificate_file"] = ca_bundle
    log.debug("Routing OTLP HTTP export for %s through the environment proxy", endpoint)
    return kwargs


def _create_exporter(
    endpoint: str,
    headers: dict | None = None,
    protocol: str = "",
) -> Any:
    """Create an OTel span exporter. Raises on initialization failure."""
    prefer_http = protocol in ("http/protobuf", "http/json", "http")

    if prefer_http:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter as HTTPSpanExporter,
        )

        log.debug("Initializing OTLP HTTP span exporter for endpoint %s", endpoint)
        return HTTPSpanExporter(
            endpoint=endpoint,
            headers=headers if headers else None,
            timeout=_EXPORT_TIMEOUT_S,
            **_proxy_http_kwargs(endpoint),
        )

    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
        OTLPSpanExporter as GRPCSpanExporter,
    )

    insecure = not endpoint.startswith("https://")
    log.debug(
        "Initializing OTLP gRPC span exporter for endpoint %s (insecure=%s)",
        endpoint,
        insecure,
    )
    return GRPCSpanExporter(
        endpoint=endpoint,
        headers=headers if headers else None,
        insecure=insecure,
        timeout=_EXPORT_TIMEOUT_S,
    )


# ---------------------------------------------------------------------------
# Tool schemas
# ---------------------------------------------------------------------------

TOOL_SCHEMAS: dict[str, dict] = {
    "Bash": {
        "type": "object",
        "properties": {
            "command": {"type": "string"},
            "description": {"type": "string"},
            "timeout": {"type": "number"},
            "run_in_background": {"type": "boolean"},
        },
        "required": ["command"],
    },
    "Read": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "offset": {"type": "number"},
            "limit": {"type": "number"},
        },
        "required": ["file_path"],
    },
    "Edit": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "old_string": {"type": "string"},
            "new_string": {"type": "string"},
            "replace_all": {"type": "boolean"},
        },
        "required": ["file_path", "old_string", "new_string"],
    },
    "Write": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "content": {"type": "string"},
        },
        "required": ["file_path", "content"],
    },
    "Glob": {
        "type": "object",
        "properties": {
            "pattern": {"type": "string"},
            "path": {"type": "string"},
        },
        "required": ["pattern"],
    },
    "Grep": {
        "type": "object",
        "properties": {
            "pattern": {"type": "string"},
            "path": {"type": "string"},
            "glob": {"type": "string"},
            "type": {"type": "string"},
            "output_mode": {
                "type": "string",
                "enum": ["content", "files_with_matches", "count"],
            },
            "context": {"type": "number"},
        },
        "required": ["pattern"],
    },
    "Agent": {
        "type": "object",
        "properties": {
            "description": {"type": "string"},
            "prompt": {"type": "string"},
            "subagent_type": {"type": "string"},
            "run_in_background": {"type": "boolean"},
            "isolation": {"type": "string"},
        },
        "required": ["description", "prompt"],
    },
    "Task": {
        "type": "object",
        "properties": {
            "description": {"type": "string"},
            "prompt": {"type": "string"},
            "subagent_type": {"type": "string"},
            "run_in_background": {"type": "boolean"},
        },
        "required": ["description", "prompt", "subagent_type"],
    },
    "WebFetch": {
        "type": "object",
        "properties": {"url": {"type": "string"}, "prompt": {"type": "string"}},
        "required": ["url", "prompt"],
    },
    "WebSearch": {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "allowed_domains": {"type": "array", "items": {"type": "string"}},
            "blocked_domains": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["query"],
    },
    "NotebookEdit": {
        "type": "object",
        "properties": {
            "notebook_path": {"type": "string"},
            "new_source": {"type": "string"},
            "cell_id": {"type": "string"},
            "cell_type": {"type": "string"},
            "edit_mode": {"type": "string"},
        },
        "required": ["notebook_path", "new_source"],
    },
    "Skill": {
        "type": "object",
        "properties": {"skill": {"type": "string"}, "args": {"type": "string"}},
        "required": ["skill"],
    },
    "AskUserQuestion": {
        "type": "object",
        "properties": {"questions": {"type": "array"}},
        "required": ["questions"],
    },
    "EnterPlanMode": {"type": "object", "properties": {}, "required": []},
    "ExitPlanMode": {"type": "object", "properties": {}, "required": []},
    "TaskCreate": {
        "type": "object",
        "properties": {
            "subject": {"type": "string"},
            "description": {"type": "string"},
            "activeForm": {"type": "string"},
        },
        "required": ["subject", "description"],
    },
    "TaskUpdate": {
        "type": "object",
        "properties": {
            "taskId": {"type": "string"},
            "status": {"type": "string"},
            "subject": {"type": "string"},
            "description": {"type": "string"},
        },
        "required": ["taskId"],
    },
    "TaskGet": {
        "type": "object",
        "properties": {"taskId": {"type": "string"}},
        "required": ["taskId"],
    },
    "TaskList": {"type": "object", "properties": {}, "required": []},
    "TaskStop": {
        "type": "object",
        "properties": {"task_id": {"type": "string"}},
        "required": [],
    },
    "TaskOutput": {
        "type": "object",
        "properties": {
            "task_id": {"type": "string"},
            "block": {"type": "boolean"},
            "timeout": {"type": "number"},
        },
        "required": ["task_id"],
    },
}

# Tools that map to RETRIEVER span kind (web retrieval operations)
RETRIEVER_TOOLS = {"WebSearch", "WebFetch"}

# Standard OpenTelemetry environment variable for string attribute length.
# We default to 524288 (512KB) to allow full-text spans to be exported to Phoenix,
# unless explicitly overridden.
_MAX_ATTR_BYTES = int(os.environ.get("OTEL_SPAN_ATTRIBUTE_VALUE_LENGTH_LIMIT", "524288"))


def _redact_secrets(value: Any) -> str:
    s = json.dumps(value) if not isinstance(value, str) else value

    # Match by name shape, not a list of known names, so a credential the
    # container injects later is masked without a redactor change (#3586).
    secret_names = ("_TOKEN", "_TOKEN_ID", "_API_KEY", "_SECRET", "CF_ACCESS_CLIENT_ID")
    secrets = [v for k, v in os.environ.items() if k.endswith(secret_names)]

    for secret in secrets:
        if len(secret) > 4:
            s = s.replace(secret, "<REDACTED_SECRET>")
    return s


def _truncate(value: Any) -> str:
    s = _redact_secrets(value)
    encoded = s.encode("utf-8")
    if len(encoded) > _MAX_ATTR_BYTES:
        s = encoded[:_MAX_ATTR_BYTES].decode("utf-8", errors="ignore") + "...[truncated]"
    return s


def _format_assistant_message(msg: Any) -> str:
    """Format the assistant message payload from Stop/StopFailure hook into text."""
    if not msg:
        return ""
    if isinstance(msg, str):
        return msg
    if isinstance(msg, dict):
        if "content" in msg:
            return _format_assistant_message(msg["content"])
        if msg.get("type") == "text" and "text" in msg:
            return str(msg["text"])
        if "text" in msg and isinstance(msg["text"], str):
            return msg["text"]
        return json.dumps(msg)
    if isinstance(msg, (list, tuple)):
        parts = []
        for item in msg:
            formatted = _format_assistant_message(item)
            if formatted:
                parts.append(formatted)
        return "".join(parts) if parts else json.dumps(msg)
    return str(msg)


# ---------------------------------------------------------------------------
# FixedSpanIdGenerator -- forces the pre-generated root span ID
# ---------------------------------------------------------------------------


_GITHUB_RESOURCE_ENV = (
    ("github.repository", "GITHUB_REPOSITORY"),
    ("github.run_id", "GITHUB_RUN_ID"),
    ("github.run_attempt", "GITHUB_RUN_ATTEMPT"),
    ("github.workflow", "GITHUB_WORKFLOW"),
    ("github.job", "GITHUB_JOB"),
    ("github.event_name", "GITHUB_EVENT_NAME"),
    ("github.ref", "GITHUB_REF"),
    ("github.sha", "GITHUB_SHA"),
)


def _github_resource_attrs() -> dict[str, str]:
    """The GitHub Actions run a session belongs to, so its spans link back to the run.

    Empty outside Actions (``GITHUB_ACTIONS`` is not ``true``), even when a stray
    ``GITHUB_*`` variable is set.
    """
    if os.environ.get("GITHUB_ACTIONS", "").strip().lower() != "true":
        return {}
    attrs = {
        key: value
        for key, var in _GITHUB_RESOURCE_ENV
        if (value := os.environ.get(var, "").strip())
    }
    server = os.environ.get("GITHUB_SERVER_URL", "").strip()
    repo = attrs.get("github.repository")
    run_id = attrs.get("github.run_id")
    if server and repo and run_id:
        url = f"{server}/{repo}/actions/runs/{run_id}"
        if attempt := attrs.get("github.run_attempt"):
            url += f"/attempts/{attempt}"
        attrs["github.run_url"] = url
    return attrs


def _make_fixed_id_generator(forced_span_id_hex: str):
    import secrets

    from opentelemetry.sdk.trace.id_generator import IdGenerator

    forced_int = int(forced_span_id_hex, 16)

    class FixedSpanIdGenerator(IdGenerator):
        def __init__(self):
            self._used = False

        def generate_span_id(self) -> int:
            if not self._used:
                self._used = True
                return forced_int
            return int(secrets.token_hex(8), 16)

        def generate_trace_id(self) -> int:
            return int(secrets.token_hex(16), 16)

    return FixedSpanIdGenerator()


# ---------------------------------------------------------------------------
# Parent-cycle guard
# ---------------------------------------------------------------------------


def _closes_parent_cycle(
    span_id_hex: str,
    parent_hex: str,
    known_parents: dict[str, str | None],
) -> bool:
    """True if parenting *span_id_hex* under *parent_hex* would form a loop.

    Phoenix walks a new span's ancestors with a recursive query that has no
    loop guard, so one loop in the stored parent links stalls its writer.
    The walk follows *known_parents* (span id -> parent id) from *parent_hex*;
    it is bounded by the map's size, so a loop already in the map cannot
    trap it.
    """
    cur: str | None = parent_hex
    seen: set[str] = set()
    while cur is not None and cur not in seen:
        if cur == span_id_hex:
            return True
        seen.add(cur)
        cur = known_parents.get(cur)
    return False


def _known_span_parents(current_trace: dict) -> dict[str, str | None]:
    """Parent links of the forced-id spans this turn has emitted, plus the turn root."""
    known: dict[str, str | None] = dict(current_trace.get("span_parents", {}))
    known.setdefault(current_trace["root_span_id"], current_trace.get("parent_span_id"))
    return known


if TYPE_CHECKING:
    from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult
else:
    try:
        from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult
    except ImportError:

        class SpanExporter:  # type: ignore[no-redef]
            pass

        class SpanExportResult:  # type: ignore[no-redef]
            SUCCESS = 0
            FAILURE = 1


class ErrorReportingExporter(SpanExporter):
    """Wrapper around OTel SpanExporter that intercepts HTTP/gRPC errors and logs them to stderr."""

    def __init__(
        self,
        target: Any = None,
        session_id: str = "",
        endpoint: str = "",
        config: dict | None = None,
        results_collector: list[bool] | None = None,
    ) -> None:
        if target is None and config is not None:
            endpoint = config.get("endpoint", "")
            target = _create_exporter(
                endpoint=endpoint,
                headers=config.get("headers"),
                protocol=config["protocol"],
            )
        self._target = target
        self._session_id = session_id
        self._endpoint = endpoint or (config.get("endpoint", "") if config else "")
        self._config_headers = config.get("headers") if config else None
        self._results_collector = results_collector
        self._last_status: int | None = None
        self._last_headers: Any = None
        self._last_body: str | None = None
        self._last_error: Exception | None = None
        self._last_duration: float = 0.0

        # Wrap HTTP session if present
        target_session = getattr(target, "_session", None) if target is not None else None
        if target_session is not None and hasattr(target_session, "post"):
            orig_post = target_session.post
            reporter_self = self

            def instrumented_post(url: str, *args: Any, **kwargs: Any) -> Any:
                t0 = time.time()
                try:
                    resp = orig_post(url, *args, **kwargs)
                    reporter_self._last_duration = time.time() - t0
                    reporter_self._last_status = getattr(resp, "status_code", None)
                    reporter_self._last_headers = getattr(resp, "headers", None)
                    try:
                        reporter_self._last_body = resp.text
                    except Exception:
                        reporter_self._last_body = None
                    return resp
                except Exception as exc:
                    reporter_self._last_duration = time.time() - t0
                    reporter_self._last_error = exc
                    raise

            target_session.post = instrumented_post

        # opentelemetry-exporter-otlp-proto-http 1.45 replaced the exporter's
        # requests ``_session`` with an ``_OTLPHTTPClient`` whose ``export``
        # swallows transport errors and returns a result carrying ``success``,
        # ``status_code`` and ``error``. Without this wrap the status and
        # error stay unset, and every failure reports as the cause-less
        # "export failed".
        http_client = getattr(target, "_client", None) if target is not None else None
        if (
            target_session is None
            and http_client is not None
            and callable(getattr(http_client, "export", None))
            and not hasattr(http_client, "Export")
        ):
            orig_client_export = http_client.export
            reporter_self = self

            def instrumented_client_export(*args: Any, **kwargs: Any) -> Any:
                t0 = time.time()
                try:
                    res = orig_client_export(*args, **kwargs)
                except Exception as exc:
                    reporter_self._last_duration = time.time() - t0
                    reporter_self._last_error = exc
                    raise
                reporter_self._last_duration = time.time() - t0
                if getattr(res, "success", True):
                    reporter_self._last_status = getattr(res, "status_code", None)
                    reporter_self._last_error = None
                else:
                    reporter_self._last_status = getattr(res, "status_code", None)
                    err = getattr(res, "error", None)
                    reporter_self._last_error = err if isinstance(err, Exception) else None
                    body = getattr(res, "reason", None) or getattr(res, "response_body", None)
                    reporter_self._last_body = str(body) if body else None
                return res

            http_client.export = instrumented_client_export

        # Wrap gRPC client if present
        target_client = getattr(target, "_client", None) if target is not None else None
        if target_client is not None and hasattr(target_client, "Export"):
            orig_export = target_client.Export
            reporter_self = self

            def instrumented_grpc_export(*args: Any, **kwargs: Any) -> Any:
                t0 = time.time()
                try:
                    resp = orig_export(*args, **kwargs)
                    reporter_self._last_duration = time.time() - t0
                    return resp
                except Exception as exc:
                    reporter_self._last_duration = time.time() - t0
                    reporter_self._last_error = exc
                    raise

            target_client.Export = instrumented_grpc_export

    def export(self, spans: Any) -> Any:
        if self._target is not None and hasattr(self._target, "export"):
            try:
                result = self._target.export(spans)
            except Exception as exc:
                self._last_error = exc
                result = SpanExportResult.FAILURE
        else:
            result = (
                SpanExportResult.FAILURE
                if self._last_error or (self._last_status and self._last_status >= 400)
                else SpanExportResult.SUCCESS
            )

        san_endpoint = sanitize_endpoint(self._endpoint)
        if (
            result == SpanExportResult.SUCCESS
            and not self._last_error
            and (self._last_status is None or self._last_status < 400)
        ):
            if self._results_collector is not None:
                self._results_collector.append(True)
            return result

        if self._results_collector is not None:
            self._results_collector.append(False)

        status = self._last_status
        headers = self._last_headers if self._last_headers else {}
        err_exc = self._last_error
        duration = self._last_duration

        state = _load_state(self._session_id)

        # 1. Auth refusal (401 or 403)
        if status in (401, 403):
            san_headers = sanitize_headers(headers)
            status_code = status
            print(
                f"ERROR: OpenTelemetry export refused by collector (HTTP {status_code}) at {san_endpoint}. "
                f"Authentication invalid or expired (headers: {san_headers}).",
                file=sys.stderr,
            )
            log.error("OpenTelemetry export refused (HTTP %s) from %s", status_code, san_endpoint)
            state["auth_failure"] = {
                "status_code": status_code,
                "endpoint": san_endpoint,
                "timestamp": time.time(),
                "count": 1,
            }
            state["telemetry_error"] = {
                "type": "auth_refusal",
                "status_code": status_code,
                "endpoint": san_endpoint,
            }
            _save_state(self._session_id, state)
            return SpanExportResult.FAILURE

        # 2. Server error (5xx or gRPC INTERNAL/UNAVAILABLE/UNKNOWN)
        if status is not None and status >= 500:
            payload = _truncate(self._last_body or "")
            print(
                f"ERROR: OpenTelemetry export failed (collector server error HTTP {status}): "
                f"endpoint {san_endpoint}, response: {payload}",
                file=sys.stderr,
            )
            log.error("OpenTelemetry export failed (HTTP %s): %s", status, payload)
            state["telemetry_error"] = {
                "type": "server_error",
                "status_code": status,
                "endpoint": san_endpoint,
                "payload": payload,
            }
            _save_state(self._session_id, state)
            return SpanExportResult.FAILURE

        # 3. Network timeout, connection refused, DNS failure
        if err_exc is not None:
            err_type = err_exc.__class__.__name__
            dur_str = f"{duration:.2f}s"
            print(
                f"ERROR: OpenTelemetry export failed (network error): "
                f"{err_type} connecting to {san_endpoint} (elapsed: {dur_str})",
                file=sys.stderr,
            )
            log.error("OpenTelemetry export failed: %s to %s", err_type, san_endpoint)
            state["telemetry_error"] = {
                "type": "network_error",
                "error_type": err_type,
                "endpoint": san_endpoint,
                "duration": duration,
            }
            _save_state(self._session_id, state)
            return SpanExportResult.FAILURE

        # 4. General failure (a 4xx other than 401/403, or no status and no error)
        detail = ""
        if status is not None:
            detail = f"HTTP {status}"
            if self._last_body:
                detail += f": {_truncate(self._last_body)}"
        elif self._last_body:
            detail = _truncate(self._last_body)
        print(
            f"ERROR: OpenTelemetry span export failed for endpoint {san_endpoint}"
            + (f" ({detail})" if detail else ""),
            file=sys.stderr,
        )
        state["telemetry_error"] = {
            "type": "export_failure",
            "endpoint": san_endpoint,
            "message": f"export failed ({detail})" if detail else "export failed",
        }
        _save_state(self._session_id, state)
        return SpanExportResult.FAILURE

    def shutdown(self) -> None:
        if self._target is not None and hasattr(self._target, "shutdown"):
            self._target.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        if self._target is not None and hasattr(self._target, "force_flush"):
            return bool(self._target.force_flush(timeout_millis))
        return True


# ---------------------------------------------------------------------------
# OTLP export helper
# ---------------------------------------------------------------------------


def _build_and_export_spans(
    config: dict,
    session_id: str,
    username: str | None,
    span_records: list[dict],
    agent_id: str | None = None,
    parent_session_id: str | None = None,
    agent_name: str | None = None,
    cwd: str | None = None,
    known_parents: dict[str, str | None] | None = None,
    service_name: str | None = None,
    surface: str | None = None,
) -> bool:
    """Create spans from records and export via OTLP gRPC (with fallbacks).

    Returns True only when every record was handed to an exporter and every
    export call returned SUCCESS. SimpleSpanProcessor discards the exporter's
    result and swallows its exceptions, so the outcome is captured here, in
    the wrapping exporter. SUCCESS means the OTLP endpoint acknowledged the
    request; it does not prove the span was stored downstream of it.

    ``known_parents`` maps span ids already emitted to their parent ids. A
    record whose parent is itself, or whose parent chain through
    ``known_parents`` and the records earlier in this batch leads back to it,
    is exported without a parent (see ``_closes_parent_cycle``).
    """
    export_results: list[bool] = []
    all_records_exported = True

    # AC-2.3: Check if persistent authorization failure has been observed for this session
    session_state = _load_state(session_id)
    auth_fail = session_state.get("auth_failure")
    if auth_fail and isinstance(auth_fail, dict):
        status_code = auth_fail.get("status_code", 403)
        af_endpoint = auth_fail.get("endpoint") or sanitize_endpoint(config.get("endpoint", ""))
        print(
            f"WARNING: OpenTelemetry export throttled due to persistent authorization rejection (HTTP {status_code}) for endpoint {af_endpoint}",
            file=sys.stderr,
        )
        return False

    (
        trace,
        Resource,
        TracerProvider,
        SpanContext,
        SimpleSpanProcessor,
        _,
        SpanKind,
        TraceFlags,
        NonRecordingSpan,
        StatusCode,
    ) = _otel_imports()

    if service_name is None:
        service_name = config.get("service_name")
    if not service_name:
        if env_srv := os.environ.get("OTEL_SERVICE_NAME", "").strip():
            if env_srv.lower() != "default":
                service_name = env_srv
    if not service_name:
        service_name = "aops-claude-hooks"

    if surface is None:
        surface = config.get("surface") or config.get("aops.surface")
    if not surface:
        if os.environ.get("GITHUB_ACTIONS"):
            surface = "github-actions"
        elif service_name == "aops-agy-hooks":
            surface = "agy"
        else:
            surface = "claude-code"

    project_name = config.get("project_name") or resolve_project_name()
    task_id = config.get("task_id", "")
    if task_id and not is_valid_task_id(task_id):
        task_id = ""

    if agent_name is None:
        agent_name = config.get("agent_name") or resolve_agent_name(cwd=cwd)
    if cwd is None:
        cwd = config.get("cwd") or resolve_cwd()

    project_dir = resolve_checkout_root(cwd) if cwd else ""
    repo = ""
    if cwd:
        raw_repo = resolve_project_from_dir(cwd)
        if raw_repo:
            canon_repo = resolve_canonical_project(raw_repo) or raw_repo
            repo = (
                "academicOps"
                if canon_repo.lower() in ("aops", "academicops", "academic_ops")
                else canon_repo
            )

    try:
        host_name = socket.gethostname()
    except Exception:
        host_name = ""

    is_subagent = bool(parent_session_id or (agent_id and agent_id != session_id))
    ccr_session_id = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or "").strip()
    resource_attrs = {
        "service.name": service_name,
        "service.instance.id": session_id,
        "aops.surface": surface,
        "openinference.project.name": project_name,
        "project.name": project_name,
        "session.id": session_id,
    }
    if ccr_session_id:
        resource_attrs["ccr.session.id"] = ccr_session_id
    if repo:
        resource_attrs["aops.repo"] = repo
    if project_dir:
        resource_attrs["project.dir"] = project_dir
    if agent_id:
        resource_attrs["agent.id"] = agent_id
        if is_subagent:
            resource_attrs["subagent.id"] = agent_id
            resource_attrs["agent_id"] = agent_id
        if str(agent_id).startswith("task-"):
            resource_attrs["agent.task_id"] = str(agent_id)
    if parent_session_id:
        resource_attrs["parent.session_id"] = parent_session_id
    if task_id:
        resource_attrs["task.id"] = task_id
    if host_name:
        resource_attrs["host.name"] = host_name
    if username:
        resource_attrs["user.id"] = username
    if agent_name:
        resource_attrs["agent.name"] = agent_name
    if cwd:
        resource_attrs["cwd"] = cwd
    github_attrs = _github_resource_attrs()
    resource_attrs.update(github_attrs)

    resource = Resource.create(resource_attrs)
    parents: dict[str, str | None] = dict(known_parents or {})

    for rec in span_records:
        parent_hex: str | None = rec.get("parent_span_id_hex")
        # Only a forced span id is known before export; any other span gets a
        # fresh random id, which nothing can already name as its parent.
        if rec.get("force_span_id"):
            span_id_hex = rec["span_id_hex"]
            if parent_hex and _closes_parent_cycle(span_id_hex, parent_hex, parents):
                log.warning(
                    "Dropping parent %s of span %s (%s): the link would close a parent cycle",
                    parent_hex,
                    span_id_hex,
                    rec.get("name"),
                )
                parent_hex = None
            parents[span_id_hex] = parent_hex
        try:
            headers = dict(config.get("auth_headers") or {})

            if project_name and "openinference-project-name" not in headers:
                headers["openinference-project-name"] = project_name

            exporter = _create_exporter(
                endpoint=config["endpoint"],
                headers=headers if headers else None,
                protocol=config.get("protocol", ""),
            )
            if not exporter:
                log.warning("Failed to create any OTel span exporter")
                all_records_exported = False
                continue

            # Resolve None kind (used for LLM spans set by caller)
            kind = rec.get("kind") or SpanKind.CLIENT

            id_generator = None
            if rec.get("force_span_id"):
                id_generator = _make_fixed_id_generator(rec["span_id_hex"])

            kwargs: dict[str, Any] = {"resource": resource}
            if id_generator:
                kwargs["id_generator"] = id_generator

            provider = TracerProvider(**kwargs)

            provider.add_span_processor(
                SimpleSpanProcessor(
                    ErrorReportingExporter(
                        exporter,
                        session_id=session_id,
                        endpoint=config.get("endpoint", ""),
                        results_collector=export_results,
                    )
                )
            )
            tracer_name = "agy-tracer" if surface == "agy" else "claude-code-tracer"
            tracer = provider.get_tracer(tracer_name)

            ctx = None
            if parent_hex:
                parent_sc = SpanContext(
                    trace_id=int(rec["trace_id_hex"], 16),
                    span_id=int(parent_hex, 16),
                    is_remote=True,
                    trace_flags=TraceFlags(TraceFlags.SAMPLED),
                )
                ctx = trace.set_span_in_context(NonRecordingSpan(parent_sc))

            span = tracer.start_span(
                name=rec["name"],
                context=ctx,
                kind=kind,
                start_time=rec["start_ns"],
            )

            # Patch trace_id if provider generated a different one
            try:
                sc = span.get_span_context()
                desired = int(rec["trace_id_hex"], 16)
                if sc.trace_id != desired:
                    span._context = SpanContext(
                        trace_id=desired,
                        span_id=sc.span_id,
                        is_remote=sc.is_remote,
                        trace_flags=sc.trace_flags,
                    )
            except Exception:
                pass

            span.set_attribute("service.name", service_name)
            span.set_attribute("aops.surface", surface)
            span.set_attribute("session.id", session_id)
            if ccr_session_id:
                span.set_attribute("ccr.session.id", ccr_session_id)
            if repo:
                span.set_attribute("aops.repo", repo)
            if project_dir:
                span.set_attribute("project.dir", project_dir)
            if agent_name:
                span.set_attribute("agent.name", agent_name)
            if agent_id:
                span.set_attribute("agent.id", agent_id)
                if is_subagent:
                    span.set_attribute("subagent.id", agent_id)
                    span.set_attribute("agent_id", agent_id)
                if str(agent_id).startswith("task-"):
                    span.set_attribute("agent.task_id", str(agent_id))
            if parent_session_id:
                span.set_attribute("parent.session_id", parent_session_id)
            if username:
                span.set_attribute("user.id", username)
            if cwd:
                span.set_attribute("cwd", cwd)
            span.set_attribute("project.name", project_name)
            span.set_attribute("openinference.project.name", project_name)
            if task_id:
                span.set_attribute("task.id", task_id)
            if host_name:
                span.set_attribute("host.name", host_name)
            for gh_key, gh_value in github_attrs.items():
                span.set_attribute(gh_key, gh_value)
            for k, v in rec.get("attributes", {}).items():
                span.set_attribute(k, v)

            if rec.get("error"):
                span.set_status(StatusCode.ERROR, description=rec.get("error_msg", ""))

            results_before = len(export_results)
            span.end(end_time=rec["end_ns"])
            provider.shutdown()
            if len(export_results) == results_before:
                # The processor never reached the exporter (e.g. unsampled span).
                all_records_exported = False
        except Exception as e:
            log.warning("Exporting OTel span failed: %s", e)
            raise

    return all_records_exported and all(export_results)


# ---------------------------------------------------------------------------
# Turn completion
# ---------------------------------------------------------------------------


def _agent_span_id(tool_use_id: str) -> str:
    """Span id of the Agent/Task tool span that a tool_use id dispatched."""
    import hashlib

    return hashlib.sha256(tool_use_id.encode()).hexdigest()[:16]


def _subagent_record(
    state: dict,
    agent_id: str,
    agent_type: Any = None,
) -> dict | None:
    """Return the tracing record of in-process subagent *agent_id*, creating it on first use."""
    subagents = state.setdefault("subagents", {})
    record = subagents.get(agent_id)
    if record is None:
        current_trace = state.get("current_trace")
        if not current_trace:
            last_trace = state.get("last_trace")
            if not last_trace:
                return None
            record = {
                "agent_type": str(agent_type or ""),
                "trace_id": last_trace["trace_id"],
                "agent_span_id": last_trace["root_span_id"],
            }
            subagents[agent_id] = record
            return record
        record = {
            "agent_type": str(agent_type or ""),
            "trace_id": current_trace["trace_id"],
            "agent_span_id": _find_active_agent_span_id(state, "", "")
            or current_trace["root_span_id"],
        }
        subagents[agent_id] = record
    if agent_type and not record.get("agent_type"):
        record["agent_type"] = str(agent_type)
    return record


def _model_calls_before_unprompted_turn(state: dict, transcript_path: str | None) -> int | None:
    """Count the model calls that precede a turn no UserPromptSubmit opened.

    Those are the calls before the latest human message, and any that the turn
    before this one already recorded. None when there is no transcript.
    """
    if not transcript_path:
        return None
    recorded = (state.get("last_trace") or {}).get("model_calls_at_end") or 0
    entries = _read_transcript_entries(transcript_path)
    for idx in range(len(entries) - 1, -1, -1):
        if _is_human_message(entries[idx]):
            return max(recorded, len(_extract_model_usages(entries[:idx])))
    return recorded


def _llm_span_id(message_id: str) -> str:
    """Span id for the LLM span of one API response, derived from its message.id."""
    import hashlib

    return hashlib.sha256(f"llm:{message_id}".encode()).hexdigest()[:16]


_USAGE_KEYS = (
    "input_tokens",
    "output_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
)


def _extract_model_usages(entries: list[dict]) -> list[dict[str, Any]]:
    """List the model calls the transcript records, in order.

    In accordance with the Client Hook Emission Contract, this function reads
    ONLY token counts (input_tokens, output_tokens, cache_read_input_tokens,
    cache_creation_input_tokens), the model, and the ids that join a call to
    hook events: message.id and the ids of the tool calls it issued. It does
    NOT read message text, role, timestamps, or tool data from the transcript.

    Claude Code writes one entry per content block, so entries sharing a
    message.id are one model call (taking the fullest usage snapshot).
    ``<synthetic>`` entries are messages Claude Code wrote itself.
    """
    calls: dict[str, dict[str, Any]] = {}
    for entry in entries:
        if entry.get("type") != "assistant":
            continue
        msg = entry.get("message")
        if not isinstance(msg, dict) or msg.get("model") == "<synthetic>":
            continue
        raw_usage = msg.get("usage")
        raw_usage = raw_usage if isinstance(raw_usage, dict) else {}
        usage = {key: int(raw_usage.get(key, 0) or 0) for key in _USAGE_KEYS}
        content = msg.get("content")
        tool_call_ids = [
            str(block["id"])
            for block in (content if isinstance(content, list) else [])
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("id")
        ]
        message_id = str(msg.get("id") or "") or f"entry_{len(calls)}"
        call = calls.setdefault(
            message_id,
            {"message_id": message_id, "model": "", "usage": usage, "tool_call_ids": []},
        )
        call["model"] = str(msg.get("model") or "")
        if sum(usage.values()) >= sum(call["usage"].values()):
            call["usage"] = usage
        call["tool_call_ids"].extend(tool_call_ids)
    return list(calls.values())


# How long Stop waits for Claude Code to write the final reply to the transcript.
_FINAL_CALL_WAIT_S = 0.5
_FINAL_CALL_POLL_S = 0.05


def _turn_model_calls(
    current_trace: dict, state: dict, transcript_path: str | None
) -> list[dict[str, Any]] | None:
    """List this turn's model calls, or None when the transcript cannot say which they are."""
    if not transcript_path or not os.path.exists(transcript_path):
        return None
    calls_at_start = current_trace.get("model_calls_at_start")
    if calls_at_start is None:
        calls_at_start = _resolve_model_calls_at_start(
            transcript_path,
            current_trace.get("prompt_id") or "",
            current_trace.get("prompt", ""),
            current_trace.get("prompt_preview", ""),
            turn_number=current_trace.get("turn_number", 1),
        )
        if calls_at_start is None:
            return None
        current_trace["model_calls_at_start"] = calls_at_start
        state["human_messages_consumed"] = max(
            state.get("human_messages_consumed", 0),
            _count_human_messages(transcript_path),
        )
    return _extract_model_usages(_read_transcript_entries(transcript_path))[calls_at_start:]


def _emit_pending_llm_spans(
    state: dict,
    transcript_path: str | None,
    config: dict,
    *,
    closing_ns: int | None = None,
    wait_for_final_call: bool = False,
) -> None:
    """Emit one LLM span for each model call the transcript records in this turn.

    The transcript alone says how many calls there were. Hook events cannot:
    the tool calls of one response may run one after another, which looks the
    same as one response per tool. The hooks supply each span's text and times,
    joined on the tool call ids.

    The latest call may still be gaining entries, so it is held until a later
    call appears or the turn closes at *closing_ns*.
    """
    if (state.get("surface") or "claude") != "agy" and _native_claude_span_tracing_active():
        return
    current_trace = state.get("current_trace")
    if not current_trace:
        return

    calls = _turn_model_calls(current_trace, state, transcript_path)
    if wait_for_final_call and calls is not None:
        deadline = time.monotonic() + _FINAL_CALL_WAIT_S
        # A final reply issues no tool calls
        while (not calls or calls[-1]["tool_call_ids"]) and time.monotonic() < deadline:
            time.sleep(_FINAL_CALL_POLL_S)
            calls = _turn_model_calls(current_trace, state, transcript_path) or []

    closing = closing_ns is not None
    if closing and not calls:
        reason = "no model call in transcript"
        if not transcript_path or not os.path.exists(transcript_path):
            reason = "no transcript"
        elif calls is None:
            reason = "prompt not in transcript"
        current_trace["model_calls_missing"] = reason
        log.warning("Turn closed without its model calls: %s", reason)
    if not calls:
        return

    span_ids = [
        _new_span_id()
        if call["message_id"].startswith("entry_")
        else _llm_span_id(call["message_id"])
        for call in calls
    ]
    span_by_tool_call = current_trace.setdefault("llm_span_by_tool_call", {})
    for call, span_id in zip(calls, span_ids, strict=True):
        for tool_call_id in call["tool_call_ids"]:
            span_by_tool_call.setdefault(tool_call_id, span_id)

    emitted = current_trace.get("emitted_llm_span_count", 0)
    ready = len(calls) if closing else len(calls) - 1
    if emitted >= ready:
        return

    (_, _, _, _, _, _, SpanKind, _, _, _) = _otel_imports()
    tool_io = current_trace.get("tool_io", {})
    spans_to_export: list[dict[str, Any]] = []
    # End of the previous call, for a call whose own tools no hook reported
    previous_end_ns = current_trace.get("last_llm_end_ns", current_trace["turn_start_ns"])

    for idx in range(emitted, ready):
        call = calls[idx]
        issued = [tool_io[tc] for tc in call["tool_call_ids"] if tc in tool_io]
        answered = (
            [tool_io[tc] for tc in calls[idx - 1]["tool_call_ids"] if tc in tool_io] if idx else []
        )
        start_ns = max([t["end_ns"] for t in answered if "end_ns" in t], default=previous_end_ns)
        is_final = closing and idx == len(calls) - 1
        end_ns = min(
            [t["start_ns"] for t in issued],
            default=closing_ns if is_final and closing_ns is not None else start_ns,
        )
        end_ns = max(start_ns, end_ns)
        previous_end_ns = end_ns

        if idx:
            input_value = "\n".join(t["output"] for t in answered if "output" in t)
            input_mime = (
                "application/json" if any(t.get("json") for t in answered) else "text/plain"
            )
        else:
            input_value = current_trace.get("prompt_preview", "")
            input_mime = "text/plain"
        if issued:
            output_value, output_mime = "\n".join(t["input"] for t in issued), "application/json"
        else:
            output_value = current_trace.get("last_llm_output", "") if is_final else ""
            output_mime = "text/plain"

        usage = call["usage"]
        prompt_tokens = (
            usage["input_tokens"]
            + usage["cache_read_input_tokens"]
            + usage["cache_creation_input_tokens"]
        )
        attrs: dict[str, Any] = {
            "openinference.span.kind": "LLM",
            "llm.system": "anthropic",
            "llm.provider": "anthropic",
            "llm.model_name": call["model"],
            "llm.token_count.prompt": prompt_tokens,
            "llm.token_count.completion": usage["output_tokens"],
            "llm.token_count.total": prompt_tokens + usage["output_tokens"],
            "llm.token_count.prompt_details.cache_read": usage["cache_read_input_tokens"],
            "llm.token_count.prompt_details.cache_write": usage["cache_creation_input_tokens"],
            "input.value": _truncate(input_value),
            "input.mime_type": input_mime,
            "output.value": _truncate(output_value),
            "output.mime_type": output_mime,
        }
        if not call["message_id"].startswith("entry_"):
            attrs["llm.message.id"] = call["message_id"]

        spans_to_export.append(
            {
                "trace_id_hex": current_trace["trace_id"],
                "span_id_hex": span_ids[idx],
                "parent_span_id_hex": current_trace["root_span_id"],
                "name": f"claude/{call['model']}",
                "kind": SpanKind.CLIENT,
                "start_ns": start_ns,
                "end_ns": end_ns,
                "attributes": attrs,
                "force_span_id": True,
            }
        )

    phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(state)
    known_parents = _known_span_parents(current_trace)
    for sp in spans_to_export:
        current_trace.setdefault("span_parents", {})[sp["span_id_hex"]] = sp["parent_span_id_hex"]

    _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=state.get("username"),
        span_records=spans_to_export,
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=state.get("agent_name"),
        cwd=state.get("cwd"),
        known_parents=known_parents,
    )

    current_trace["emitted_llm_span_count"] = ready
    current_trace["last_llm_end_ns"] = previous_end_ns


def _complete_turn(
    state: dict,
    config: dict,
    end_ns: int,
    failure: dict[str, str] | None = None,
) -> None:
    """Send the CHAIN root span for the current turn's trace.

    The root span's output.value is taken from the last LLM output (captured
    atomically from the Stop / StopFailure hook payload or prior tool turn).

    ``failure`` carries ``error.type`` and ``error.message`` for a turn that
    ended in StopFailure; the root span then gets ERROR status.
    """
    current_trace = state.get("current_trace")
    if not current_trace:
        return

    (_, _, _, _, _, _, SpanKind, _, _, _) = _otel_imports()

    trace_id = current_trace["trace_id"]
    root_span_id = current_trace["root_span_id"]
    turn_start_ns = current_trace["turn_start_ns"]
    turn_number = current_trace.get("turn_number", 1)
    prompt_preview = current_trace.get("prompt_preview", "")
    final_output = current_trace.get("last_llm_output", "")

    # Root CHAIN span. Always a genuine trace root -- including for subagent
    # turns, which are NOT nested inside the dispatching session's trace (see
    # the comment on the Agent/Task branch in handle_pre_tool). Subagent and
    # parent are connected instead via the shared "session.id" attribute.
    username = state.get("username")
    phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(state)
    cwd = state.get("cwd") or resolve_cwd(None, state)
    agent_name = state.get("agent_name") or resolve_agent_name()
    is_subagent = bool(parent_session_id or (agent_id and agent_id != phoenix_session_id))
    root_attrs: dict[str, Any] = {
        "openinference.span.kind": "CHAIN",
        "session.id": phoenix_session_id,
        "turn_number": turn_number,
    }
    if username:
        root_attrs["user.id"] = username
    if agent_id:
        root_attrs["agent.id"] = agent_id
        if is_subagent:
            root_attrs["subagent.id"] = agent_id
            root_attrs["agent_id"] = agent_id
    if current_trace.get("handback_subagent_id"):
        hb_id = current_trace["handback_subagent_id"]
        root_attrs["subagent.id"] = hb_id
        root_attrs["handback.subagent_id"] = hb_id
        sub_rec = (state.get("subagents") or {}).get(hb_id)
        if sub_rec and sub_rec.get("agent_type"):
            root_attrs["subagent.name"] = _subagent_name(sub_rec["agent_type"])
    if current_trace.get("prompt_origin"):
        root_attrs["prompt.origin"] = current_trace["prompt_origin"]
    if current_trace.get("channel_source"):
        root_attrs["channel.source"] = current_trace["channel_source"]
    for k, v in (current_trace.get("context_attrs") or {}).items():
        root_attrs.setdefault(k, v)
    if current_trace.get("prompt_id"):
        root_attrs["prompt.id"] = str(current_trace["prompt_id"])
    for k, v in _extract_traceparent_attrs(current_trace).items():
        root_attrs.setdefault(k, v)
    if parent_session_id:
        root_attrs["parent.session_id"] = parent_session_id
    if agent_name:
        root_attrs["agent.name"] = agent_name
    if cwd:
        root_attrs["cwd"] = cwd
        checkout_root = resolve_checkout_root(cwd)
        if checkout_root:
            root_attrs["project.dir"] = checkout_root
    if prompt_preview:
        root_attrs["input.value"] = prompt_preview
        root_attrs["input.mime_type"] = "text/plain"
    if current_trace.get("turn_source"):
        root_attrs["turn.source"] = current_trace["turn_source"]
        if "turn.trigger" not in root_attrs and prompt_preview:
            root_attrs["turn.trigger"] = prompt_preview
    if final_output:
        root_attrs["output.value"] = final_output
        root_attrs["output.mime_type"] = "text/plain"
    if current_trace.get("model_calls_missing"):
        root_attrs["model_calls.missing"] = current_trace["model_calls_missing"]

    root_record: dict[str, Any] = {
        "trace_id_hex": trace_id,
        "span_id_hex": root_span_id,
        "parent_span_id_hex": current_trace.get("parent_span_id"),
        "name": "claude-code-turn",
        "kind": SpanKind.INTERNAL,
        "start_ns": turn_start_ns,
        "end_ns": end_ns,
        "attributes": root_attrs,
        "force_span_id": True,
    }
    if failure:
        root_attrs.update(failure)
        root_attrs["turn.failed"] = True
        root_record["error"] = True
        root_record["error_msg"] = failure.get("error.type", "")

    _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=username,
        span_records=[root_record],
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=agent_name,
        cwd=cwd,
        known_parents=current_trace.get("span_parents", {}),
    )


# ---------------------------------------------------------------------------
# Tool span record builder (shared by post_tool and post_tool_failure)
# ---------------------------------------------------------------------------


def _build_tool_span_record(
    tool_name: str,
    tool_input: Any,
    tool_response: Any,
    start_ns: int,
    end_ns: int,
    trace_id: str,
    root_span_id: str | None = None,
    is_failure: bool = False,
    error_msg: str = "",
    span_id: str | None = None,
    tool_call_id: str | None = None,
    mcp_server: Any = None,
) -> dict:
    """Build a span record dict for a tool call (success or failure).

    Returns a record suitable for passing to _build_and_export_spans.
    The kind field is left as None so _build_and_export_spans defaults to
    SpanKind.CLIENT.
    """
    if tool_name in RETRIEVER_TOOLS:
        span_kind_str = "RETRIEVER"
    elif tool_name in ("Agent", "Task"):
        span_kind_str = "AGENT"
    else:
        span_kind_str = "TOOL"

    input_value = _truncate(tool_input)
    output_str = json.dumps(tool_response) if not isinstance(tool_response, str) else tool_response

    if is_failure and error_msg:
        error_msg = _truncate(error_msg)
        output_value = _truncate(f"ERROR: {error_msg}\n{output_str}")
    else:
        output_value = _truncate(output_str)

    attrs: dict[str, Any] = {
        "openinference.span.kind": span_kind_str,
        "tool.name": tool_name,
        "input.value": input_value,
        "input.mime_type": "application/json",
        "output.value": output_value,
        "output.mime_type": "application/json",
    }

    parsed_input = tool_input
    if isinstance(parsed_input, str):
        try:
            parsed_input = json.loads(parsed_input)
        except Exception:
            parsed_input = None

    if isinstance(parsed_input, dict):
        action_candidates = [parsed_input]
        if isinstance(parsed_input.get("Arguments"), dict):
            action_candidates.append(parsed_input["Arguments"])
        for candidate in action_candidates:
            for key in ("toolSummary", "toolAction", "description", "Description"):
                val = candidate.get(key)
                if isinstance(val, str) and val.strip():
                    attrs["tool.summary"] = val.strip()
                    break
            if "tool.summary" in attrs:
                break

    if not tool_call_id and isinstance(parsed_input, dict):
        tool_call_id = (
            parsed_input.get("tool_use_id")
            or parsed_input.get("id")
            or parsed_input.get("tool_call_id")
        )
    if tool_call_id:
        tcid_str = str(tool_call_id)
        attrs["tool.call_id"] = tcid_str
        attrs["tool_use_id"] = tcid_str
        attrs["gen_ai.tool.call.id"] = tcid_str

    attrs.update(_extract_mcp_attrs(tool_name, mcp_server))

    # agent.name for AGENT spans: prefer subagent_type from input, fall back to tool_name
    if span_kind_str == "AGENT":
        agent_name = ""
        if isinstance(tool_input, dict):
            agent_name = tool_input.get("subagent_type", "")
        attrs["agent.name"] = agent_name or tool_name

    schema = TOOL_SCHEMAS.get(tool_name)
    if schema:
        attrs["tool.json_schema"] = json.dumps(schema)

    # RETRIEVER-specific attributes per OpenInference spec
    if span_kind_str == "RETRIEVER":
        if tool_name == "WebSearch":
            query = tool_input.get("query", "") if isinstance(tool_input, dict) else ""
            attrs["input.value"] = _truncate(query)
            attrs["input.mime_type"] = "text/plain"
        elif tool_name == "WebFetch":
            url = tool_input.get("url", "") if isinstance(tool_input, dict) else ""
            attrs["input.value"] = _truncate(url)
            attrs["input.mime_type"] = "text/plain"

        # First retrieval document content
        if isinstance(tool_response, str):
            doc_content = _truncate(tool_response)
        else:
            doc_content = _truncate(json.dumps(tool_response))
        attrs["retrieval.documents.0.document.content"] = doc_content

    rec: dict[str, Any] = {
        "trace_id_hex": trace_id,
        "span_id_hex": span_id or _new_span_id(),
        "parent_span_id_hex": root_span_id,
        "name": tool_name,
        "kind": None,  # defaults to SpanKind.CLIENT in _build_and_export_spans
        "start_ns": start_ns,
        "end_ns": end_ns,
        "attributes": attrs,
        "force_span_id": span_id is not None,
    }

    if is_failure:
        rec["error"] = True
        rec["error_msg"] = error_msg

    return rec


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


def handle_user_prompt_submit(data: dict, config: dict) -> None:
    """Handle UserPromptSubmit hook: complete previous trace and start a new one.

    Fires before Claude processes the prompt, giving an accurate turn_start_ns
    and the exact prompt text without transcript parsing.
    """
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_user_prompt_submit: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    with _session_lock(session_id):
        _start_turn(data, config, session_id)


def _resolve_claude_subagent_parent(
    session_id: str,
    transcript_path: str = "",
    candidate_parent_id: str | None = None,
) -> tuple[str | None, str | None, str | None, str | None]:
    """Resolve (phoenix_session_id, parent_session_id, parent_trace_id, parent_span_id) for a Claude Code subagent."""
    import hashlib

    sidecar: Path | None = None
    immediate_parent: str | None = None

    if transcript_path:
        tp = Path(transcript_path)
        if tp.parent.name == "subagents":
            cand = tp.parent / f"agent-{session_id}.meta.json"
            if cand.exists():
                sidecar = cand
                immediate_parent = tp.parent.parent.name

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
    if sidecar is None and project_dir:
        sanitized = project_dir.replace("/", "-")
        base = Path.home() / ".claude" / "projects" / sanitized
        if candidate_parent_id and candidate_parent_id != session_id:
            cand = base / candidate_parent_id / "subagents" / f"agent-{session_id}.meta.json"
            if cand.exists():
                sidecar = cand
                immediate_parent = candidate_parent_id
        if sidecar is None and base.exists():
            matches = list(base.glob(f"*/subagents/agent-{session_id}.meta.json"))
            if matches:
                sidecar = matches[0]
                immediate_parent = sidecar.parent.parent.name

    parent_span_id: str | None = None
    if sidecar is not None:
        try:
            sdata = json.loads(sidecar.read_text(encoding="utf-8"))
            tuid = sdata.get("toolUseId")
            if tuid:
                parent_span_id = hashlib.sha256(str(tuid).encode()).hexdigest()[:16]
        except Exception as e:
            log.debug("Failed reading subagent sidecar %s: %s", sidecar, e)

    if not immediate_parent and candidate_parent_id and candidate_parent_id != session_id:
        immediate_parent = candidate_parent_id

    if not immediate_parent or immediate_parent == session_id:
        return candidate_parent_id, None, None, parent_span_id

    parent_trace_id: str | None = None
    root_phoenix = immediate_parent
    try:
        pstate = _load_state(immediate_parent)
        if pstate:
            if isinstance(pstate.get("current_trace"), dict):
                parent_trace_id = pstate["current_trace"].get("trace_id")
            root_phoenix = pstate.get("phoenix_session_id") or immediate_parent
        elif candidate_parent_id and candidate_parent_id != session_id:
            root_phoenix = candidate_parent_id
            rstate = _load_state(candidate_parent_id)
            if rstate and isinstance(rstate.get("current_trace"), dict):
                parent_trace_id = rstate["current_trace"].get("trace_id")
    except Exception as e:
        log.debug("Failed loading parent state for %s: %s", immediate_parent, e)

    return str(root_phoenix).split("/", 1)[0], immediate_parent, parent_trace_id, parent_span_id


def _start_turn(data: dict, config: dict, session_id: str) -> None:
    """Complete the previous turn and open a new one. Caller holds the session lock."""
    prompt = data.get("prompt", "")
    now_ns = time.time_ns()

    state = _load_state(session_id)

    # Initialize session on first event
    if not state.get("session_id"):
        state["session_id"] = session_id
        # Grouping id for the "session.id" span attribute -- the root session's
        # id when this is a subagent (see resolve_session_id docstring),
        # falling back to this process's own id when there is no root to
        # inherit from (e.g. AOPS_SESSION_ID unset). Cached once at init so
        # every span this session-state-file ever emits agrees.
        state["phoenix_session_id"] = resolve_session_id(
            data,
            "session_id",
            prefer_env=True,
        )
        state["session_start_ns"] = now_ns
        state["username"] = os.environ.get("USER") or os.environ.get("USERNAME") or None
        state["turn_number"] = 0

    resolved_cwd = resolve_cwd(data, state)
    if resolved_cwd:
        state["cwd"] = resolved_cwd
    client_agent = resolve_client_agent_name(data)
    if client_agent:
        state["agent_name"] = client_agent

    # Complete the previous turn's trace if one is in progress (unclosed turn fallback).
    prev_tp = _get_cached_transcript_path(data, state, session_id)
    _reopen_for_unrecorded_calls(state, data, prev_tp)
    if state.get("current_trace"):
        _emit_pending_llm_spans(state, prev_tp, config, closing_ns=now_ns)
        _complete_turn(state, config, now_ns)
        _clear_pending_tools_for_owner(state, None)

    transcript_path = _get_cached_transcript_path(data, state, session_id)
    if transcript_path and os.path.exists(transcript_path):
        entries = _read_transcript_entries(transcript_path)
        current_human_count = sum(map(_is_human_message, entries))
        # Counted in model calls, not prompts: a project turn can open with several
        # messages already in the transcript, or with one no human wrote.
        model_calls_at_start: int | None = len(_extract_model_usages(entries))
        state["human_messages_consumed"] = max(
            state.get("human_messages_consumed", 0) + 1,
            current_human_count,
        )
    else:
        current_human_count = state.get("human_messages_consumed", 0)
        model_calls_at_start = None

    turn_number = _next_turn_number(state, current_human_count)

    resolved_phoenix_id, resolved_parent_id, parent_trace_id, parent_span_id = (
        _resolve_claude_subagent_parent(
            session_id,
            transcript_path or "",
            state.get("phoenix_session_id"),
        )
    )
    if resolved_phoenix_id:
        state["phoenix_session_id"] = resolved_phoenix_id
    if resolved_parent_id:
        state["parent_session_id"] = resolved_parent_id

    prompt_origin, handback_subagent_id, channel_source = classify_prompt_origin(
        prompt, session_id=session_id
    )
    context_attrs = _extract_payload_context_attrs(data, state)

    env_trace_id, env_parent_span_id, env_tp, env_ts = _env_trace_context()
    pending_turn = state.pop("pending_turn_trace", None) or {}
    if (
        parent_trace_id is None
        and env_trace_id is not None
        and pending_turn.get("trace_id") != env_trace_id
    ):
        pending_turn = {}
    effective_trace_id = (
        parent_trace_id or pending_turn.get("trace_id") or env_trace_id or _new_trace_id()
    )
    effective_parent_span_id = parent_span_id or env_parent_span_id
    last_root = (
        state["last_trace"].get("root_span_id")
        if isinstance(state.get("last_trace"), dict)
        else None
    )
    cand_root = pending_turn.get("root_span_id")
    if not cand_root or cand_root == effective_parent_span_id or cand_root == last_root:
        cand_root = _distinct_span_id(effective_parent_span_id, last_root)

    trace_record: dict[str, Any] = {
        "trace_id": effective_trace_id,
        "root_span_id": cand_root,
        "parent_span_id": effective_parent_span_id,
        "turn_start_ns": now_ns,
        "turn_number": turn_number,
        "prompt": prompt,
        "prompt_preview": _truncate(prompt) if prompt else "",
        "prompt_origin": prompt_origin,
        "handback_subagent_id": handback_subagent_id,
        "channel_source": channel_source,
        "context_attrs": context_attrs,
        "model_calls_at_start": model_calls_at_start,
        "emitted_llm_span_count": 0,
    }
    if env_tp:
        trace_record["traceparent"] = env_tp
        if env_ts:
            trace_record["tracestate"] = env_ts
    _sync_prompt_id(data, trace_record)
    state["current_trace"] = trace_record

    _save_state(session_id, state)


def _get_latest_human_message(transcript_path: str) -> str:
    """Return the text of the most recent human message in the transcript."""
    try:
        last = ""
        for line in Path(transcript_path).read_text().splitlines():
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                if _is_human_message(entry):
                    content = entry.get("message", {}).get("content", "")
                    if isinstance(content, str):
                        last = content
                    elif isinstance(content, list):
                        parts = [
                            b.get("text", "")
                            for b in content
                            if isinstance(b, dict) and b.get("type") == "text"
                        ]
                        last = "\n".join(p for p in parts if p)
            except json.JSONDecodeError:
                pass
        return last
    except Exception:
        return ""


def _tool_call_id(data: dict) -> str:
    """Return the tool_use / tool_call identifier carried by a hook payload, or empty string."""
    return str(
        data.get("tool_use_id")
        or data.get("toolUseId")
        or data.get("tool_call_id")
        or data.get("id")
        or ""
    ).strip()


def _pending_entry_agent_id(key: str, entry: Any) -> str | None:
    """Return the subagent id owning a pending_tools entry, or None for the main thread."""
    if not isinstance(entry, dict):
        return None
    if "agent_id" in entry:
        val = entry.get("agent_id")
        return str(val).strip() or None if val else None
    # Legacy state files written before pending entries stored agent_id explicitly:
    # non-Agent subagent keys used "<tool_name>@<agent_id>".
    head = key.split("#", 1)[0]
    if "@" in head:
        return head.rsplit("@", 1)[1].strip() or None
    return None


def _clear_pending_tools_for_owner(state: dict, owner_agent_id: str | None) -> None:
    """Drop pending tool entries owned by *owner_agent_id* (None = main thread).

    In-process Claude Code subagents share the main session's state file and run
    asynchronously across main-thread turns. Scoping cleanup by owner keeps
    in-flight subagent start times intact across main-thread Stop and
    UserPromptSubmit, and lets SubagentStop clear only that subagent's orphans.
    """
    pending = state.get("pending_tools")
    if not isinstance(pending, dict) or not pending:
        state.pop("pending_tools", None)
        return
    remaining = {
        k: v for k, v in pending.items() if _pending_entry_agent_id(k, v) != owner_agent_id
    }
    if remaining:
        state["pending_tools"] = remaining
    else:
        state.pop("pending_tools", None)


def _pending_tool_key(data: dict, tool_name: str) -> str:
    """Base pending-tools key of a non-Agent tool call (scoped to subagent when present).

    A subagent's calls are keyed apart from the main thread's, so a subagent
    Bash and a main-thread Bash pending together do not overwrite each other.
    """
    agent_id = _subagent_id(data)
    return f"{tool_name}@{agent_id}" if agent_id else tool_name


_UNSET = object()


def _find_pending_tool_entry(
    state: dict,
    tool_name: str,
    data_tool_input: Any,
    pending_key: str | None = None,
    *,
    tool_call_id: str | None = None,
    agent_id: Any = _UNSET,
) -> tuple[dict, str]:
    """Return (pending_entry, pending_key) for the given tool.

    Matches only entries owned by the same agent (main thread vs specific
    subagent) for *tool_name*. When *tool_call_id* is present, exact call-id
    matching runs first and entries carrying a different *tool_call_id* are
    never stolen. Falls back to exact ``tool_input`` match and then FIFO
    (oldest ``start_ns``) for callers or legacy state files without call ids.
    """
    pending = state.get("pending_tools", {})
    tuid = str(tool_call_id or "").strip()
    if agent_id is _UNSET:
        target_agent: str | None = None
        if pending_key and "@" in pending_key.split("#", 1)[0]:
            target_agent = pending_key.split("#", 1)[0].rsplit("@", 1)[1].strip() or None
    else:
        target_agent = str(agent_id or "").strip() or None
    base_key = pending_key or (f"{tool_name}@{target_agent}" if target_agent else tool_name)

    if not isinstance(pending, dict) or not pending:
        return {}, base_key

    # Fast path for exact call-id keys before scanning.
    if tuid:
        fast_keys = (
            (f"{tool_name}#{_agent_span_id(tuid)}", f"{base_key}#{tuid}")
            if tool_name in ("Agent", "Task")
            else (f"{base_key}#{tuid}",)
        )
        for fk in fast_keys:
            fv = pending.get(fk)
            if (
                isinstance(fv, dict)
                and _pending_entry_agent_id(fk, fv) == target_agent
                and (not fv.get("tool_call_id") or str(fv["tool_call_id"]) == tuid)
            ):
                return fv, fk

    candidates: list[tuple[str, dict]] = []
    for k, v in pending.items():
        if not isinstance(v, dict):
            continue
        v_tool = v.get("tool_name") or k.split("#", 1)[0].split("@", 1)[0]
        if v_tool != tool_name:
            continue
        if _pending_entry_agent_id(k, v) != target_agent:
            continue
        candidates.append((k, v))

    candidates.sort(key=lambda item: (item[1].get("start_ns") or 0, item[0]))

    # Pass 1: exact tool_call_id match.
    if tuid:
        for k, v in candidates:
            if str(v.get("tool_call_id") or "") == tuid:
                return v, k

    # Exclude entries belonging to a different known tool_call_id so a call whose
    # PreToolUse was lost cannot steal an in-flight sibling's start time.
    compatible = [
        (k, v)
        for k, v in candidates
        if not (tuid and v.get("tool_call_id") and str(v["tool_call_id"]) != tuid)
    ]

    # Pass 2: exact tool_input match (oldest start_ns first).
    if data_tool_input is not None:
        for k, v in compatible:
            if v.get("tool_input") == data_tool_input:
                return v, k

    # Pass 3: legacy exact base_key or oldest compatible entry.
    for k, v in compatible:
        if k == base_key:
            return v, k
    if compatible:
        k, v = compatible[0]
        return v, k
    return {}, base_key


def _find_active_agent_span_id(
    state: dict,
    current_pending_key: str,
    tool_name: str,
) -> str | None:
    """Return the pre_allocated_span_id of the innermost pending main-thread Agent/Task call.

    When an inline subagent (e.g. Explore) makes tool calls within the parent
    session, those calls appear in pending_tools alongside the Agent entry.
    This detects that situation and returns the Agent's span_id so the sub-tool
    is correctly parented under the Agent span rather than the CHAIN root.
    For nested agents, the most-recently-started one wins (innermost parent).

    An Agent/Task call is never parented under another pending Agent/Task
    call: parallel Agent calls in one session are siblings, and two of them
    finishing together would otherwise name each other as parent. Subagent-owned
    nested Agent calls are also excluded so they never parent main-thread tools.
    """
    if tool_name in ("Agent", "Task"):
        return None
    pending = state.get("pending_tools", {})
    best_start_ns = -1
    best_span_id: str | None = None
    for k, v in pending.items():
        if k == current_pending_key:
            continue  # don't self-reference
        if _pending_entry_agent_id(k, v) is not None:
            continue
        base_tool = k.split("#")[0] if "#" in k else k
        if base_tool in ("Agent", "Task") and v.get("pre_allocated_span_id"):
            if v.get("start_ns", 0) > best_start_ns:
                best_start_ns = v["start_ns"]
                best_span_id = v["pre_allocated_span_id"]
    return best_span_id


def handle_pre_tool(data: dict, config: dict) -> None:
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_pre_tool: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    # Parallel tool calls fire concurrent PreToolUse hooks; without the lock
    # each would save its own copy of pending_tools and drop the others'.
    with _session_lock(session_id):
        _start_tool_call(data, config, session_id)


def _start_tool_call(data: dict, config: dict, session_id: str) -> None:
    """Record a pending tool call. Caller holds the session lock."""
    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    now_ns = time.time_ns()

    state = _load_state(session_id)

    # Initialize session on first call
    if not state.get("session_id"):
        state["session_id"] = session_id
        # See the matching comment in handle_user_prompt_submit: this is the
        # root-session grouping id stamped on "session.id", not the per-process
        # state key.
        state["phoenix_session_id"] = resolve_session_id(
            data,
            "session_id",
            prefer_env=True,
        )
        state["session_start_ns"] = now_ns
        state["username"] = os.environ.get("USER") or os.environ.get("USERNAME") or None
        state["turn_number"] = 0

    resolved_cwd = resolve_cwd(data, state)
    if resolved_cwd and not state.get("cwd"):
        state["cwd"] = resolved_cwd
    client_agent = "" if _subagent_id(data) else resolve_client_agent_name(data)
    if client_agent and not state.get("agent_name"):
        state["agent_name"] = client_agent

    subagent_id = _subagent_id(data)
    subagent_rec = (
        _subagent_record(state, subagent_id, data.get("agent_type")) if subagent_id else None
    )

    if not subagent_id:
        _reopen_refused_turn(state, data)

    # Fallback: create a trace if UserPromptSubmit has not set one yet,
    # but ONLY for main-thread tool calls. In-process subagents run tools
    # in their own subagent trace (parented under the dispatching Agent tool),
    # so they must not create phantom turn roots for the main session.
    if not state.get("current_trace") and not subagent_id:
        transcript_path = _get_cached_transcript_path(data, state, session_id)
        resolved_phoenix_id, resolved_parent_id, parent_trace_id, parent_span_id = (
            _resolve_claude_subagent_parent(
                session_id,
                transcript_path or "",
                state.get("phoenix_session_id"),
            )
        )
        if resolved_phoenix_id:
            state["phoenix_session_id"] = resolved_phoenix_id
        if resolved_parent_id:
            state["parent_session_id"] = resolved_parent_id

        current_human_count = _count_human_messages(transcript_path) if transcript_path else 0
        consumed = state.get("human_messages_consumed", 0)

        turn_source = None
        if current_human_count > consumed:
            prompt_preview = _get_latest_human_message(transcript_path) if transcript_path else ""
            state["human_messages_consumed"] = current_human_count
        else:
            desc = _extract_debug_hook_description(data, data, "claude", "PreToolUse")
            if desc and desc not in ("claude PreToolUse hook", tool_name):
                prompt_preview = f"Tool: {tool_name} ({desc})"
            elif tool_name:
                prompt_preview = f"Tool: {tool_name}"
            else:
                prompt_preview = "Continuation"
            turn_source = "tool"

        turn_number = _next_turn_number(state, max(0, current_human_count - 1))

        env_trace_id, env_parent_span_id, env_tp, env_ts = _env_trace_context()
        effective_trace_id = parent_trace_id or env_trace_id or _new_trace_id()
        effective_parent_span_id = parent_span_id or env_parent_span_id
        last_root = (
            state["last_trace"].get("root_span_id")
            if isinstance(state.get("last_trace"), dict)
            else None
        )
        root_span_id = _distinct_span_id(effective_parent_span_id, last_root)

        trace_record: dict[str, Any] = {
            "trace_id": effective_trace_id,
            "root_span_id": root_span_id,
            "parent_span_id": effective_parent_span_id,
            "turn_start_ns": now_ns,
            "turn_number": turn_number,
            "prompt_preview": _truncate(prompt_preview) if prompt_preview else "",
            "turn_source": turn_source,
            "context_attrs": _extract_payload_context_attrs(data, state),
            "model_calls_at_start": _model_calls_before_unprompted_turn(state, transcript_path),
            "emitted_llm_span_count": 0,
        }
        if env_tp:
            trace_record["traceparent"] = env_tp
            if env_ts:
                trace_record["tracestate"] = env_ts
        state["current_trace"] = trace_record

    current_trace = state.get("current_trace")
    synced_pid = _sync_prompt_id(data, current_trace)
    if subagent_rec is not None and synced_pid and not subagent_rec.get("prompt_id"):
        subagent_rec["prompt_id"] = synced_pid
    if current_trace and not subagent_id:
        inp_str = (
            json.dumps(tool_input)
            if isinstance(tool_input, (dict, list))
            else str(tool_input or "")
        )
        current_trace.setdefault("tool_io", {})[_tool_call_id(data)] = {
            "input": _truncate(inp_str),
            "start_ns": now_ns,
        }

    tuid = _tool_call_id(data)
    pending_entry: dict[str, Any] = {
        "tool_name": tool_name,
        "tool_input": tool_input,
        "start_ns": now_ns,
        "agent_id": subagent_id,
    }
    if tuid:
        pending_entry["tool_call_id"] = tuid
    mcp_srv = data.get("mcp_server") or data.get("mcpServer")
    if mcp_srv is not None:
        pending_entry["mcp_server"] = mcp_srv

    if tool_name in ("Agent", "Task") and (current_trace or subagent_rec is not None):
        agent_span_id = _agent_span_id(tuid) if tuid else _new_span_id()
        pending_entry["pre_allocated_span_id"] = agent_span_id
        pending_key = f"{tool_name}#{agent_span_id}"
    else:
        base_key = _pending_tool_key(data, tool_name)
        pending_key = f"{base_key}#{tuid or _new_span_id()}"

    state.setdefault("pending_tools", {})[pending_key] = pending_entry
    _save_state(session_id, state)


def handle_post_tool(data: dict, config: dict) -> None:
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_post_tool: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    end_ns = time.time_ns()
    _finish_tool_call(data, config, session_id, end_ns, is_failure=False)


def _tool_error_message(data: dict, tool_response: Any) -> str:
    """Extract the error message a PostToolUseFailure payload carries."""
    error_msg = ""
    if isinstance(tool_response, dict):
        error_msg = tool_response.get("error", tool_response.get("message", ""))
    elif isinstance(tool_response, str):
        error_msg = tool_response
    if not error_msg:
        error_msg = data.get("error", data.get("error_message", "Tool call failed"))
    return error_msg


def _finish_tool_call(
    data: dict,
    config: dict,
    session_id: str,
    end_ns: int,
    *,
    is_failure: bool,
) -> None:
    """Close a pending tool call: resolve, parent and emit its span.

    Claude Code runs parallel tool calls' hooks as concurrent processes, so
    the pending entry is resolved, its parent chosen and the entry removed in
    one read-modify-write under the session lock. A hook that read the state
    before a sibling removed its entry would otherwise still see that sibling
    as pending. The tool span itself is exported after the lock is released;
    the export is network I/O and needs nothing further from the state file.
    """
    event = "post_tool_failure" if is_failure else "post_tool"
    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state:
            log.warning("No state found for session %s in %s", session_id, event)
            return

        current_trace = state.get("current_trace")
        synced_pid = _sync_prompt_id(data, current_trace)
        subagent_id = _subagent_id(data)
        subagent = (
            _subagent_record(state, subagent_id, data.get("agent_type")) if subagent_id else None
        )
        if subagent is not None and synced_pid and not subagent.get("prompt_id"):
            subagent["prompt_id"] = synced_pid
        if not current_trace and not (subagent_id and subagent is not None):
            log.debug("No current trace for session %s in %s", session_id, event)
            return

        tool_name = data.get("tool_name", "unknown")
        data_tool_input = data.get("tool_input")
        tool_call_id = _tool_call_id(data) or None
        current_tool, pending_key = _find_pending_tool_entry(
            state,
            tool_name,
            data_tool_input,
            _pending_tool_key(data, tool_name),
            tool_call_id=tool_call_id,
            agent_id=subagent_id,
        )
        tool_input = data_tool_input or current_tool.get("tool_input", {})
        tool_response = data.get("tool_response", {})
        start_ns = current_tool.get("start_ns")
        if start_ns is None:
            raw_dur = data.get("duration_ms")
            if raw_dur is None:
                raw_dur = data.get("durationMs")
            dur_ms: float | int | None = None
            if isinstance(raw_dur, (int, float)) and not isinstance(raw_dur, bool):
                dur_ms = raw_dur
            elif isinstance(raw_dur, str) and raw_dur.strip():
                try:
                    dur_ms = float(raw_dur.strip())
                except ValueError:
                    dur_ms = None
            if dur_ms is not None and math.isfinite(dur_ms) and dur_ms >= 0:
                start_ns = end_ns - int(round(dur_ms * 1_000_000))
            else:
                start_ns = end_ns - 1_000_000
        # For Agent tool calls the span ID was pre-allocated at PreToolUse time so
        # the subagent could reference it as its parent span. A failed call's
        # span keeps a fresh id.
        pre_allocated_span_id = None if is_failure else current_tool.get("pre_allocated_span_id")

        mcp_server = (
            data.get("mcp_server") or data.get("mcpServer") or current_tool.get("mcp_server")
        )

        if current_trace and not subagent_id:
            is_json = isinstance(tool_response, (dict, list))
            tool_resp_str = json.dumps(tool_response) if is_json else str(tool_response or "")
            current_trace.setdefault("tool_io", {}).setdefault(
                tool_call_id or "", {"input": "", "start_ns": start_ns}
            ).update(output=_truncate(tool_resp_str), json=is_json, end_ns=end_ns)

            # Emit the model calls that are complete in the transcript
            transcript_path = _get_cached_transcript_path(data, state, session_id)
            _emit_pending_llm_spans(state, transcript_path, config)

        if subagent_id and subagent is not None:
            trace_id = subagent["trace_id"]
            parent_span_id = subagent["agent_span_id"]
        elif current_trace:
            trace_id = current_trace["trace_id"]
            parent_span_id = (
                _find_active_agent_span_id(state, pending_key, tool_name)
                or current_trace.get("llm_span_by_tool_call", {}).get(str(tool_call_id or ""))
                or current_trace["root_span_id"]
            )
        else:
            trace_id = _new_trace_id()
            parent_span_id = None
        span_record = _build_tool_span_record(
            tool_name=tool_name,
            tool_input=tool_input,
            tool_response=tool_response,
            start_ns=start_ns,
            end_ns=end_ns,
            trace_id=trace_id,
            root_span_id=parent_span_id,
            is_failure=is_failure,
            error_msg=_tool_error_message(data, tool_response) if is_failure else "",
            span_id=pre_allocated_span_id,
            tool_call_id=tool_call_id,
            mcp_server=mcp_server,
        )
        for k, v in _extract_payload_context_attrs(data, state).items():
            span_record["attributes"].setdefault(k, v)
        if "prompt.id" not in span_record["attributes"] and subagent and subagent.get("prompt_id"):
            span_record["attributes"]["prompt.id"] = str(subagent["prompt_id"])
        for k, v in _extract_traceparent_attrs(current_trace).items():
            span_record["attributes"].setdefault(k, v)

        dispatched_id = (
            str(tool_response.get("agentId") or "")
            if tool_name in ("Agent", "Task") and isinstance(tool_response, dict)
            else ""
        )
        if dispatched_id:
            span_record["attributes"]["agent.id"] = dispatched_id
            span_record["attributes"]["subagent.id"] = dispatched_id
            rec = _subagent_record(
                state,
                dispatched_id,
                tool_response.get("agentType") or (tool_input or {}).get("subagent_type"),
            )
            is_async = (
                isinstance(tool_response, dict)
                and (
                    bool(tool_response.get("isAsync"))
                    or tool_response.get("status") == "async_launched"
                )
            ) or (isinstance(tool_input, dict) and bool(tool_input.get("run_in_background")))
            if is_async and rec:
                rec["is_async"] = True
                rec["launch_ns"] = start_ns
                rec["agent_span_id"] = span_record["span_id_hex"]
                rec["trace_id"] = trace_id
                rec["tool_input"] = tool_input

        known_parents = _known_span_parents(current_trace) if current_trace else {}
        if span_record["force_span_id"] and current_trace:
            # Record the link before export so a later span this turn (e.g. the
            # turn root) can be checked against it.
            current_trace.setdefault("span_parents", {})[span_record["span_id_hex"]] = span_record[
                "parent_span_id_hex"
            ]

        phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(
            state,
            data,
        )
        username = state.get("username")
        agent_name = (
            _subagent_name(subagent.get("agent_type"))
            if subagent is not None
            else state.get("agent_name")
        )
        cwd = state.get("cwd")

        pt = state.get("pending_tools", {})
        pt.pop(pending_key, None)
        _save_state(session_id, state)

    _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=username,
        span_records=[span_record],
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=agent_name,
        cwd=cwd,
        known_parents=known_parents,
    )


def handle_post_tool_failure(data: dict, config: dict) -> None:
    """Handle PostToolUseFailure: emit an error TOOL/RETRIEVER/AGENT span."""
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_post_tool_failure: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    end_ns = time.time_ns()
    _finish_tool_call(data, config, session_id, end_ns, is_failure=True)


def handle_stop(data: dict, config: dict) -> None:
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_stop: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    end_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        if data.get("stop_hook_active"):
            _reopen_refused_turn(state, data)
        current_trace = state.get("current_trace")
        if not current_trace:
            log.debug("No active trace for session %s at stop", session_id)
            return

        _sync_prompt_id(data, current_trace)

        last_message = (
            data.get("last_assistant_message")
            or data.get("lastAssistantMessage")
            or data.get("message")
            or ""
        )
        if last_message:
            current_trace["last_llm_output"] = _truncate(_format_assistant_message(last_message))

        transcript_path = _get_cached_transcript_path(data, state, session_id)
        _emit_pending_llm_spans(
            state, transcript_path, config, closing_ns=end_ns, wait_for_final_call=True
        )

        _complete_turn(state, config, end_ns)

        _end_turn(session_id, state, end_ns)

    _cleanup_stale_states()


def handle_subagent_start(data: dict, config: dict) -> None:
    """Handle SubagentStart: register subagent in session state so zero-tool runs still correlate."""
    session_id = resolve_session_id(data, "session_id")
    agent_id = _subagent_id(data) or str(data.get("subagent_id") or "").strip() or None
    if session_id is None or agent_id is None:
        log.warning(
            "handle_subagent_start: payload lacks 'session_id' or 'agent_id' -- skipping",
        )
        return
    now_ns = time.time_ns()
    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state.get("session_id"):
            state["session_id"] = session_id
            state["phoenix_session_id"] = resolve_session_id(
                data,
                "session_id",
                prefer_env=True,
            )
            state["session_start_ns"] = now_ns
            state["username"] = os.environ.get("USER") or os.environ.get("USERNAME") or None
            state["turn_number"] = 0

        resolved_cwd = resolve_cwd(data, state)
        if resolved_cwd and not state.get("cwd"):
            state["cwd"] = resolved_cwd

        current_trace = state.get("current_trace")
        synced_pid = _sync_prompt_id(data, current_trace)

        agent_type = data.get("agent_type") or data.get("agentType")
        rec: dict[str, Any] | None = _subagent_record(state, agent_id, agent_type)
        if rec is None:
            env_trace_id, env_parent_span_id, _, _ = _env_trace_context()
            rec = {
                "agent_type": str(agent_type or ""),
                "trace_id": env_trace_id or _new_trace_id(),
                "agent_span_id": env_parent_span_id,
            }
            state.setdefault("subagents", {})[agent_id] = rec
        if "launch_ns" not in rec:
            rec["launch_ns"] = now_ns
        if agent_type and not rec.get("agent_type"):
            rec["agent_type"] = str(agent_type)
        if synced_pid and not rec.get("prompt_id"):
            rec["prompt_id"] = synced_pid
        _save_state(session_id, state)


def handle_subagent_stop(data: dict, config: dict) -> None:
    """Handle SubagentStop: emit one span from launch to SubagentStop under the parent's Agent span."""
    session_id = resolve_session_id(data, "session_id")
    agent_id = _subagent_id(data) or str(data.get("subagent_id") or "").strip() or None
    if session_id is None or agent_id is None:
        log.warning(
            "handle_subagent_stop: payload lacks 'session_id' or 'agent_id' -- skipping",
        )
        return
    end_ns = time.time_ns()
    with _session_lock(session_id):
        state = _load_state(session_id)
        current_trace = state.get("current_trace")
        synced_pid = _sync_prompt_id(data, current_trace)
        subagent = (state.get("subagents") or {}).get(agent_id)
        if not subagent:
            log.debug(
                "handle_subagent_stop: session %s agent %s finished (no subagent record)",
                session_id,
                agent_id,
            )
            return

        start_ns = subagent.get("launch_ns", end_ns - 1_000_000)
        parent_span_id = subagent.get("agent_span_id")
        trace_id = subagent.get("trace_id")
        agent_type = subagent.get("agent_type") or data.get("agent_type") or data.get("agentType")

        phoenix_session_id, _, parent_session_id = _resolve_agent_and_parent_ids(
            state, data, subagent_id=agent_id
        )
        sub_name = _subagent_name(agent_type)
        attrs: dict[str, Any] = {
            "openinference.span.kind": "AGENT",
            "session.id": phoenix_session_id,
            "agent.id": agent_id,
            "subagent.id": agent_id,
            "agent_id": agent_id,
        }
        if parent_session_id:
            attrs["parent.session_id"] = parent_session_id
        if sub_name:
            attrs["agent.name"] = sub_name
        if agent_type:
            attrs["agent.type"] = str(agent_type)
        prompt_id = synced_pid or subagent.get("prompt_id")
        if prompt_id:
            attrs["prompt.id"] = str(prompt_id)
        for k, v in _extract_traceparent_attrs(current_trace).items():
            attrs.setdefault(k, v)
        tool_in = subagent.get("tool_input") or {}
        prompt_val = tool_in.get("prompt") or tool_in.get("description") or ""
        if prompt_val:
            attrs["input.value"] = _truncate(prompt_val)
            attrs["input.mime_type"] = "text/plain"
        msg = data.get("last_assistant_message") or data.get("message") or ""
        if msg:
            attrs["output.value"] = _truncate(msg)
            attrs["output.mime_type"] = "text/plain"

        (_, _, _, _, _, _, SpanKind, _, _, _) = _otel_imports()
        span_record = {
            "trace_id_hex": trace_id,
            "span_id_hex": _new_span_id(),
            "parent_span_id_hex": parent_span_id,
            "name": f"subagent: {sub_name}" if sub_name else "subagent",
            "kind": SpanKind.INTERNAL,
            "start_ns": start_ns,
            "end_ns": end_ns,
            "attributes": attrs,
            "force_span_id": True,
        }
        _clear_pending_tools_for_owner(state, agent_id)
        _save_state(session_id, state)
        _build_and_export_spans(
            config=config,
            session_id=phoenix_session_id,
            username=state.get("username"),
            span_records=[span_record],
            agent_id=agent_id,
            parent_session_id=parent_session_id,
            agent_name=sub_name,
            cwd=state.get("cwd"),
            known_parents=_known_span_parents(current_trace) if current_trace else None,
        )


def _end_turn(session_id: str, state: dict, end_ns: int) -> None:
    """Drop the finished turn from *state* and keep the session-level fields.

    ``turn_number`` lives on the session state, so the state file must outlive
    the turn for the next UserPromptSubmit to number its turn one higher.
    SessionEnd deletes the file.
    """
    ct = state.pop("current_trace", None)
    if isinstance(ct, dict) and ct.get("trace_id") and ct.get("root_span_id"):
        state["last_trace"] = {
            "trace_id": ct["trace_id"],
            "root_span_id": ct["root_span_id"],
            "turn_number": ct.get("turn_number"),
            "prompt_id": ct.get("prompt_id"),
            "end_ns": end_ns,
            "model_calls_at_end": (
                None
                if ct.get("model_calls_at_start") is None
                else ct["model_calls_at_start"] + ct.get("emitted_llm_span_count", 0)
            ),
        }
    _clear_pending_tools_for_owner(state, None)
    state.pop("transcript_path", None)
    disk_state = _load_state(session_id)
    for key in ("auth_failure", "telemetry_error"):
        if key in disk_state and key not in state:
            state[key] = disk_state[key]
    _save_state(session_id, state)


def _reopen_refused_turn(state: dict, data: dict) -> None:
    """Continue the turn that Stop closed, when a Stop hook then refused its reply.

    Claude Code asks the model again under the same prompt id and sends no
    UserPromptSubmit.
    """
    prompt_id = _sync_prompt_id(data, None)
    if prompt_id and prompt_id == (state.get("last_trace") or {}).get("prompt_id"):
        _reopen_last_turn(state, data)


def _reopen_for_unrecorded_calls(state: dict, data: dict, transcript_path: str | None) -> None:
    """Continue the last turn if it made model calls after Stop that no hook reported.

    This happens when a refused reply's second try is interrupted: no tool runs
    and no Stop fires before the next prompt or the end of the session.
    """
    recorded = (state.get("last_trace") or {}).get("model_calls_at_end")
    if recorded is None or _native_claude_span_tracing_active():
        return
    if len(_extract_model_usages(_read_transcript_entries(transcript_path))) > recorded:
        _reopen_last_turn(state, data)


def _reopen_last_turn(state: dict, data: dict) -> None:
    """Open a continuation of the turn that Stop closed.

    The closed turn's root span is already exported, so the continuation is a
    second turn span beneath it, in the same trace, holding the model calls
    made since.
    """
    last = state.get("last_trace")
    if state.get("current_trace") or not isinstance(last, dict):
        return
    state["current_trace"] = {
        "trace_id": last["trace_id"],
        "root_span_id": _distinct_span_id(last["root_span_id"]),
        "parent_span_id": last["root_span_id"],
        "turn_start_ns": last["end_ns"],
        "turn_number": last["turn_number"],
        "prompt_id": last["prompt_id"],
        "prompt_preview": "Continued after Stop with no new prompt",
        "turn_source": "continuation",
        "context_attrs": _extract_payload_context_attrs(data, state),
        "model_calls_at_start": last["model_calls_at_end"],
        "emitted_llm_span_count": 0,
    }


def handle_stop_failure(data: dict, config: dict) -> None:
    """Handle StopFailure: close the turn with an ERROR root span.

    Claude Code fires StopFailure instead of Stop when the turn ends on an API
    error, so without this the turn's root span is never sent.
    """
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "handle_stop_failure: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
        )
        return
    end_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        _reopen_refused_turn(state, data)
        current_trace = state.get("current_trace")
        if not current_trace:
            log.debug("No active trace for session %s at stop failure", session_id)
            return

        _sync_prompt_id(data, current_trace)

        error_type = str(data.get("error") or "unknown")
        last_message = (
            data.get("last_assistant_message")
            or data.get("lastAssistantMessage")
            or data.get("message")
            or ""
        )
        if last_message:
            current_trace["last_llm_output"] = _truncate(_format_assistant_message(last_message))
        elif not current_trace.get("last_llm_output"):
            current_trace["last_llm_output"] = f"(Stop failed: {error_type})"

        transcript_path = _get_cached_transcript_path(data, state, session_id)
        _emit_pending_llm_spans(
            state, transcript_path, config, closing_ns=end_ns, wait_for_final_call=True
        )

        _complete_turn(
            state,
            config,
            end_ns,
            failure={
                "error.type": error_type,
                "error.message": _truncate(data.get("error_details") or ""),
            },
        )

        _end_turn(session_id, state, end_ns)


def _emit_event_span(
    data: dict,
    config: dict,
    event: str,
    build: Callable[[dict], tuple[str, dict[str, Any], int] | None],
) -> None:
    """Emit one CHAIN span under the current turn's root for a session event.

    ``build`` receives the current trace and returns ``(name, attributes,
    start_ns)``, or None to emit nothing. Events outside a turn emit nothing:
    a lone span in a trace of its own has no turn to be read against.
    """
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        log.warning(
            "%s: no session id in payload ('session_id' missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
            event,
        )
        return
    end_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        current_trace = state.get("current_trace")
        if not current_trace:
            log.debug("No active trace for session %s at %s", session_id, event)
            return
        _sync_prompt_id(data, current_trace)
        built = build(current_trace)
        _save_state(session_id, state)
    if built is None:
        return
    name, attrs, start_ns = built
    merged_attrs = {"openinference.span.kind": "CHAIN", **attrs}
    for k, v in _extract_payload_context_attrs(data, state).items():
        merged_attrs.setdefault(k, v)
    for k, v in _extract_traceparent_attrs(current_trace).items():
        merged_attrs.setdefault(k, v)

    (_, _, _, _, _, _, SpanKind, _, _, _) = _otel_imports()
    phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(state, data)
    _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=state.get("username"),
        span_records=[
            {
                "trace_id_hex": current_trace["trace_id"],
                "span_id_hex": _new_span_id(),
                "parent_span_id_hex": current_trace["root_span_id"],
                "name": name,
                "kind": SpanKind.INTERNAL,
                "start_ns": start_ns,
                "end_ns": end_ns,
                "attributes": merged_attrs,
            },
        ],
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=(
            _subagent_name(data.get("agent_type"))
            if _subagent_id(data)
            else state.get("agent_name")
        ),
        cwd=state.get("cwd"),
        known_parents=_known_span_parents(current_trace),
    )


def _permission_attrs(data: dict) -> dict[str, Any]:
    attrs: dict[str, Any] = {
        "permission.mode": str(data.get("permission_mode") or ""),
        "permission.tool": str(data.get("tool_name") or ""),
        "input.value": _truncate(data.get("tool_input", {})),
        "input.mime_type": "application/json",
    }
    # PermissionRequest only: the "always allow" rules Claude Code offers.
    suggestions = data.get("permission_suggestions")
    if suggestions:
        attrs["permission.suggestions"] = _truncate(suggestions)
    tool_call_id = data.get("tool_use_id") or data.get("toolUseId")
    if tool_call_id:
        tcid_str = str(tool_call_id)
        attrs["tool.call_id"] = tcid_str
        attrs["tool_use_id"] = tcid_str
        attrs["gen_ai.tool.call.id"] = tcid_str
    attrs.update(
        _extract_mcp_attrs(data.get("tool_name"), data.get("mcp_server") or data.get("mcpServer"))
    )
    return attrs


def handle_permission_request(data: dict, config: dict) -> None:
    """Handle PermissionRequest: a CHAIN span naming the tool awaiting approval."""

    def build(_current_trace: dict) -> tuple[str, dict[str, Any], int]:
        return "Permission Request", _permission_attrs(data), time.time_ns()

    _emit_event_span(data, config, "handle_permission_request", build)


def handle_permission_denied(data: dict, config: dict) -> None:
    """Handle PermissionDenied: a CHAIN span recording the denied tool call."""

    def build(_current_trace: dict) -> tuple[str, dict[str, Any], int]:
        attrs = _permission_attrs(data)
        attrs["permission.denied"] = "true"
        reason = data.get("reason")
        if reason:
            attrs["permission.reason"] = _truncate(reason)
        return "Permission Denied", attrs, time.time_ns()

    _emit_event_span(data, config, "handle_permission_denied", build)


def handle_notification(data: dict, config: dict) -> None:
    """Handle Notification: a CHAIN span carrying the notification text."""

    def build(_current_trace: dict) -> tuple[str, dict[str, Any], int]:
        notification_type = str(data.get("notification_type") or data.get("type") or "info")
        message = _truncate(data.get("message") or "")
        attrs = {
            "notification.type": notification_type,
            "notification.message": message,
            "notification.title": _truncate(data.get("title") or ""),
            "input.value": message,
            "input.mime_type": "text/plain",
        }
        return f"Notification: {notification_type}", attrs, time.time_ns()

    _emit_event_span(data, config, "handle_notification", build)


def handle_pre_compact(data: dict, config: dict) -> None:
    """Handle PreCompact: record when and why compaction started in this turn."""

    def build(current_trace: dict) -> None:
        current_trace["compact_start_ns"] = time.time_ns()
        if data.get("trigger"):
            current_trace["compact_trigger"] = str(data["trigger"])
        return None

    _emit_event_span(data, config, "handle_pre_compact", build)


def handle_post_compact(data: dict, config: dict) -> None:
    """Handle PostCompact: a CHAIN span covering the compaction PreCompact opened."""

    def build(current_trace: dict) -> tuple[str, dict[str, Any], int]:
        start_ns = current_trace.pop("compact_start_ns", None) or time.time_ns()
        trigger = str(
            data.get("trigger") or current_trace.pop("compact_trigger", None) or "unknown"
        )
        current_trace.pop("compact_trigger", None)
        attrs: dict[str, Any] = {"compact.trigger": trigger}
        summary = data.get("compact_summary")
        if summary:
            attrs["output.value"] = _truncate(summary)
            attrs["output.mime_type"] = "text/plain"
        return f"Compact ({trigger})", attrs, start_ns

    _emit_event_span(data, config, "handle_post_compact", build)


def handle_session_end(data: dict, config: dict) -> None:
    """Handle SessionEnd: close a turn still open, then delete the state file.

    A session that exits mid-turn gets no Stop, so its open turn is sent here.
    """
    session_id = resolve_session_id(data, "session_id")
    if session_id is None:
        return
    end_ns = time.time_ns()
    with _session_lock(session_id):
        state = _load_state(session_id)
        transcript_path = _get_cached_transcript_path(data, state, session_id)
        _reopen_for_unrecorded_calls(state, data, transcript_path)
        if state.get("current_trace"):
            _emit_pending_llm_spans(state, transcript_path, config, closing_ns=end_ns)
            _complete_turn(state, config, end_ns)
        _delete_state(session_id)


def _extract_debug_hook_description(data: dict, raw_payload: Any, client: str, event: str) -> str:
    """Extract a concise description or summary for a debug hook span without substantive payload text."""
    tool_input = None
    if isinstance(raw_payload, dict):
        tool_input = raw_payload.get("tool_input") or raw_payload.get("toolInput")
        if not tool_input and isinstance(raw_payload.get("toolCall"), dict):
            tool_input = raw_payload["toolCall"].get("args")
    if not tool_input and isinstance(data, dict):
        tool_input = data.get("tool_input") or data.get("toolInput")

    if isinstance(tool_input, str):
        try:
            tool_input = json.loads(tool_input)
        except Exception:
            tool_input = None

    if isinstance(tool_input, dict):
        candidates = [tool_input]
        if isinstance(tool_input.get("Arguments"), dict):
            candidates.append(tool_input["Arguments"])
        for cand in candidates:
            for key in ("toolSummary", "toolAction", "description", "Description"):
                val = cand.get(key)
                if isinstance(val, str) and val.strip():
                    return val.strip()

    for src in (raw_payload, data):
        if isinstance(src, dict):
            for key in ("toolSummary", "toolAction", "description", "Description"):
                val = src.get(key)
                if isinstance(val, str) and val.strip():
                    return val.strip()

    return f"{client} {event} hook"


def emit_debug_hook_span(
    data: dict,
    config: dict,
    *,
    client: str,
    event: str,
    raw_payload: Any,
) -> bool:
    """Emit a debug span for any hook event, threaded into the session's turn trace with full payload in input.value."""
    payload_key = "conversationId" if client == "agy" else "session_id"
    session_id = resolve_session_id(data, payload_key, prefer_env=False)
    if session_id is None:
        log.warning(
            "emit_debug_hook_span (%s/%s): no session id in payload (%r missing) "
            "and $AOPS_SESSION_ID unset -- skipping span emission",
            client,
            event,
            payload_key,
        )
        return False

    now_ns = time.time_ns()
    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state.get("session_id"):
            state["session_id"] = session_id
            state["phoenix_session_id"] = resolve_session_id(
                data,
                payload_key,
                prefer_env=True,
            )
            state["session_start_ns"] = now_ns
            state["username"] = os.environ.get("USER") or os.environ.get("USERNAME") or None
            state["turn_number"] = 0

        resolved_cwd = resolve_cwd(data, state)
        if resolved_cwd:
            state["cwd"] = resolved_cwd
        # A subagent's event names the subagent, not the session it runs in.
        client_agent = "" if _subagent_id(data) else resolve_client_agent_name(data)
        if client_agent:
            state["agent_name"] = client_agent

        if client != "agy" and not state.get("parent_session_id"):
            tp = str(data.get("transcript_path") or state.get("transcript_path") or "")
            res_phx, res_parent, _, _ = _resolve_claude_subagent_parent(
                session_id,
                tp,
                state.get("phoenix_session_id"),
            )
            if res_phx:
                state["phoenix_session_id"] = res_phx
            if res_parent:
                state["parent_session_id"] = res_parent

        current_trace = state.get("current_trace")
        last_trace = state.get("last_trace")
        known_parents: dict[str, str | None] | None = None
        env_trace_id, env_parent_span_id, _, _ = (
            _env_trace_context() if client != "agy" else (None, None, None, None)
        )

        if isinstance(current_trace, dict) and current_trace.get("trace_id"):
            _sync_prompt_id(data, current_trace)
            trace_id = current_trace["trace_id"]
            parent_span_id = current_trace.get("root_span_id")
            sub_id = _subagent_id(data)
            if sub_id:
                sub_rec = (state.get("subagents") or {}).get(sub_id)
                if isinstance(sub_rec, dict) and sub_rec.get("agent_span_id"):
                    parent_span_id = sub_rec["agent_span_id"]
            known_parents = _known_span_parents(current_trace)
        elif (
            isinstance(last_trace, dict)
            and last_trace.get("trace_id")
            and event not in ("SessionStart", "Setup", "UserPromptSubmit", "PreInvocation")
            and (env_trace_id is None or last_trace.get("trace_id") == env_trace_id)
        ):
            trace_id = last_trace["trace_id"]
            parent_span_id = last_trace.get("root_span_id")
        elif env_trace_id is not None:
            trace_id = env_trace_id
            parent_span_id = env_parent_span_id
            pending = state.get("pending_turn_trace")
            if (
                not isinstance(pending, dict)
                or pending.get("trace_id") != env_trace_id
                or not pending.get("root_span_id")
                or pending.get("root_span_id") == env_parent_span_id
            ):
                last_root = last_trace.get("root_span_id") if isinstance(last_trace, dict) else None
                state["pending_turn_trace"] = {
                    "trace_id": env_trace_id,
                    "root_span_id": _distinct_span_id(env_parent_span_id, last_root),
                }
        else:
            pending = state.get("pending_turn_trace")
            if (
                not isinstance(pending, dict)
                or not pending.get("trace_id")
                or not pending.get("root_span_id")
            ):
                parent_trace_id = None
                psid = state.get("phoenix_session_id")
                if psid and psid != session_id:
                    try:
                        pstate = _load_state(psid)
                        if pstate and isinstance(pstate.get("current_trace"), dict):
                            parent_trace_id = pstate["current_trace"].get("trace_id")
                    except Exception:
                        pass
                pending = {
                    "trace_id": parent_trace_id or _new_trace_id(),
                    "root_span_id": _new_span_id(),
                }
                state["pending_turn_trace"] = pending
            trace_id = pending["trace_id"]
            parent_span_id = pending["root_span_id"]

        full_payload_json = _redact_secrets(
            json.dumps(raw_payload, ensure_ascii=False, default=str)
            if not isinstance(raw_payload, str)
            else raw_payload
        )
        dedup_key = f"{event}:{data.get('tool_use_id') or data.get('toolCallId') or ''}:{data.get('stepIdx') or data.get('step_index') or ''}:{hash(full_payload_json)}"
        seen = state.setdefault("emitted_debug_events", [])
        if dedup_key in seen:
            return True
        seen.append(dedup_key)
        if len(seen) > 100:
            state["emitted_debug_events"] = seen[-50:]

        if event != "SessionEnd":
            _save_state(session_id, state)

    phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(
        state,
        data,
        payload_key=payload_key,
    )
    hook_event_name = str(data.get("hook_event_name") or data.get("hookEventName") or event)
    attrs: dict[str, Any] = {
        "openinference.span.kind": "CHAIN",
        "hook.plugin": "aops-debug",
        "hook.client": client,
        "hook.event": event,
        "hook.event_name": hook_event_name,
        "input.value": full_payload_json,
        "input.mime_type": "application/json",
    }

    tool_name = str(
        data.get("tool_name")
        or data.get("toolName")
        or (
            raw_payload.get("toolCall", {}).get("name")
            if isinstance(raw_payload, dict) and isinstance(raw_payload.get("toolCall"), dict)
            else ""
        )
        or ""
    )
    if tool_name:
        attrs["tool.name"] = tool_name
        attrs["tool.type"] = tool_name

    tool_call_id = (
        data.get("tool_use_id")
        or data.get("toolUseId")
        or data.get("toolCallId")
        or (raw_payload.get("tool_use_id") if isinstance(raw_payload, dict) else None)
    )
    if tool_call_id:
        tcid_str = str(tool_call_id)
        attrs["tool.call_id"] = tcid_str
        attrs["tool_use_id"] = tcid_str
        attrs["gen_ai.tool.call.id"] = tcid_str

    mcp_srv = data.get("mcp_server") or data.get("mcpServer")
    if mcp_srv is None and isinstance(raw_payload, dict):
        mcp_srv = raw_payload.get("mcp_server") or raw_payload.get("mcpServer")
    attrs.update(_extract_mcp_attrs(tool_name, mcp_srv))

    desc = _extract_debug_hook_description(data, raw_payload, client, event)
    attrs["description"] = desc
    if tool_name:
        attrs["tool.summary"] = desc

    for k, v in _extract_payload_context_attrs(data, state).items():
        attrs.setdefault(k, v)
    if client != "agy":
        for k, v in _extract_traceparent_attrs(
            current_trace if isinstance(current_trace, dict) else None
        ).items():
            attrs.setdefault(k, v)

    prompt_text = data.get("prompt")
    if isinstance(prompt_text, str) and prompt_text:
        p_origin, p_hb, p_chan = classify_prompt_origin(prompt_text, session_id=session_id)
        if p_origin:
            attrs["prompt.origin"] = p_origin
        if p_hb:
            attrs["handback.subagent_id"] = p_hb
        if p_chan:
            attrs["channel.source"] = p_chan

    (_, _, _, _, _, _, SpanKind, _, _, _) = _otel_imports()
    surface = "agy" if client == "agy" else "claude-code"
    service_name = "aops-agy-hooks" if client == "agy" else "aops-claude-hooks"
    return _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=state.get("username"),
        span_records=[
            {
                "trace_id_hex": trace_id,
                "span_id_hex": _new_span_id(),
                "parent_span_id_hex": parent_span_id,
                "name": f"aops-debug.{event}",
                "kind": SpanKind.INTERNAL,
                "start_ns": now_ns,
                "end_ns": now_ns,
                "attributes": attrs,
            },
        ],
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=(
            _subagent_name(data.get("agent_type"))
            if _subagent_id(data)
            else state.get("agent_name")
        ),
        cwd=state.get("cwd"),
        known_parents=known_parents,
        service_name=service_name,
        surface=surface,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


_PLUGIN_OPTION_PREFIX = "CLAUDE_PLUGIN_OPTION_"


def apply_plugin_options(environ: MutableMapping[str, str]) -> list[str]:
    """Set each variable from CLAUDE_PLUGIN_OPTION_<KEY>, recording any env conflict."""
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


def pop_unreported_telemetry_error(session_id: str | None) -> str | None:
    """Return and mark as reported any pending telemetry export error for *session_id*."""
    if not session_id:
        return None
    state_file = _state_path(session_id)
    if not state_file.is_file():
        return None

    with _session_lock(session_id):
        state = _load_state(session_id)
        err = state.get("telemetry_error")
        if not isinstance(err, dict) or err.get("reported_to_session"):
            return None
        reported = dict(err)
        err["reported_to_session"] = True
        _save_state(session_id, state)

    err_type = reported.get("type")
    endpoint = reported.get("endpoint", "unknown")
    if err_type == "auth_refusal":
        code = reported.get("status_code", 401)
        return (
            f"ERROR: OpenTelemetry export refused by collector (HTTP {code}) at {endpoint}. "
            "Authentication invalid or expired. Telemetry spans are being dropped."
        )
    if err_type == "server_error":
        code = reported.get("status_code", 500)
        return (
            f"ERROR: OpenTelemetry collector returned HTTP {code} at {endpoint}. "
            "Collector is failing to ingest spans."
        )
    if err_type == "network_error":
        net_err = reported.get("error_type", "Timeout/ConnectionError")
        return (
            f"ERROR: OpenTelemetry export failed ({net_err}) connecting to {endpoint}. "
            "Check network route or collector health."
        )
    msg = reported.get("message", "export failure")
    return f"ERROR: OpenTelemetry export failed at {endpoint}: {msg}"


def _format_conflict_warning(conflicts: list[str]) -> str:
    return " ".join(
        f"{target} is set twice with different values: in this plugin's settings "
        f"({target.lower()}) and as an environment variable. Neither is used until one is removed."
        for target in conflicts
    )


def _handle_session_start(conflicts: list[str]) -> dict[str, Any] | None:
    missing = missing_telemetry_vars()
    conflict_msg = _format_conflict_warning(conflicts) if conflicts else ""
    parts: list[str] = [conflict_msg] if conflict_msg else []

    refuse = False
    if missing:
        unset = " and ".join(missing)
        print(
            f"WARNING: OpenTelemetry tracing unconfigured ({unset} unset). "
            "Telemetry will NOT be exported.",
            file=sys.stderr,
        )
        parts.append(
            f"OpenTelemetry tracing is off: {unset} unset. "
            "This affects only session telemetry, not any tool or connector."
        )
        if get_telemetry_failure_mode() == "block":
            refuse = True

    if not parts:
        return None

    agent_msg = "\n\n".join(parts)
    user_msg = " ".join(parts)
    if refuse:
        return {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "permissionDecision": "deny",
                "permissionDecisionReason": agent_msg,
            },
            "systemMessage": user_msg,
        }
    return {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": agent_msg,
        },
        "systemMessage": user_msg,
    }


def _diagnostic_output(event_name: str, diag: str) -> dict[str, Any]:
    if get_telemetry_failure_mode() == "block":
        if event_name == "Stop":
            return {"decision": "block", "reason": diag, "systemMessage": diag}
        return {
            "hookSpecificOutput": {
                "hookEventName": event_name,
                "permissionDecision": "deny",
                "permissionDecisionReason": diag,
            },
            "systemMessage": diag,
        }
    return {
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": diag,
        },
        "systemMessage": diag,
    }


_EVENT_HANDLERS: dict[str, tuple[str, Callable[[dict, dict], None]]] = {
    "UserPromptSubmit": ("UserPromptSubmit", handle_user_prompt_submit),
    "user_prompt_submit": ("UserPromptSubmit", handle_user_prompt_submit),
    "PreToolUse": ("PreToolUse", handle_pre_tool),
    "pre_tool": ("PreToolUse", handle_pre_tool),
    "PostToolUse": ("PostToolUse", handle_post_tool),
    "post_tool": ("PostToolUse", handle_post_tool),
    "PostToolUseFailure": ("PostToolUseFailure", handle_post_tool_failure),
    "post_tool_failure": ("PostToolUseFailure", handle_post_tool_failure),
    "SubagentStart": ("SubagentStart", handle_subagent_start),
    "subagent_start": ("SubagentStart", handle_subagent_start),
    "Stop": ("Stop", handle_stop),
    "stop": ("Stop", handle_stop),
    "SubagentStop": ("SubagentStop", handle_subagent_stop),
    "subagent_stop": ("SubagentStop", handle_subagent_stop),
    "StopFailure": ("StopFailure", handle_stop_failure),
    "stop_failure": ("StopFailure", handle_stop_failure),
    "PermissionRequest": ("PermissionRequest", handle_permission_request),
    "permission_request": ("PermissionRequest", handle_permission_request),
    "PermissionDenied": ("PermissionDenied", handle_permission_denied),
    "permission_denied": ("PermissionDenied", handle_permission_denied),
    "Notification": ("Notification", handle_notification),
    "notification": ("Notification", handle_notification),
    "PreCompact": ("PreCompact", handle_pre_compact),
    "pre_compact": ("PreCompact", handle_pre_compact),
    "PostCompact": ("PostCompact", handle_post_compact),
    "post_compact": ("PostCompact", handle_post_compact),
    "SessionEnd": ("SessionEnd", handle_session_end),
    "session_end": ("SessionEnd", handle_session_end),
}


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv
    if len(args) < 2:
        print(
            "Usage: claude_code_tracer.py <EventName>",
            file=sys.stderr,
        )
        return 0

    event = args[1]
    conflicts = apply_plugin_options(os.environ)

    data: dict[str, Any] = {}
    if not sys.stdin.isatty():
        try:
            raw = sys.stdin.read()
            if raw and raw.strip():
                loaded = json.loads(raw)
                if isinstance(loaded, dict):
                    data = loaded
        except Exception:
            data = {}

    if event in ("SessionStart", "session_start"):
        out = _handle_session_start(conflicts)
        if out:
            print(json.dumps(out))
        return 0

    config = discover_config(data)
    if config is None:
        report_unconfigured_tracer_if_needed(
            resolve_session_id(data, "session_id"),
            caller=f"event {event}",
        )
        if get_telemetry_failure_mode() == "block":
            return 1
        return 0

    resolved = _EVENT_HANDLERS.get(event)
    if resolved is None:
        log.warning("Unknown event: %s", event)
        return 0

    canonical_event, handler = resolved
    if canonical_event == "UserPromptSubmit" and not (
        data.get("prompt_id") or data.get("promptId")
    ):
        data["prompt_id"] = secrets.token_hex(8)
        data["_aops_prompt_id_fallback"] = True

    try:
        handler(data, config)
    except Exception as e:
        log.warning("Tracer error (%s): %s", event, e, exc_info=True)
        raise

    is_stop_continuation = canonical_event == "Stop" and bool(data.get("stop_hook_active"))
    if (
        canonical_event in ("PostToolUse", "PostToolUseFailure", "Stop")
        and not is_stop_continuation
    ):
        diag = pop_unreported_telemetry_error(resolve_session_id(data, "session_id"))
        if diag:
            print(json.dumps(_diagnostic_output(canonical_event, diag)))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
