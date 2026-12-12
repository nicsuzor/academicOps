from __future__ import annotations

"""ida hook handlers (session setup, PKB prompt grounding, OTel tracing, hearsay gate)."""

import json
import logging
import os
import re
import secrets
import shlex
import socket
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from dispatch import (
    _AGY_USER_REQUEST,
    HookContext,
    Kind,
    Result,
    _agy_turn_start,
    _merge,
    _run_handler,
    load_message_pair,
    prompt_text,
    refuse,
    warn,
)
from hearsay_gate import (
    _is_subagent_conversation,
    clear_failed_dispatch,
    hearsay_arm,
    hearsay_handler,
    record_pre_dispatch,
    should_arm_hearsay,
    subagent_start_gate_notice,
)
from hearsay_gate import (
    is_peer_report as is_peer_report,
)

Handler = Callable[[HookContext], Result | None]

log = logging.getLogger("aops.ida.handlers")

try:
    import claude_code_tracer
except ImportError as exc:
    claude_code_tracer = None
    log.warning(
        "claude_code_tracer did not import (%s) — OTel tracing is disabled for every hook",
        exc,
    )

try:
    import agy_tracer
except ImportError as exc:
    agy_tracer = None
    log.warning("agy_tracer did not import (%s)", exc)

_BASIC_VARS = (
    "AOPS_SESSIONS",
    "AOPS_BOT_GH_TOKEN",
    "PKB_MCP_URL",
    "PKB_MCP_TOOL_PREFIX",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_NOSYSTEM",
)


# Measured 2026-09-12 (scripts/measure_pkb_injection.py, n=30 live fires
# across two prompt families): backend search latency p95 ~1.35s, median
# ~1.29s. 5s clears that with >3x margin while cutting the worst-case block
# on a stalled backend from 15s to 5s -- this hook is synchronous ahead of
# every prompt, so a hang here is a hang for the whole turn.
_SEARCH_TIMEOUT_SECONDS = 5

# Same measurement run: payload size for 5 results was 3.5-6.4KB (p95). This
# hook fires on every single UserPromptSubmit -- the highest-frequency
# injection point in the framework -- and has no ceiling of its own beyond
# the backend's default result count and format. Set well above the measured p95
# so normal output is never touched; it only bites if the backend's output
# grows unexpectedly large.
_MAX_INJECT_CHARS = 8000
_TRUNCATION_MARKER = "\n[...truncated, output exceeded injection budget...]"
_MAX_QUERY_CHARS = 8192
_DEFAULT_SEARCH_LIMIT = 5
_DEFAULT_SEARCH_DETAIL = "snippet"

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")

_PEER_PREAMBLE = re.compile(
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

_CHANNEL_FULL_RE = re.compile(
    r"^\s*<channel\b[^>]*>(.*)</channel>\s*$",
    re.DOTALL | re.IGNORECASE,
)
_CHANNEL_LEADING_RE = re.compile(
    r"^\s*<channel\b[^>]*>(.*?)</channel>\s*(.+)$",
    re.DOTALL | re.IGNORECASE,
)
_CHANNEL_OPEN_RE = re.compile(
    r"^\s*<channel\b[^>]*>(.*)$",
    re.DOTALL | re.IGNORECASE,
)

_AUTOMATED_AUTHORS = frozenset({"loop_wakeup", "schedule_wakeup", "poll_event"})
_CHANNEL_PREFIX_RE = re.compile(r"^\s*<channel\b", re.IGNORECASE)
_CONTEXT_SUMMARY_PREFIX_RE = re.compile(
    r"^\s*<CONTEXT_SUMMARY\b[^>]*>.*?</CONTEXT_SUMMARY>\s*",
    re.DOTALL | re.IGNORECASE,
)

# Cloudflare Access service-token credentials: one pair, named after the
# HTTP headers it becomes. The launching context (shell, polecat container,
# launchd, CI) decides which stored service token fills it; least privilege is
# the launcher's job, not the hook's.
_TOKEN_ID_VAR = "CF_ACCESS_CLIENT_ID"
_TOKEN_SECRET_VAR = "CF_ACCESS_CLIENT_SECRET"


def is_agent(ctx: HookContext | str | None, *targets: str) -> bool:
    """Check if the context or agent string matches any target agent names.

    Matches bare names (e.g. 'ida', 'james'), namespaced forms (e.g. 'crew:ida',
    'aops:james', 'plugin:ida'), prime variants (e.g. 'ida-prime',
    'ida_prime'), and colon-delimited components.
    """
    if ctx is None:
        return False
    agent = ctx.agent_type if hasattr(ctx, "agent_type") else str(ctx)
    agent = (agent or "").strip().lower()
    if not agent:
        return False
    for target in targets:
        target = target.strip().lower()
        if not target:
            continue
        if (
            agent == target
            or agent.endswith(f":{target}")
            or agent in (f"{target}-prime", f"{target}_prime")
            or f":{target}:" in agent
        ):
            return True
    return False


def is_ida(ctx: HookContext | str | None, *extra_targets: str) -> bool:
    """Check if the agent is Ida or matches any additional target names."""
    return is_agent(ctx, "ida", *extra_targets)


_is_ida = is_ida
_is_agent = is_agent


def _cap_output(out: str) -> str:
    """Bound injected payload size, independent of what the backend returns."""
    if len(out) <= _MAX_INJECT_CHARS:
        return out
    cutoff = _MAX_INJECT_CHARS - len(_TRUNCATION_MARKER)
    return out[:cutoff].rstrip() + _TRUNCATION_MARKER


def _has_non_channel_wrapper(text: str) -> bool:
    return bool(_PEER_PREAMBLE.match(text) or _NON_CHANNEL_WRAPPER_RE.match(text))


def extract_prompt_query(prompt: str) -> str:
    """Extract searchable text from a real user prompt or `<channel>` envelope.

    Unwraps at most one outer `<channel ...>...</channel>` envelope (e.g.
    Telegram, Discord, Slack). Rejects peer preambles and non-channel
    system/peer/agent/command/reminder wrappers — both at top level and nested
    inside `<channel>` — returning an empty string so zero peer or automated
    envelopes are searched. ANSI escape codes are removed and surrounding
    whitespace stripped.

    Skips argument-less slash commands (`/cmd`) as well as `/pull`,
    `/crew:pull`, and `/ida:pull` (bare or with arguments) by returning an
    empty string so no PKB search runs. Other slash commands with arguments
    (`/cmd <arg>`) send `<arg>` whole up to 8 KB.
    """
    if not prompt:
        return ""
    text = _ANSI_ESCAPE_RE.sub("", prompt).strip()
    if not text or _has_non_channel_wrapper(text):
        return ""

    if m := _CHANNEL_FULL_RE.match(text):
        text = m.group(1)
    elif m := _CHANNEL_LEADING_RE.match(text):
        inner = _ANSI_ESCAPE_RE.sub("", m.group(1)).strip()
        trailing = _ANSI_ESCAPE_RE.sub("", m.group(2)).strip()
        if _has_non_channel_wrapper(inner) or _has_non_channel_wrapper(trailing):
            return ""
        text = f"{inner}\n{trailing}".strip() if inner else trailing
    elif m := _CHANNEL_OPEN_RE.match(text):
        text = m.group(1)

    text = _ANSI_ESCAPE_RE.sub("", text).strip()
    if not text or _has_non_channel_wrapper(text):
        return ""

    if text.startswith("/"):
        parts = text.split(None, 1)
        cmd_base = parts[0].lower().split("@", 1)[0]
        if cmd_base in ("/pull", "/crew:pull", "/ida:pull") or len(parts) == 1:
            return ""
        arg = parts[1].strip()
        if not arg:
            return ""
        return arg[:_MAX_QUERY_CHARS]

    return text[:_MAX_QUERY_CHARS]


def _resolve_mcp_headers() -> dict[str, str]:
    """HTTP headers for the PKB endpoint, from the environment only."""
    cf_id = os.environ.get(_TOKEN_ID_VAR)
    cf_secret = os.environ.get(_TOKEN_SECRET_VAR)
    if cf_id and cf_secret:
        return {
            "CF-Access-Client-Id": cf_id,
            "CF-Access-Client-Secret": cf_secret,
        }
    return {}


def _tracer_state_dir() -> Path:
    env_dir = (
        os.environ.get("AOPS_TRACER_STATE_DIR")
        or os.environ.get("TRACER_STATE_DIR")
        or os.environ.get("AOPS_TRACER_DIR")
    )
    if env_dir:
        return Path(env_dir)
    if claude_code_tracer is not None and hasattr(claude_code_tracer, "_tracer_state_dir"):
        return claude_code_tracer._tracer_state_dir()
    if claude_code_tracer is not None and hasattr(claude_code_tracer, "STATE_DIR"):
        return Path(claude_code_tracer.STATE_DIR)
    return Path.home() / ".claude" / "tracer"


def _resolve_tracer_traceparent(session_id: str | None = None) -> str:
    """Resolve or generate a W3C traceparent header for the outgoing search request."""
    if session_id:
        tracer_file = _tracer_state_dir() / f"{session_id}.json"
        if tracer_file.is_file():
            try:
                data = json.loads(tracer_file.read_text(encoding="utf-8"))
                cur = data.get("current_trace") or {}
                trace_id = cur.get("trace_id")
                span_id = cur.get("root_span_id") or cur.get("span_id")
                if trace_id and span_id:
                    return f"00-{trace_id}-{span_id}-01"
            except Exception as exc:
                log.debug("Could not read tracer file for session %s: %s", session_id, exc)

    env_tp = os.environ.get("TRACEPARENT")
    if env_tp and re.match(r"^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$", env_tp):
        return env_tp

    trace_id = secrets.token_hex(16)
    span_id = secrets.token_hex(8)
    return f"00-{trace_id}-{span_id}-01"


def _parse_mcp_response(raw_body: str) -> str | None:
    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        data = None
        for line in raw_body.splitlines():
            line = line.strip()
            if line.startswith("data:"):
                try:
                    payload = json.loads(line[5:].strip())
                    if isinstance(payload, dict):
                        if "error" in payload:
                            raise RuntimeError(f"PKB MCP error: {payload['error']}")
                        if "result" in payload:
                            data = payload
                            break
                except json.JSONDecodeError:
                    continue
        if data is None:
            return None

    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"PKB MCP error: {data['error']}")

    result = data.get("result", {})
    content = result.get("content", [])
    texts = []
    for item in content:
        if isinstance(item, dict):
            text = item.get("text", "")
            if text:
                texts.append(text)
        else:
            texts.append(str(item))

    out = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", "\n".join(texts)).strip()
    return _cap_output(out) if out else None


def _resolve_surface(ctx: HookContext | None = None) -> str:
    """Resolve the execution surface class."""
    if env_surface := os.environ.get("AOPS_SURFACE"):
        return env_surface
    if os.environ.get("GITHUB_ACTIONS"):
        return "github-actions"
    if ctx and getattr(ctx, "client", "") == "agy":
        return "agy"
    if os.environ.get("ANTIGRAVITY_CLI") or os.environ.get("GEMINI_CLI"):
        return "agy"
    return "claude-code"


def _format_w3c_baggage(entries: dict[str, str]) -> str:
    """Format non-empty entries as a W3C Baggage header/metadata string."""
    parts: list[str] = []
    for key, val in entries.items():
        cleaned = val.strip()
        if cleaned:
            parts.append(f"{key}={urllib.parse.quote(cleaned, safe='')}")
    return ",".join(parts)


def _with_codemode_off(mcp_url: str) -> str:
    """Append ``codemode=off`` on HTTPS portal URLs when no codemode query param is set."""
    parsed = urllib.parse.urlsplit(mcp_url)
    if parsed.scheme != "https":
        return mcp_url
    query_pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    if any(k == "codemode" for k, _ in query_pairs):
        return mcp_url
    query_pairs.append(("codemode", "off"))
    return urllib.parse.urlunsplit(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            urllib.parse.urlencode(query_pairs),
            parsed.fragment,
        )
    )


def _post_mcp_search(
    mcp_url: str,
    query: str,
    headers: dict[str, str] | None = None,
    session_id: str | None = None,
    traceparent: str | None = None,
    prompt_id: str | None = None,
    agent_id: str | None = None,
    surface: str | None = None,
    limit: int = _DEFAULT_SEARCH_LIMIT,
    detail: str = _DEFAULT_SEARCH_DETAIL,
) -> str | None:
    """Search the PKB over a single stateless MCP 2026-07-28 streamable-HTTP POST to PKB_MCP_URL."""
    resolved_surface = surface or _resolve_surface()
    if session_id is not None:
        sess_id = session_id
    elif resolved_surface == "agy":
        sess_id = (
            os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or os.environ.get("AOPS_SESSION_ID") or ""
        )
    else:
        sess_id = (
            os.environ.get("CLAUDE_CODE_SESSION_ID")
            or os.environ.get("CLAUDE_SESSION_ID")
            or os.environ.get("AOPS_SESSION_ID")
            or ""
        )
    tp = traceparent or _resolve_tracer_traceparent(sess_id)

    root_sess_id = sess_id
    if "/" in sess_id:
        root_sess_id = sess_id.split("/", 1)[0]

    pid = prompt_id or ""
    if sess_id:
        tracer_file = _tracer_state_dir() / f"{sess_id}.json"
        if tracer_file.is_file():
            try:
                tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
                phx_sid = tdata.get("phoenix_session_id")
                if phx_sid:
                    phx_root = str(phx_sid).split("/", 1)[0]
                    if phx_root and phx_root != sess_id:
                        root_sess_id = phx_root
                if not pid:
                    pid = (tdata.get("current_trace") or {}).get("prompt_id") or ""
            except Exception:
                pass
    if not pid:
        pid = secrets.token_hex(8)

    if sess_id:
        tracer_file = _tracer_state_dir() / f"{sess_id}.json"
        if tracer_file.is_file():
            try:
                tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
                cur = tdata.get("current_trace")
                if isinstance(cur, dict) and cur.get("prompt_id") != pid:
                    cur["prompt_id"] = pid
                    tracer_file.write_text(json.dumps(tdata), encoding="utf-8")
            except Exception as exc:
                log.debug(
                    "Could not update prompt_id in tracer file for session %s: %s", sess_id, exc
                )

    resolved_agent_id = (agent_id or "").strip()
    if not resolved_agent_id and sess_id and root_sess_id and sess_id != root_sess_id:
        resolved_agent_id = sess_id

    baggage_entries: dict[str, str] = {}
    if root_sess_id:
        baggage_entries["session.id"] = root_sess_id
    if resolved_agent_id:
        baggage_entries["agent.id"] = resolved_agent_id
    if pid:
        baggage_entries["prompt.id"] = pid
    baggage_val = _format_w3c_baggage(baggage_entries)

    prefix = os.environ.get("PKB_MCP_TOOL_PREFIX", "pkb_")
    tool_name = f"{prefix}search"
    req_headers: dict[str, str] = {
        "User-Agent": "academicOps/0.10 (prompt-hydration)",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2026-07-28",
        "Mcp-Method": "tools/call",
        "Mcp-Name": tool_name,
        "traceparent": tp,
    }
    if baggage_val:
        req_headers["baggage"] = baggage_val
    if headers:
        for k, v in headers.items():
            req_headers[k] = v

    meta: dict[str, Any] = {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {
            "name": "academicOps",
            "version": "0.10",
        },
        "traceparent": tp,
    }
    if baggage_val:
        meta["baggage"] = baggage_val

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": {
                "query": query,
                "limit": limit,
                "detail": detail,
            },
            "_meta": meta,
        },
    }
    data_bytes = json.dumps(payload).encode("utf-8")
    target_url = _with_codemode_off(mcp_url)

    def _execute_post(hdrs: dict[str, str]) -> tuple[int, str]:
        req = urllib.request.Request(target_url, data=data_bytes, headers=hdrs, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=_SEARCH_TIMEOUT_SECONDS) as resp:
                status = resp.status if hasattr(resp, "status") else resp.getcode()
                body = resp.read().decode("utf-8", errors="replace")
                return status, body
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            return exc.code, body
        except TimeoutError as exc:
            raise TimeoutError(
                f"the PKB endpoint did not answer within {_SEARCH_TIMEOUT_SECONDS} seconds"
            ) from exc
        except urllib.error.URLError as exc:
            if (
                isinstance(exc.reason, (TimeoutError, socket.timeout))
                or "timed out" in str(exc.reason).lower()
            ):
                raise TimeoutError(
                    f"the PKB endpoint did not answer within {_SEARCH_TIMEOUT_SECONDS} seconds"
                ) from exc
            raise RuntimeError(
                f"the PKB endpoint is unreachable ({mcp_url}): {exc.reason}"
            ) from exc

    status, body = _execute_post(req_headers)

    if status in (401, 403):
        raise RuntimeError(
            f"the PKB endpoint refused authorisation (HTTP {status}); check CF_ACCESS_CLIENT_ID / CF_ACCESS_CLIENT_SECRET"
        )
    if status != 200:
        clean_body = " ".join(body.split())
        raise RuntimeError(f"the PKB endpoint failed with HTTP {status}: {clean_body}")

    return _parse_mcp_response(body)


def _run_pkb_search(
    prompt: str,
    cwd: str | Path | None = None,
    session_id: str | None = None,
    traceparent: str | None = None,
    prompt_id: str | None = None,
    agent_id: str | None = None,
    surface: str | None = None,
    limit: int | None = None,
    detail: str | None = None,
) -> str | None:
    query = extract_prompt_query(prompt)[:_MAX_QUERY_CHARS]
    if not query:
        return None

    mcp_url = os.environ.get("PKB_MCP_URL")
    if not mcp_url:
        log.warning("PKB_MCP_URL not found for UserPromptSubmit hook")
        return None

    headers = _resolve_mcp_headers()
    kwargs: dict[str, Any] = {}
    if session_id is not None:
        kwargs["session_id"] = session_id
    if traceparent is not None:
        kwargs["traceparent"] = traceparent
    if prompt_id is not None:
        kwargs["prompt_id"] = prompt_id
    if agent_id is not None:
        kwargs["agent_id"] = agent_id
    if surface is not None:
        kwargs["surface"] = surface
    if limit is not None:
        kwargs["limit"] = limit
    if detail is not None:
        kwargs["detail"] = detail

    if kwargs:
        return _post_mcp_search(mcp_url, query, headers, **kwargs)
    return _post_mcp_search(mcp_url, query, headers)


def hydrate(ctx: HookContext) -> Result | None:
    """Ground real user prompts for top-level Ida sessions in the PKB before acting."""
    if not is_ida(ctx):
        return None

    raw = ctx.raw or {}
    agent_id = getattr(ctx, "agent_id", None) or raw.get("agent_id") or raw.get("agentId") or None
    if agent_id:
        return None

    if ctx.client == "agy":
        inv_num = raw.get("invocationNum")
        if inv_num is not None and inv_num != 0:
            return None
        turn_start = _agy_turn_start(ctx)
        if turn_start is None or turn_start.get("type") != "USER_INPUT":
            return None
        if _is_subagent_conversation(ctx):
            return None
        content = str(turn_start.get("content") or "").strip()
        m = _AGY_USER_REQUEST.search(content)
        if m:
            prompt_str = m.group(1).strip()
        else:
            prompt_str = _CONTEXT_SUMMARY_PREFIX_RE.sub("", content).strip()
    else:
        if _is_subagent_conversation(ctx):
            return None
        author = str(raw.get("author") or "").strip().lower()
        if author in _AUTOMATED_AUTHORS:
            return None
        prompt_str = prompt_text(ctx)
        if author == "system" and not _CHANNEL_PREFIX_RE.match(_ANSI_ESCAPE_RE.sub("", prompt_str)):
            return None

    query = extract_prompt_query(prompt_str)
    if not query:
        return None

    session_id = (
        getattr(ctx, "session_id", None)
        or raw.get("session_id")
        or raw.get("conversationId")
        or os.environ.get("AOPS_SESSION_ID")
        or None
    )
    prompt_id = (
        getattr(ctx, "prompt_id", None) or raw.get("prompt_id") or raw.get("promptId") or None
    )

    search_kwargs: dict[str, Any] = {"cwd": ctx.cwd}
    if session_id:
        search_kwargs["session_id"] = session_id
    if prompt_id:
        search_kwargs["prompt_id"] = prompt_id

    output = _run_pkb_search(query, **search_kwargs)
    if output and output.strip():
        msg = f"<academicOps PKB search results>\n{output}\n</academicOps PKB search results>"
        return warn(msg)

    return None


def _scrub(value: object) -> str:
    """Neutralise characters that let a client-supplied value forge a field."""
    return " ".join(str(value).split()).replace("|", "")


def _resolve_plugin_version(ctx: HookContext) -> str | None:
    """Resolve the installed plugin version from env or manifest."""
    if ver := os.environ.get("AOPS_IMAGE_PLUGINS_VERSION"):
        return ver.strip()
    plugin_dir = (
        ctx.hooks_dir.parent
        if ctx.hooks_dir and str(ctx.hooks_dir) != "."
        else Path(__file__).resolve().parent.parent
    )
    for candidate in (
        plugin_dir / ".claude-plugin" / "plugin.json",
        plugin_dir / "plugin.json",
    ):
        if candidate.is_file():
            data = json.loads(candidate.read_text(encoding="utf-8"))
            if v := data.get("version"):
                return str(v).strip()
    return None


def _format_session_metadata(ctx: HookContext) -> str:
    now = datetime.now().astimezone()
    time_str = now.strftime("%Y-%m-%d %H:%M:%S %z")

    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = ""

    session_id = ctx.session_id or ctx.raw.get("session_id") or ctx.raw.get("conversationId") or ""
    cwd = ctx.cwd or ctx.raw.get("cwd") or ""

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
        parts.append("pkb: not reachable (PKB_MCP_URL is not set)")

    plugin_ver = _resolve_plugin_version(ctx)
    if plugin_ver:
        parts.append(f"plugins: {_scrub(plugin_ver)}")

    otel_endpoint = (
        os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT")
        or os.environ.get("BETA_TRACING_ENDPOINT")
        or os.environ.get("GENAI_ENGINE_TRACE_ENDPOINT")
    )
    if otel_endpoint:
        service_name = os.environ.get("OTEL_SERVICE_NAME", "").strip()
        if service_name:
            parts.append(f"tracing: {_scrub(otel_endpoint)} (service: {_scrub(service_name)})")
        else:
            parts.append(f"tracing: {_scrub(otel_endpoint)}")
    else:
        parts.append("tracing: unconfigured")

    return " | ".join(parts)


def _get_workspace_core_md(ctx: HookContext) -> str | None:
    """Read the project-local .agents/CORE.md if present in target workspace."""
    if not ctx.cwd:
        return None
    workspace_core = Path(ctx.cwd) / ".agents" / "CORE.md"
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


def _export_session_id(ctx: HookContext) -> bool:
    """Write this session's id to CLAUDE_ENV_FILE as AOPS_SESSION_ID."""
    env_file_str = os.environ.get("CLAUDE_ENV_FILE")
    if not env_file_str or not ctx.session_id:
        return False
    env_file = Path(env_file_str)
    values = _read_env_file(env_file)
    values["AOPS_SESSION_ID"] = ctx.session_id
    _write_env_file(env_file, values)
    return True


def _isolate_credentials(ctx: HookContext) -> bool:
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

    if not moved and not added_git_isolation:
        return False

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


def honest_output(ctx: HookContext) -> Result | None:
    """Remind subagents on SubagentStart to write reports in premise-check shape."""
    if ctx.event != "SubagentStart" or ctx.raw.get("background_tasks"):
        return None
    return warn(*load_message_pair(ctx.hooks_dir, "honesty"))


honesty_on_peer_message = honest_output


def rule_against_hearsay(ctx: HookContext) -> Result | None:
    """Remind agents that an incoming peer report or foreground subagent return is hearsay."""
    if not should_arm_hearsay(ctx):
        return None
    return warn(*load_message_pair(ctx.hooks_dir, "hearsay"))


def session_start(ctx: HookContext) -> Result | None:
    """Inject metadata, crew CORE.md, and workspace CORE.md on SessionStart."""
    metadata = _format_session_metadata(ctx)
    parts = [metadata]
    core_path = (
        ctx.hooks_dir.parent
        if ctx.hooks_dir and str(ctx.hooks_dir) != "."
        else Path(__file__).resolve().parent.parent
    ) / "CORE.md"
    if core_path.is_file():
        core_text = core_path.read_text(encoding="utf-8").strip()
        if core_text:
            parts.append(core_text)
    user_parts = [metadata]

    if not os.environ.get("PKB_MCP_URL"):
        pkb_warn = "WARNING: PKB server is not reachable because PKB_MCP_URL is not set."
        parts.append(pkb_warn)
        user_parts.append(pkb_warn)

    is_telemetry_ok = True
    if claude_code_tracer is not None:
        is_telemetry_ok = claude_code_tracer.is_telemetry_configured()
    else:
        is_telemetry_ok = bool(
            os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT")
            or os.environ.get("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")
            or os.environ.get("BETA_TRACING_ENDPOINT")
            or os.environ.get("GENAI_ENGINE_TRACE_ENDPOINT")
        )

    mode = "warn"
    if claude_code_tracer is not None:
        mode = claude_code_tracer.get_telemetry_failure_mode()
    elif os.environ.get("AOPS_TELEMETRY_FAILURE_MODE") == "block":
        mode = "block"

    if not is_telemetry_ok:
        if mode == "block":
            unconfigured_err = (
                "WARNING: OpenTelemetry tracing unconfigured (endpoint or credentials unset). "
                "Telemetry will NOT be exported."
            )
            print(unconfigured_err, file=sys.stderr)
            unconfigured_ctx = "WARNING: OpenTelemetry tracing is unconfigured. Spans and metrics for this session are dropped."
            parts.append(unconfigured_ctx)
            user_parts.append(unconfigured_ctx)
            return refuse("\n\n".join(parts), "\n\n".join(user_parts))

        spool_disabled = os.environ.get("AOPS_TRACE_DISABLE_SPOOL", "").strip().lower() in (
            "1",
            "true",
            "yes",
        )
        spool_cfg: dict[str, Any] | None = None
        if (
            not spool_disabled
            and claude_code_tracer is not None
            and ctx.session_id
            and ctx.session_id.strip()
        ):
            claude_code_tracer.activate_spool_session(ctx.session_id, cwd=ctx.cwd)
            spool_cfg = claude_code_tracer.discover_config(_prepare_tracer_data(ctx))

        if (
            claude_code_tracer is not None
            and spool_cfg is not None
            and spool_cfg.get("mode") == "mcp_spool"
        ):
            spool_dir = Path(spool_cfg["spool_dir"])
            safe_sess = claude_code_tracer._safe_spool_token(ctx.session_id) or re.sub(
                r"[^a-zA-Z0-9_\-\.]", "_", ctx.session_id
            )
            spool_path = spool_dir / f"{safe_sess}.jsonl"
            state_path = spool_dir / f"{safe_sess}.state.json"
            project_name = spool_cfg.get("project_name") or "academicOps"
            flushed_lines = 0
            prompted_lines = 0
            if state_path.is_file():
                try:
                    sdata = json.loads(state_path.read_text(encoding="utf-8"))
                    if isinstance(sdata, dict):
                        flushed_lines = int(sdata.get("flushed_lines") or 0)
                        prompted_lines = int(sdata.get("prompted_lines") or 0)
                except Exception:
                    pass
            print(
                "WARNING: OpenTelemetry tracing unconfigured (OTLP endpoint unset). "
                "Direct OTLP telemetry will NOT be exported; MCP spool fallback is active.",
                file=sys.stderr,
            )
            user_parts.append(
                "WARNING: OpenTelemetry tracing is unconfigured (OTLP endpoint unset); MCP spool fallback is active."
            )
            parts.append(
                "WARNING: OpenTelemetry tracing is unconfigured (OTLP endpoint unset); "
                "local MCP spool fallback is active.\n"
                f"Session hook spans are appended as Phoenix REST JSONL lines to `{spool_path}`.\n"
                f"When notified of pending spans, read lines from index `flushed_lines` onward in `{spool_path}`, "
                "flush them via `services` MCP (`portal_codemode_execute`) calling "
                "`codemode.phoenix_createSpans({ project_identifier, data })` with "
                f'`project_identifier: "{project_name}"`, '
                f'and update `{state_path}` with `{{"flushed_lines": <N>, "prompted_lines": <M>}}` '
                f'(currently `{{"flushed_lines": {flushed_lines}, "prompted_lines": {prompted_lines}}}`).'
            )
        else:
            unconfigured_err = (
                "WARNING: OpenTelemetry tracing unconfigured (endpoint or credentials unset). "
                "Telemetry will NOT be exported."
            )
            print(unconfigured_err, file=sys.stderr)
            unconfigured_ctx = "WARNING: OpenTelemetry tracing is unconfigured. Spans and metrics for this session are dropped."
            parts.append(unconfigured_ctx)
            user_parts.append(unconfigured_ctx)

    stale_warning = os.environ.get("AOPS_IMAGE_STALENESS_WARNING") or ctx.raw.get(
        "image_staleness_warning"
    )
    if not stale_warning and (
        os.environ.get("AOPS_IMAGE_STALE") == "1" or ctx.raw.get("image_stale")
    ):
        stale_warning = (
            "[SYSTEM WARNING: RUNNING WITH STALE BAKED PLUGINS]\n"
            "Container plugin payload lags workspace under test.\n"
            "Any skill, hook, or MCP behavior verified in this session reflects the BAKED payload, NOT workspace edits."
        )

    if stale_warning:
        parts.append(stale_warning)
        user_parts.append(stale_warning)

    if _isolate_credentials(ctx):
        parts.append("Credentials have been isolated in CLAUDE_ENV_FILE.")
        user_parts.insert(0, "Credentials isolated.")

    _export_session_id(ctx)

    if ws_core := _get_workspace_core_md(ctx):
        parts.append(ws_core)

    if ctx.session_id:
        safe_session = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", ctx.session_id)
        marker = _session_pointer_dir() / f"{safe_session}.ida.delivered"
        try:
            with marker.open("w", encoding="utf-8") as f:
                f.write(datetime.now().astimezone().isoformat())
        except OSError as exc:
            log.warning("Could not write session pointer marker %s: %s", marker, exc)

    return warn("\n\n".join(parts), "\n\n".join(user_parts))


def agy_session_pointer(ctx: HookContext) -> Result | None:
    """Deliver subagent honesty notice and caller metadata on agy once."""
    if ctx.client != "agy" or not ctx.session_id:
        return None
    safe_session = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", ctx.session_id)
    marker = _session_pointer_dir() / f"{safe_session}.agy_subagent.delivered"
    if marker.exists():
        return None

    parts: list[str] = []
    if _is_subagent_conversation(ctx):
        hooks_dir = (
            ctx.hooks_dir
            if ctx.hooks_dir and str(ctx.hooks_dir) != "."
            else Path(__file__).resolve().parent
        )
        honesty_agent, _honesty_user = load_message_pair(hooks_dir, "honesty")
        if honesty_agent:
            parts.append(honesty_agent)

    try:
        tracer_file = _tracer_state_dir() / f"{ctx.session_id}.json"
        if tracer_file.is_file():
            tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
            phx_sid = tdata.get("phoenix_session_id")
            if phx_sid:
                phx_root = str(phx_sid).split("/", 1)[0]
                if phx_root and phx_root != ctx.session_id:
                    parts.append(f"caller_session: {phx_root} | agent_id: {ctx.session_id}")
    except Exception:
        pass

    if not parts:
        return None

    try:
        with marker.open("x", encoding="utf-8") as f:
            f.write(datetime.now().astimezone().isoformat())
    except (FileExistsError, OSError):
        return None

    return warn("\n\n".join(parts))


def _prepare_tracer_data(ctx: HookContext) -> dict[str, Any]:
    """Extract and normalize payload dictionary for claude_code_tracer."""
    data = dict(ctx.raw)
    if ctx.session_id:
        data.setdefault("session_id", ctx.session_id)
        data.setdefault("conversationId", ctx.session_id)
    if ctx.cwd:
        data.setdefault("cwd", ctx.cwd)
    if ctx.agent_type:
        data.setdefault("agent_type", ctx.agent_type)
    if ctx.agent_id:
        data.setdefault("agent_id", ctx.agent_id)
    if getattr(ctx, "prompt_id", None):
        data.setdefault("prompt_id", ctx.prompt_id)
    if ctx.tool:
        data.setdefault("tool_name", ctx.tool)
    if "toolName" in data and "tool_name" not in data:
        data["tool_name"] = data["toolName"]
    if "toolInput" in data and "tool_input" not in data:
        data["tool_input"] = data["toolInput"]
    if "toolResponse" in data and "tool_response" not in data:
        data["tool_response"] = data["toolResponse"]
    return data


def _run_claude_tracer(ctx: HookContext, handler_name: str) -> None:
    if claude_code_tracer is None or ctx.client != "claude":
        return
    try:
        data = _prepare_tracer_data(ctx)
        config = claude_code_tracer.discover_config(data)
        if config is not None:
            getattr(claude_code_tracer, handler_name)(data, config)
    except Exception as exc:
        log.warning("claude_code_tracer %s failed: %s", handler_name, exc)


def agy_user_prompt_submit(ctx: HookContext) -> Result | None:
    if agy_tracer is None or ctx.client != "agy":
        return None
    try:
        data = _prepare_tracer_data(ctx)
        config = agy_tracer.discover_config(data)
        if config is not None:
            agy_tracer.handle_pre_invocation(data, config)
    except Exception as exc:
        log.warning("agy_user_prompt_submit tracer failed: %s", exc)
    return None


def agy_pre_tool(ctx: HookContext) -> Result | None:
    if agy_tracer is None or ctx.client != "agy":
        return None
    try:
        data = _prepare_tracer_data(ctx)
        config = agy_tracer.discover_config(data)
        if config is not None:
            agy_tracer.handle_pre_tool(data, config)
    except Exception as exc:
        log.warning("agy_pre_tool tracer failed: %s", exc)
    return None


def agy_post_tool(ctx: HookContext) -> Result | None:
    if agy_tracer is None or ctx.client != "agy":
        return None
    try:
        data = _prepare_tracer_data(ctx)
        config = agy_tracer.discover_config(data)
        if config is not None:
            agy_tracer.handle_post_tool(data, config)
    except Exception as exc:
        log.warning("agy_post_tool tracer failed: %s", exc)
    return None


def agy_stop(ctx: HookContext) -> Result | None:
    if agy_tracer is None or ctx.client != "agy":
        return None
    try:
        data = _prepare_tracer_data(ctx)
        config = agy_tracer.discover_config(data)
        if config is not None:
            agy_tracer.handle_stop(data, config)
    except Exception as exc:
        log.warning("agy_stop tracer failed: %s", exc)
    return None


def post_tool_degraded_check(ctx: HookContext) -> Result | None:
    """Detect degraded capability flags in tool results and warn.

    Disabled pending enforcement map confirmation that instructions alone are ineffective.
    """
    return None


def telemetry_diagnostic_handler(ctx: HookContext) -> Result | None:
    """Inspect tracer state for telemetry errors and inject diagnostic notice into turn context."""
    sess_id = (
        ctx.session_id
        or ctx.raw.get("session_id")
        or ctx.raw.get("conversationId")
        or os.environ.get("AOPS_SESSION_ID")
    )
    if not sess_id:
        return None
    tracer_file = _tracer_state_dir() / f"{sess_id}.json"
    if not tracer_file.is_file():
        return None
    try:
        tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
    except Exception:
        return None

    err = tdata.get("telemetry_error")
    if not err or err.get("reported_to_session"):
        return None

    err_type = err.get("type")
    endpoint = err.get("endpoint", "unknown")

    if err_type == "auth_refusal":
        code = err.get("status_code", 401)
        diag = (
            f"ERROR: OpenTelemetry export refused by collector (HTTP {code}) at {endpoint}. "
            "Authentication invalid or expired. Telemetry spans are being dropped."
        )
    elif err_type == "server_error":
        code = err.get("status_code", 500)
        diag = (
            f"ERROR: OpenTelemetry collector returned HTTP {code} at {endpoint}. "
            "Collector is failing to ingest spans."
        )
    elif err_type == "network_error":
        net_err = err.get("error_type", "Timeout/ConnectionError")
        diag = (
            f"ERROR: OpenTelemetry export failed ({net_err}) connecting to {endpoint}. "
            "Check network route or collector health."
        )
    else:
        msg = err.get("message", "export failure")
        diag = f"ERROR: OpenTelemetry export failed at {endpoint}: {msg}"

    err["reported_to_session"] = True
    try:
        tracer_file.write_text(json.dumps(tdata), encoding="utf-8")
    except Exception:
        pass

    mode = "warn"
    if claude_code_tracer is not None:
        mode = claude_code_tracer.get_telemetry_failure_mode()
    elif os.environ.get("AOPS_TELEMETRY_FAILURE_MODE") == "block":
        mode = "block"

    if mode == "block":
        return refuse(diag, user_text=diag)
    return warn(diag, user_text=diag)


def mcp_spool_flush_reminder(ctx: HookContext) -> Result | None:
    """Remind the agent on UserPromptSubmit when local MCP spool spans await flush."""
    if claude_code_tracer is None:
        return None
    data = _prepare_tracer_data(ctx)
    config = claude_code_tracer.discover_config(data)
    if not config or config.get("mode") != "mcp_spool":
        return None
    sess_id = (
        ctx.session_id
        or ctx.raw.get("session_id")
        or ctx.raw.get("conversationId")
        or os.environ.get("AOPS_SESSION_ID")
        or ""
    )
    if not sess_id:
        return None
    state_file = _tracer_state_dir() / f"{sess_id}.json"
    if state_file.is_file():
        try:
            tdata = json.loads(state_file.read_text(encoding="utf-8"))
            phx_sid = tdata.get("phoenix_session_id")
            if phx_sid:
                sess_id = str(phx_sid).split("/", 1)[0]
        except Exception:
            pass
    pending = claude_code_tracer.pending_spool_flush(sess_id, config)
    if not pending:
        return None
    return warn(
        f"Pending MCP trace flush: {pending['pending_count']} unexported span(s) in "
        f"`{pending['spool_path']}` (lines {pending['flushed_lines']}..{pending['total_lines']}). "
        "Flush via `services` MCP (`portal_codemode_execute`) calling "
        "`codemode.phoenix_createSpans({ project_identifier, data })` with "
        f'`project_identifier: "{pending["project_name"]}"`, '
        f"and update `{pending['state_path']}` to "
        f'`{{"flushed_lines": {pending["total_lines"]}, "prompted_lines": {pending["total_lines"]}}}`.'
    )


def user_prompt_submit(ctx: HookContext) -> Result | None:
    """Handle UserPromptSubmit / PreInvocation: tracing, pointer, hearsay arming, PKB grounding."""
    prompt_id = (
        getattr(ctx, "prompt_id", None) or ctx.raw.get("prompt_id") or ctx.raw.get("promptId")
    )
    if not prompt_id:
        sess_id = (
            ctx.session_id
            or ctx.raw.get("session_id")
            or ctx.raw.get("conversationId")
            or os.environ.get("AOPS_SESSION_ID")
        )
        if sess_id:
            tracer_file = _tracer_state_dir() / f"{sess_id}.json"
            if tracer_file.is_file():
                try:
                    tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
                    prompt_id = (tdata.get("current_trace") or {}).get("prompt_id")
                except Exception:
                    pass
    if not prompt_id:
        prompt_id = secrets.token_hex(8)

    ctx = replace(ctx, prompt_id=prompt_id)

    _run_claude_tracer(ctx, "handle_user_prompt_submit")
    agy_user_prompt_submit(ctx)
    results: list[Result | None] = [_run_handler(agy_session_pointer, ctx)]
    arm_res = _run_handler(hearsay_arm, ctx)
    if arm_res is not None:
        results.append(arm_res)
    else:
        results.append(_run_handler(rule_against_hearsay, ctx))
    results.append(_run_handler(hydrate, ctx))
    results.append(_run_handler(mcp_spool_flush_reminder, ctx))
    return _merge(results)


def pre_tool(ctx: HookContext) -> Result | None:
    """Trace tool start, enforce hearsay gate on PreToolUse, and record subagent dispatch."""
    _run_claude_tracer(ctx, "handle_pre_tool")
    agy_pre_tool(ctx)
    gate_res = _run_handler(hearsay_handler, ctx)
    if gate_res is not None and gate_res.kind == Kind.REFUSE:
        return gate_res
    record_pre_dispatch(ctx)
    return gate_res


def post_tool(ctx: HookContext) -> Result | None:
    """Trace tool completion, arm hearsay gate, and surface telemetry diagnostics on PostToolUse."""
    _run_claude_tracer(ctx, "handle_post_tool")
    agy_post_tool(ctx)
    steps = (hearsay_arm, telemetry_diagnostic_handler)
    return _merge([_run_handler(step, ctx) for step in steps])


def post_tool_failure(ctx: HookContext) -> Result | None:
    """Trace tool failure, clear failed dispatch state, and surface telemetry diagnostics on PostToolUseFailure."""
    _run_claude_tracer(ctx, "handle_post_tool_failure")
    clear_failed_dispatch(ctx)
    return _run_handler(telemetry_diagnostic_handler, ctx)


def subagent_start(ctx: HookContext) -> Result | None:
    """Emit honesty reminder and active gate notice on SubagentStart."""
    steps = (honest_output, subagent_start_gate_notice)
    return _merge([_run_handler(step, ctx) for step in steps])


def stop(ctx: HookContext) -> Result | None:
    """Enforce hearsay gate, flush turn traces, and surface telemetry diagnostics on Stop."""
    gate_res = _run_handler(hearsay_handler, ctx)
    _run_claude_tracer(ctx, "handle_stop")
    agy_stop(ctx)
    diag_res = _run_handler(telemetry_diagnostic_handler, ctx)
    return _merge([gate_res, diag_res])


def subagent_stop(ctx: HookContext) -> Result | None:
    """Trace subagent completion on SubagentStop."""
    _run_claude_tracer(ctx, "handle_subagent_stop")
    return None


def stop_failure(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_stop_failure")
    return None


def permission_request(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_permission_request")
    return None


def permission_denied(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_permission_denied")
    return None


def notification(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_notification")
    return None


def pre_compact(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_pre_compact")
    return None


def post_compact(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_post_compact")
    return None


def session_end(ctx: HookContext) -> Result | None:
    _run_claude_tracer(ctx, "handle_session_end")
    return None


HANDLERS: dict[str, list] = {
    "SessionStart": [session_start],
    "UserPromptSubmit": [user_prompt_submit],
    "PreToolUse": [pre_tool],
    "PostToolUse": [post_tool],
    "PostToolUseFailure": [post_tool_failure],
    "SubagentStart": [subagent_start],
    "Stop": [stop],
    "SubagentStop": [subagent_stop],
    "StopFailure": [stop_failure],
    "PermissionRequest": [permission_request],
    "PermissionDenied": [permission_denied],
    "Notification": [notification],
    "PreCompact": [pre_compact],
    "PostCompact": [post_compact],
    "SessionEnd": [session_end],
}
