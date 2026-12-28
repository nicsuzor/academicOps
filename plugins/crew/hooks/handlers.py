from __future__ import annotations

"""crew hook handlers (session setup, PKB prompt grounding, OTel tracing)."""

import contextlib
import html
import json
import logging
import os
import re
import secrets
import shlex
import socket
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from dispatch import (
    _AGY_USER_REQUEST,
    HookContext,
    Result,
    _agy_turn_start,
    _is_subagent_conversation,
    _run_handler,
    prompt_text,
    refuse,
    warn,
)

Handler = Callable[[HookContext], Result | None]

log = logging.getLogger("aops.ida.handlers")

try:
    import claude_code_tracer
except ImportError as exc:
    claude_code_tracer = None
    log.warning(
        "claude_code_tracer did not import (%s) -- OTel tracing is disabled for every hook",
        exc,
    )

try:
    import agy_tracer
except ImportError as exc:
    agy_tracer = None
    log.warning("agy_tracer did not import (%s)", exc)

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


# Measured 2026-12-28 through the MCP portal: one search took 1.7-5.1s, so a 5s
# limit dropped working searches. This hook runs before every prompt, so a
# stalled PKB holds up a turn for this long per round of searches.
_SEARCH_TIMEOUT_SECONDS = 10

# Measured 2026-09-12: payload size for 5 results was 3.5-6.4KB (p95). This
# hook fires on every single UserPromptSubmit -- the highest-frequency
# injection point in the framework -- and has no ceiling of its own beyond
# the backend's default result count and format. Set well above the measured p95
# so normal output is never touched; it only bites if the backend's output
# grows unexpectedly large.
_MAX_INJECT_CHARS = 8000
_TRUNCATION_MARKER = "\n[...truncated, output exceeded injection budget...]"
_MAX_QUERY_CHARS = 8192
_MAX_SEARCHES_PER_TURN = 6
# The PKB ranks one search at a time and withholds the matches of any that waits
# too long. Same day: 6 or 12 at once lost some, 4 at once lost none.
_MAX_SEARCHES_AT_ONCE = 3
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

# claude.ai Projects and Duet deliver a turn as XML: the user's message in a
# `<wake>`, and messages a coordinator hands on as `<cited>` entries in a relay.
# Text inside is escaped, so a message cannot close its own tag. The opening
# `<session-context>` holds instructions and memory, never the turn's message.
_PROJECT_ENVELOPE_RE = re.compile(
    r"^\s*<(?:session-context|system-note|coordinator-relay|relay|wake)(?=[\s>])"
)
_PROJECT_SESSION_CONTEXT_RE = re.compile(
    r"<session-context\b([^>]*)>.*?</session-context\1>", re.DOTALL
)
_PROJECT_USER_MESSAGE_RE = re.compile(
    r"<message\b(?=[^>]*\strigger=\"true\")(?=[^>]*\sfrom=\"human\")(?=[^>]*\strust=\"principal\")"
    r"[^>]*>(.*?)</message>"
    r"|<cited\b(?=[^>]*\sid=\"cmsg_)(?=[^>]*\sauthor=\"user\")[^>]*>(.*?)</cited>",
    re.DOTALL,
)

_AUTOMATED_AUTHORS = frozenset({"loop_wakeup", "schedule_wakeup", "poll_event"})
# A blank line, a list item, or a line break that ends a sentence (not a hard wrap).
_TOPIC_BREAK_RE = re.compile(r"\n[ \t]*(?:\n|(?=(?:[-*•+]|\d+[.)])[ \t]))|(?<=[.?!])[ \t]*\n")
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

    Matches bare names (e.g. 'ida', 'james'), namespaced forms (e.g. 'ida:ida',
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


def _cap_output(out: str, limit: int = _MAX_INJECT_CHARS) -> str:
    """Bound injected payload size, independent of what the backend returns."""
    if len(out) <= limit:
        return out
    cutoff = limit - len(_TRUNCATION_MARKER)
    return out[:cutoff].rstrip() + _TRUNCATION_MARKER


def _has_non_channel_wrapper(text: str) -> bool:
    return bool(_PEER_PREAMBLE.match(text) or _NON_CHANNEL_WRAPPER_RE.match(text))


def _project_user_text(text: str) -> str:
    """Return only the user's own messages from a Projects or Duet turn envelope."""
    turn = _PROJECT_SESSION_CONTEXT_RE.sub("", text)
    messages = (m.group(1) or m.group(2) or "" for m in _PROJECT_USER_MESSAGE_RE.finditer(turn))
    return "\n".join(html.unescape(m).strip() for m in messages).strip()


def _earlier_batch_prompts(raw: dict[str, Any]) -> list[str]:
    """Return the messages delivered with this prompt that got no hook call of their own.

    Messages queued together open one turn, and Claude Code runs UserPromptSubmit
    for the last only. It has already written the others to the transcript, marked
    ``queueTranscriptOnly``.
    """
    transcript = Path(str(raw.get("transcript_path") or ""))
    if not transcript.is_file():
        return []
    prompts: list[str] = []
    for line in reversed(transcript.read_text(encoding="utf-8", errors="replace").splitlines()):
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(entry, dict):
            continue
        if entry.get("type") == "assistant":
            break
        if entry.get("type") != "user":
            continue
        if entry.get("queueTranscriptOnly"):
            content = (entry.get("message") or {}).get("content") or ""
            if isinstance(content, list):
                content = "\n".join(b.get("text") or "" for b in content if isinstance(b, dict))
            # An isMeta entry is not the user's own: search only the user messages it
            # quotes in a Projects or Duet envelope. Entries carry no author to check.
            prompts.append(_project_user_text(content) if entry.get("isMeta") else content)
        elif entry.get("promptId") != raw.get("prompt_id"):
            break
    return prompts[::-1]


def extract_prompt_query(prompt: str) -> str:
    """Extract searchable text from a real user prompt or `<channel>` envelope.

    A Projects or Duet turn envelope is reduced to the user's own messages in it,
    so an automated wake or a coordinator's note is never searched.

    Unwraps at most one outer `<channel ...>...</channel>` envelope (e.g.
    Telegram, Discord, Slack). Rejects peer preambles and non-channel
    system/peer/agent/command/reminder wrappers -- both at top level and nested
    inside `<channel>` -- returning an empty string so zero peer or automated
    envelopes are searched. ANSI escape codes are removed and surrounding
    whitespace stripped.

    Skips argument-less slash commands (`/cmd`) as well as `/pull` and
    `/crew:pull` (bare or with arguments) by returning an empty string so no
    PKB search runs. Other slash commands with arguments (`/cmd <arg>`) send
    `<arg>` whole up to 8 KB.
    """
    if not prompt:
        return ""
    text = _ANSI_ESCAPE_RE.sub("", prompt).strip()
    if _PROJECT_ENVELOPE_RE.match(text):
        text = _project_user_text(text)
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
        if cmd_base in ("/pull", "/crew:pull") or len(parts) == 1:
            return ""
        arg = parts[1].strip()
        if not arg:
            return ""
        return arg[:_MAX_QUERY_CHARS]

    return text[:_MAX_QUERY_CHARS]


def _preview(query: str) -> str:
    """One line naming a search by how its text starts."""
    line = " ".join(query.split())
    return line if len(line) <= 80 else line[:80].rstrip() + "..."


def _split_topics(messages: list[str]) -> list[str]:
    """Split each message where its author did, into the parts to search this turn.

    The PKB scores a query as a whole, so a message covering several things
    matches records about none of them. Over the turn's limit, the shortest
    neighbours within a message are joined.
    """
    split = [
        [p.strip() for p in _TOPIC_BREAK_RE.split(m.replace("\r\n", "\n")) if re.search(r"\w", p)]
        for m in messages
    ]
    while sum(map(len, split)) > _MAX_SEARCHES_PER_TURN:
        pairs = [(parts, i) for parts in split for i in range(len(parts) - 1)]
        if not pairs:
            break
        parts, i = min(pairs, key=lambda pair: sum(map(len, pair[0][pair[1] : pair[1] + 2])))
        parts[i : i + 2] = ["\n".join(parts[i : i + 2])]
    return list(dict.fromkeys(part for parts in split for part in parts))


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
    env_dir = os.environ.get("AOPS_TRACER_STATE_DIR")
    if env_dir:
        return Path(env_dir)
    if claude_code_tracer is not None and hasattr(claude_code_tracer, "_tracer_state_dir"):
        return claude_code_tracer._tracer_state_dir()
    if claude_code_tracer is not None and hasattr(claude_code_tracer, "STATE_DIR"):
        return Path(claude_code_tracer.STATE_DIR)
    return Path.home() / ".claude" / "tracer"


def _update_tracer_state_locked(sess_id: str, mutate: Callable[[dict[str, Any]], bool]) -> None:
    """Read-modify-write the tracer state file atomically under the session lock."""
    tracer_file = _tracer_state_dir() / f"{sess_id}.json"
    if not tracer_file.is_file():
        return
    lock_cm = (
        claude_code_tracer._session_lock(sess_id)
        if claude_code_tracer is not None and hasattr(claude_code_tracer, "_session_lock")
        else contextlib.nullcontext()
    )
    tmp_path: str | None = None
    with lock_cm:
        if not tracer_file.is_file():
            return
        tdata = json.loads(tracer_file.read_text(encoding="utf-8"))
        if not mutate(tdata):
            return
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=tracer_file.parent,
                prefix=f".{tracer_file.name}.",
                delete=False,
            ) as tmp:
                tmp_path = tmp.name
                tmp.write(json.dumps(tdata))
            os.replace(tmp_path, tracer_file)
            tmp_path = None
        finally:
            if tmp_path is not None:
                with contextlib.suppress(OSError):
                    os.unlink(tmp_path)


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

    if claude_code_tracer is not None:
        env_tp = claude_code_tracer._env_trace_context()[2]
        if env_tp:
            return env_tp

    trace_id = secrets.token_hex(16)
    span_id = secrets.token_hex(8)
    return f"00-{trace_id}-{span_id}-01"


def _parse_mcp_response(raw_body: str) -> str:
    """Return a search reply's text, empty when nothing matched; raise when it holds no result."""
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

    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"PKB MCP error: {data['error']}")

    result = data.get("result") if isinstance(data, dict) else None
    if not isinstance(result, dict) or "content" not in result:
        raise RuntimeError("the PKB endpoint's reply held no search result")
    content = result["content"]
    texts = []
    for item in content:
        if isinstance(item, dict):
            text = item.get("text", "")
            if text:
                texts.append(text)
        else:
            texts.append(str(item))

    if result.get("isError"):
        raise RuntimeError(f"PKB search error: {' '.join(' '.join(texts).split())}")
    structured = result.get("structuredContent") or {}
    if structured.get("reranker_degraded") and not structured.get("count"):
        raise RuntimeError("the PKB was too busy to rank this search and withheld its matches")

    out = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", "\n".join(texts)).strip()
    return _cap_output(out)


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


def _resolve_mcp_tool_prefix(mcp_url: str) -> str:
    """Resolve the MCP tool-name prefix, defaulting to ``pkb_`` on HTTPS portal URLs."""
    prefix = os.environ.get("PKB_MCP_TOOL_PREFIX")
    if prefix is None:
        return "pkb_"
    if not prefix and urllib.parse.urlsplit(mcp_url).scheme == "https":
        return "pkb_"
    return prefix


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
) -> str:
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
        try:

            def _sync_prompt(tdata: dict[str, Any]) -> bool:
                cur = tdata.get("current_trace")
                if isinstance(cur, dict) and cur.get("prompt_id") != pid:
                    cur["prompt_id"] = pid
                    return True
                return False

            _update_tracer_state_locked(sess_id, _sync_prompt)
        except Exception as exc:
            log.debug("Could not update prompt_id in tracer file for session %s: %s", sess_id, exc)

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

    prefix = _resolve_mcp_tool_prefix(mcp_url)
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
    query: str,
    cwd: str | Path | None = None,
    session_id: str | None = None,
    traceparent: str | None = None,
    prompt_id: str | None = None,
    agent_id: str | None = None,
    surface: str | None = None,
    limit: int | None = None,
    detail: str | None = None,
) -> str | None:
    """Return the search's text, empty when nothing matched, or None when no PKB is configured."""
    query = query[:_MAX_QUERY_CHARS]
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

    return _post_mcp_search(mcp_url, query, headers, **kwargs)


_JOB_REMINDER = (
    "If this message gives you a new job, start it from its workflow: get its steps and acceptance "
    "criteria from the workflow organiser before you look into it. 'Every job starts from its "
    "workflow' in your startup instructions says how, and what goes straight ahead instead."
)


def hydrate(ctx: HookContext) -> Result | None:
    """Ground real user prompts for interactive sessions in the PKB before acting."""
    if not _is_interactive_session(ctx):
        return None

    raw = ctx.raw or {}
    agent_id = getattr(ctx, "agent_id", None) or raw.get("agent_id") or raw.get("agentId") or None
    if agent_id:
        return None

    earlier: list[str] = []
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
        earlier = _earlier_batch_prompts(raw)

    messages = list(dict.fromkeys(filter(None, map(extract_prompt_query, [*earlier, prompt_str]))))
    queries = _split_topics(messages)
    if not queries:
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

    with ThreadPoolExecutor(max_workers=_MAX_SEARCHES_AT_ONCE) as pool:
        searches = [pool.submit(_run_pkb_search, query, **search_kwargs) for query in queries]
    failures = [exc for search in searches if (exc := search.exception())]
    if len(failures) == len(searches):
        raise failures[0]

    found: list[str] = []
    unmatched: list[str] = []
    for query, search in zip(queries, searches, strict=True):
        if search.exception():
            continue
        if (result := search.result()) is None:
            return None
        if out := result.strip():
            found.append(out)
        else:
            unmatched.append(f'No match in the PKB for: "{_preview(query)}"')

    sections = list(found)
    if found:
        share = _MAX_INJECT_CHARS // len(found) - len("\n\n") * (len(found) > 1)
        sections = [_cap_output(out, share) for out in found]
    if unmatched:
        sections.append("\n".join(unmatched))
    output = "\n\n".join(sections)
    msg = f"<academicOps PKB search results>\n{output}\n</academicOps PKB search results>\n{_JOB_REMINDER}"
    for query, search in zip(queries, searches, strict=True):
        if exc := search.exception():
            notice = f"aops hooks: handler 'hydrate' failed with {exc!r} for: \"{_preview(query)}\""
            print(notice, file=sys.stderr)
            msg += f"\n{notice}"
    return warn(msg)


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
        parts.append("pkb: prompt grounding off (PKB_MCP_URL unset)")

    plugin_ver = _resolve_plugin_version(ctx)
    if plugin_ver:
        parts.append(f"plugins: {_scrub(plugin_ver)}")

    otel_endpoint = os.environ.get("GENAI_ENGINE_TRACE_ENDPOINT")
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


def _write_gh_bot_hosts(bot_token: str) -> Path:
    """Write the bot GitHub token to a mode-0600 hosts.yml inside a mode-0700 dir."""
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
    """Append GIT_CONFIG_* entries delegating GitHub HTTPS auth to gh auth git-credential."""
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


def _isolate_credentials(ctx: HookContext | None = None) -> bool:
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

    # With a bot token, keep the secret out of CLAUDE_ENV_FILE (which Claude
    # Code inlines into shell command-line argv). Write it to a mode-0600
    # hosts.yml inside an isolated mode-0700 GH_CONFIG_DIR, export empty token
    # env vars to shadow any inherited personal token, and delegate git HTTPS
    # auth for GitHub hosts to `gh auth git-credential`.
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


def _is_interactive_session(ctx: HookContext) -> bool:
    """Return True for a session a user talks to: Ida, a crew container, or an unnamed session."""
    polecat_role = os.environ.get("POLECAT_ROLE", "").strip().lower()
    if polecat_role and polecat_role != "crew":
        return False

    agent_type = (ctx.agent_type or "").strip()
    if agent_type and not is_ida(ctx):
        return False

    if is_ida(ctx):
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


def session_start(ctx: HookContext) -> Result | None:
    """Inject metadata, crew CORE.md (when appropriate), and workspace CORE.md on SessionStart."""
    inject_core = _is_interactive_session(ctx)
    metadata = _format_session_metadata(ctx)
    parts = [metadata]
    if inject_core:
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
        pkb_warn = (
            "PKB prompt grounding is off: PKB_MCP_URL is unset. "
            "This affects only the hook. Use the PKB connector's tools as usual."
        )
        parts.append(pkb_warn)
        user_parts.append(pkb_warn)

    missing_trace_vars = [
        var
        for var in ("GENAI_ENGINE_TRACE_ENDPOINT", "GENAI_ENGINE_TRACE_PROTOCOL")
        if not os.environ.get(var, "").strip()
    ]

    mode = "warn"
    if claude_code_tracer is not None:
        mode = claude_code_tracer.get_telemetry_failure_mode()
    elif os.environ.get("AOPS_TELEMETRY_FAILURE_MODE") == "block":
        mode = "block"

    if missing_trace_vars:
        unset = " and ".join(missing_trace_vars)
        unconfigured_err = (
            f"WARNING: OpenTelemetry tracing unconfigured ({unset} unset). "
            "Telemetry will NOT be exported."
        )
        print(unconfigured_err, file=sys.stderr)
        unconfigured_ctx = (
            f"OpenTelemetry tracing is off: {unset} unset. "
            "This affects only session telemetry, not any tool or connector."
        )
        parts.append(unconfigured_ctx)
        user_parts.append(unconfigured_ctx)
        if mode == "block":
            return refuse("\n\n".join(parts), "\n\n".join(user_parts))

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
        parts.append("Credentials have been isolated.")
        user_parts.insert(0, "Credentials isolated.")

    _export_session_id(ctx)

    if ws_core := _get_workspace_core_md(ctx):
        parts.append(ws_core)

    if inject_core and ctx.session_id:
        safe_session = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", ctx.session_id)
        marker = _session_pointer_dir() / f"{safe_session}.ida.delivered"
        try:
            with marker.open("w", encoding="utf-8") as f:
                f.write(datetime.now().astimezone().isoformat())
        except OSError as exc:
            log.warning("Could not write session pointer marker %s: %s", marker, exc)

    return warn("\n\n".join(parts), "\n\n".join(user_parts))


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
    if getattr(ctx, "tool_use_id", None):
        data.setdefault("tool_use_id", ctx.tool_use_id)
    if getattr(ctx, "mcp_server", None):
        data.setdefault("mcp_server", ctx.mcp_server)
    if getattr(ctx, "duration_ms", None) is not None:
        data.setdefault("duration_ms", ctx.duration_ms)
    if ctx.tool:
        data.setdefault("tool_name", ctx.tool)
    if "toolName" in data and "tool_name" not in data:
        data["tool_name"] = data["toolName"]
    if "toolInput" in data and "tool_input" not in data:
        data["tool_input"] = data["toolInput"]
    if "toolResponse" in data and "tool_response" not in data:
        data["tool_response"] = data["toolResponse"]
    return data


def _run_claude_tracer(
    ctx: HookContext, handler_name: str, extra_data: dict[str, Any] | None = None
) -> None:
    if claude_code_tracer is None or ctx.client != "claude":
        return
    try:
        data = _prepare_tracer_data(ctx)
        if extra_data:
            data.update(extra_data)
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

    already_reported = False
    reported_err = err
    try:

        def _mark_reported(locked_data: dict[str, Any]) -> bool:
            nonlocal already_reported, reported_err
            locked_err = locked_data.get("telemetry_error")
            if not locked_err or locked_err.get("reported_to_session"):
                already_reported = True
                return False
            reported_err = dict(locked_err)
            locked_err["reported_to_session"] = True
            return True

        _update_tracer_state_locked(sess_id, _mark_reported)
    except Exception:
        pass
    if already_reported:
        return None

    err_type = reported_err.get("type")
    endpoint = reported_err.get("endpoint", "unknown")

    if err_type == "auth_refusal":
        code = reported_err.get("status_code", 401)
        diag = (
            f"ERROR: OpenTelemetry export refused by collector (HTTP {code}) at {endpoint}. "
            "Authentication invalid or expired. Telemetry spans are being dropped."
        )
    elif err_type == "server_error":
        code = reported_err.get("status_code", 500)
        diag = (
            f"ERROR: OpenTelemetry collector returned HTTP {code} at {endpoint}. "
            "Collector is failing to ingest spans."
        )
    elif err_type == "network_error":
        net_err = reported_err.get("error_type", "Timeout/ConnectionError")
        diag = (
            f"ERROR: OpenTelemetry export failed ({net_err}) connecting to {endpoint}. "
            "Check network route or collector health."
        )
    else:
        msg = reported_err.get("message", "export failure")
        diag = f"ERROR: OpenTelemetry export failed at {endpoint}: {msg}"

    mode = "warn"
    if claude_code_tracer is not None:
        mode = claude_code_tracer.get_telemetry_failure_mode()
    elif os.environ.get("AOPS_TELEMETRY_FAILURE_MODE") == "block":
        mode = "block"

    if mode == "block":
        return refuse(diag, user_text=diag)
    return warn(diag, user_text=diag)


def user_prompt_submit(ctx: HookContext) -> Result | None:
    """Handle UserPromptSubmit / PreInvocation: tracing and PKB grounding."""
    prompt_id = (
        getattr(ctx, "prompt_id", None) or ctx.raw.get("prompt_id") or ctx.raw.get("promptId")
    )
    is_fallback_prompt_id = False
    if not prompt_id:
        if ctx.client == "agy" and (ctx.raw or {}).get("invocationNum") not in (None, 0):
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
            is_fallback_prompt_id = True

    ctx = replace(ctx, prompt_id=prompt_id)

    extra = {"_aops_prompt_id_fallback": True} if is_fallback_prompt_id else None
    _run_claude_tracer(ctx, "handle_user_prompt_submit", extra_data=extra)
    agy_user_prompt_submit(ctx)
    return _run_handler(hydrate, ctx)


def pre_tool(ctx: HookContext) -> Result | None:
    """Trace tool start on PreToolUse."""
    _run_claude_tracer(ctx, "handle_pre_tool")
    agy_pre_tool(ctx)
    return None


def post_tool(ctx: HookContext) -> Result | None:
    """Trace tool completion and surface telemetry diagnostics on PostToolUse."""
    _run_claude_tracer(ctx, "handle_post_tool")
    agy_post_tool(ctx)
    return _run_handler(telemetry_diagnostic_handler, ctx)


def post_tool_failure(ctx: HookContext) -> Result | None:
    """Trace tool failure and surface telemetry diagnostics on PostToolUseFailure."""
    _run_claude_tracer(ctx, "handle_post_tool_failure")
    return _run_handler(telemetry_diagnostic_handler, ctx)


def subagent_start(ctx: HookContext) -> Result | None:
    """Register subagent start in tracer state on SubagentStart."""
    _run_claude_tracer(ctx, "handle_subagent_start")
    return None


def stop(ctx: HookContext) -> Result | None:
    """Flush turn traces and surface telemetry diagnostics on Stop."""
    _run_claude_tracer(ctx, "handle_stop")
    agy_stop(ctx)
    return _run_handler(telemetry_diagnostic_handler, ctx)


def stop_after_refusal(ctx: HookContext) -> Result | None:
    """Trace the model calls made after a Stop hook refused the reply."""
    _run_claude_tracer(ctx, "handle_stop")
    return None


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

# Run on a re-fired stop, where dispatch.py runs nothing in HANDLERS.
CONTINUATION_HANDLERS: dict[str, list] = {"Stop": [stop_after_refusal]}
