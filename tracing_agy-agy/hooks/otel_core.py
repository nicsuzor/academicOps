"""Self-contained OpenTelemetry / OpenInference span & state core for tracing_agy."""

from __future__ import annotations

import contextlib
import fcntl
import json
import logging
import os
import re
import secrets
import socket
import sys
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any

log = logging.getLogger("tracing_agy.otel_core")

DEFAULT_CANONICAL_ALIASES = {
    "aops": "academicOps",
    "academicops": "academicOps",
    "academic_ops": "academicOps",
}

_TRACE_VARS = ("GENAI_ENGINE_TRACE_ENDPOINT", "GENAI_ENGINE_TRACE_PROTOCOL")

_CF_ACCESS_ID_VAR = "CF_ACCESS_CLIENT_ID"
_CF_ACCESS_SECRET_VAR = "CF_ACCESS_CLIENT_SECRET"

_UNCONFIGURED_WARNING_EMITTED: set[str] = set()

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

_EXPORT_TIMEOUT_S = 2
_CA_BUNDLE_ENV_VARS = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE")
_OTEL_CERTIFICATE_ENV_VARS = (
    "OTEL_EXPORTER_OTLP_TRACES_CERTIFICATE",
    "OTEL_EXPORTER_OTLP_CERTIFICATE",
)
_MAX_ATTR_BYTES = int(os.environ.get("OTEL_SPAN_ATTRIBUTE_VALUE_LENGTH_LIMIT", "524288"))

RETRIEVER_TOOLS = {"WebSearch", "WebFetch"}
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
}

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


def resolve_canonical_project(project: str | None, config: dict | None = None) -> str | None:
    if not project:
        return project

    if config is None:
        config = _load_polecat_config()

    project_str = str(project).strip()
    if not project_str:
        return project

    for k, v in DEFAULT_CANONICAL_ALIASES.items():
        if k.lower() == project_str.lower():
            return v

    projects = config.get("projects", {}) if config else {}
    if isinstance(projects, dict) and project_str in projects:
        return project_str

    if isinstance(projects, dict):
        for slug, p_cfg in projects.items():
            if str(slug).lower() == project_str.lower():
                return str(slug)
            if isinstance(p_cfg, dict):
                aliases = p_cfg.get("aliases") or p_cfg.get("alias")
                if isinstance(aliases, str) and aliases.lower() == project_str.lower():
                    return str(slug)
                if isinstance(aliases, (list, tuple, set)) and any(
                    str(a).lower() == project_str.lower() for a in aliases
                ):
                    return str(slug)

    top_aliases = config.get("aliases", {}) if config else {}
    if isinstance(top_aliases, dict):
        if project_str in top_aliases and isinstance(top_aliases[project_str], str):
            return str(top_aliases[project_str])
        for target, val in top_aliases.items():
            if isinstance(val, str):
                if target.lower() == project_str.lower() or val.lower() == project_str.lower():
                    return str(val) if target.lower() == project_str.lower() else str(target)
            elif isinstance(val, (list, tuple, set)) and any(
                str(a).lower() == project_str.lower() for a in val
            ):
                return str(target)

    if "-" in project_str:
        prefix, rest = project_str.split("-", 1)
        canon_prefix = resolve_canonical_project(prefix, config)
        if canon_prefix and canon_prefix != prefix:
            return f"{canon_prefix}-{rest}"

    return project_str


def resolve_project_from_dir(cwd: str) -> str:
    if not cwd:
        return ""
    try:
        p = Path(cwd).resolve()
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

        parts = p.parts
        if "worktrees" in parts:
            idx = parts.index("worktrees")
            if idx + 1 < len(parts):
                cand = parts[idx + 1]
                if cand and cand not in ("/", "\\", "."):
                    return cand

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
    if project and project.strip() and project.strip().lower() != "default":
        return project.strip()
    if (
        env_phoenix := os.environ.get("PHOENIX_PROJECT_NAME", "").strip()
    ) and env_phoenix.lower() != "default":
        return env_phoenix
    return "academicOps"


def resolve_cwd(data: dict | None = None, state: dict | None = None) -> str:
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


def is_valid_task_id(task_id: str) -> bool:
    if not task_id:
        return False
    tid = task_id.strip()
    if tid.lower() in _KNOWN_NON_TASK_IDS:
        return False
    if _TASK_ID_RE.match(tid):
        return True
    return bool(re.match(r"^(?:task|epic|aops|wf)[_-][a-zA-Z0-9_-]+$", tid, re.IGNORECASE))


def resolve_client_agent_name(data: dict | None = None) -> str:
    if data and isinstance(data, dict):
        for k in (
            "agent_name",
            "agentName",
            "agent",
            "agent_type",
            "agentType",
            "subagent_type",
            "role",
        ):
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
    client_name = resolve_client_agent_name(data)
    if client_name:
        return client_name
    return (
        os.environ.get("AGY_AGENT_NAME", "").strip()
        or os.environ.get("AOPS_AGENT_NAME", "").strip()
    )


def get_telemetry_failure_mode() -> str:
    mode = os.environ.get("AOPS_TELEMETRY_FAILURE_MODE", "").strip().lower()
    return "block" if mode == "block" else "warn"


def missing_telemetry_vars() -> list[str]:
    return [var for var in _TRACE_VARS if not os.environ.get(var, "").strip()]


def _redact_secrets(value: Any) -> str:
    s = json.dumps(value) if not isinstance(value, str) else value
    secret_names = ("_TOKEN", "_TOKEN_ID", "_API_KEY", "_SECRET", "CF_ACCESS_CLIENT_ID")
    secret_vals = [v for k, v in os.environ.items() if k.endswith(secret_names)]
    for secret in secret_vals:
        if len(secret) > 4:
            s = s.replace(secret, "<REDACTED_SECRET>")
    return s


def _truncate(value: Any) -> str:
    s = _redact_secrets(value)
    encoded = s.encode("utf-8")
    if len(encoded) > _MAX_ATTR_BYTES:
        s = encoded[:_MAX_ATTR_BYTES].decode("utf-8", errors="ignore") + "...[truncated]"
    return s


def sanitize_endpoint(endpoint: str) -> str:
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
    sanitized: dict[str, str] = {}
    if not headers:
        return sanitized
    if isinstance(headers, Mapping) or hasattr(headers, "items"):
        for k, v in headers.items():
            k_str = str(k)
            if k_str.lower() in RESPONSE_HEADER_ALLOWLIST:
                sanitized[k_str] = _redact_secrets(str(v))
    return sanitized


def _cf_access_headers() -> dict[str, str]:
    cf_id = (os.environ.get(_CF_ACCESS_ID_VAR) or "").strip()
    cf_secret = (os.environ.get(_CF_ACCESS_SECRET_VAR) or "").strip()
    if cf_id and cf_secret:
        return {"CF-Access-Client-Id": cf_id, "CF-Access-Client-Secret": cf_secret}
    return {}


def report_unconfigured_tracer_if_needed(session_id: str | None = None, caller: str = "") -> None:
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

    return {
        "auth_headers": auth_headers,
        "task_id": task_id,
        "endpoint": endpoint,
        "project_name": project_name,
        "cwd": resolve_cwd(data),
        "agent_name": resolve_agent_name(data),
        "protocol": protocol,
    }


def resolve_session_id(
    data: dict,
    payload_key: str = "conversationId",
    *,
    prefer_env: bool = False,
) -> str | None:
    payload_value = (
        data.get(payload_key)
        or data.get("conversationId")
        or data.get("conversation_id")
        or data.get("session_id")
    )
    env_value = os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or os.environ.get("AOPS_SESSION_ID")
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


def _subagent_id(data: dict) -> str | None:
    return str(data.get("agent_id") or data.get("agentId") or "").strip() or None


def _phoenix_session_id(state: dict) -> str:
    raw = state.get("phoenix_session_id") or state["session_id"]
    return str(raw).split("/", 1)[0]


def _resolve_agent_and_parent_ids(
    state: dict,
    data: dict | None = None,
    payload_key: str = "conversationId",
    *,
    subagent_id: str | None = None,
) -> tuple[str, str | None, str | None]:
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


def _extract_payload_context_attrs(
    data: dict | None,
    state: dict | None = None,
) -> dict[str, str]:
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


def _extract_mcp_attrs(tool_name: Any, mcp_server: Any = None) -> dict[str, str]:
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


def classify_prompt_origin(
    prompt_text: str,
    *,
    session_id: str | None = None,
    is_system_message: bool = False,
) -> tuple[str | None, str | None, str | None]:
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


def _tracer_state_dir() -> Path:
    env_dir = os.environ.get("AOPS_TRACER_STATE_DIR")
    if env_dir:
        return Path(env_dir)
    return Path.home() / ".claude" / "tracer"


STATE_DIR = _tracer_state_dir()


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
            return json.loads(path.read_text(encoding="utf-8"))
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


def _new_trace_id() -> str:
    return secrets.token_hex(16)


def _new_span_id() -> str:
    return secrets.token_hex(8)


@contextlib.contextmanager
def _session_lock(session_id: str):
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
        None,
        SpanKind,
        TraceFlags,
        NonRecordingSpan,
        StatusCode,
    )


def _proxy_http_kwargs(endpoint: str) -> dict[str, Any]:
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
    return kwargs


def _create_exporter(
    endpoint: str,
    headers: dict | None = None,
    protocol: str = "",
) -> Any:
    prefer_http = protocol in ("http/protobuf", "http/json", "http")
    if prefer_http:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter as HTTPSpanExporter,
        )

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
    return GRPCSpanExporter(
        endpoint=endpoint,
        headers=headers if headers else None,
        insecure=insecure,
        timeout=_EXPORT_TIMEOUT_S,
    )


def _github_resource_attrs() -> dict[str, str]:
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


def _closes_parent_cycle(
    span_id_hex: str,
    parent_hex: str,
    known_parents: dict[str, str | None],
) -> bool:
    cur: str | None = parent_hex
    seen: set[str] = set()
    while cur is not None and cur not in seen:
        if cur == span_id_hex:
            return True
        seen.add(cur)
        cur = known_parents.get(cur)
    return False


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

        if status in (401, 403):
            san_headers = sanitize_headers(headers)
            print(
                f"ERROR: OpenTelemetry export refused by collector (HTTP {status}) at {san_endpoint}. "
                f"Authentication invalid or expired (headers: {san_headers}).",
                file=sys.stderr,
            )
            log.error("OpenTelemetry export refused (HTTP %s) from %s", status, san_endpoint)
            state["auth_failure"] = {
                "status_code": status,
                "endpoint": san_endpoint,
                "timestamp": time.time(),
                "count": 1,
            }
            state["telemetry_error"] = {
                "type": "auth_refusal",
                "status_code": status,
                "endpoint": san_endpoint,
            }
            _save_state(self._session_id, state)
            return SpanExportResult.FAILURE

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
    export_results: list[bool] = []
    all_records_exported = True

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
        service_name = "aops-agy-hooks"

    if surface is None:
        surface = config.get("surface") or config.get("aops.surface") or "agy"

    project_name = config.get("project_name") or resolve_project_name()
    task_id = config.get("task_id", "")
    if task_id and not is_valid_task_id(task_id):
        task_id = ""

    if agent_name is None:
        agent_name = config.get("agent_name") or resolve_agent_name()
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
            tracer = provider.get_tracer("agy-tracer")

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
                all_records_exported = False
        except Exception as e:
            log.warning("Exporting OTel span failed: %s", e)
            raise

    return all_records_exported and all(export_results)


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

    if span_kind_str == "AGENT":
        agent_name = ""
        if isinstance(tool_input, dict):
            agent_name = tool_input.get("subagent_type", "")
        attrs["agent.name"] = agent_name or tool_name

    schema = TOOL_SCHEMAS.get(tool_name)
    if schema:
        attrs["tool.json_schema"] = json.dumps(schema)

    if span_kind_str == "RETRIEVER":
        if tool_name == "WebSearch":
            query = tool_input.get("query", "") if isinstance(tool_input, dict) else ""
            attrs["input.value"] = _truncate(query)
            attrs["input.mime_type"] = "text/plain"
        elif tool_name == "WebFetch":
            url = tool_input.get("url", "") if isinstance(tool_input, dict) else ""
            attrs["input.value"] = _truncate(url)
            attrs["input.mime_type"] = "text/plain"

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
        "kind": None,
        "start_ns": start_ns,
        "end_ns": end_ns,
        "attributes": attrs,
        "force_span_id": span_id is not None,
    }

    if is_failure:
        rec["error"] = True
        rec["error_msg"] = error_msg

    return rec
