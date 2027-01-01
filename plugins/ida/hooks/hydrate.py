#!/usr/bin/env python3
"""Minimal single-query PKB prompt hydration hook for plugins/ida."""

from __future__ import annotations

import json
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

_HOOKS_DIR = Path(__file__).resolve().parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

from _common import (
    AGY_USER_REQUEST_RE,
    apply_plugin_options,
    cf_access_headers,
    is_agy_subagent,
    is_interactive_session,
    is_session_start_or_harness_injection,
    read_agy_entries,
    read_stdin_json,
)

_SEARCH_TIMEOUT_SECONDS = 10
_MAX_INJECT_CHARS = 8000
_TRUNCATION_MARKER = "\n[...truncated, output exceeded injection budget...]"
_MAX_QUERY_CHARS = 8192
_DEFAULT_SEARCH_LIMIT = 5
_DEFAULT_SEARCH_DETAIL = "snippet"

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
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
_CHANNEL_FULL_RE = re.compile(r"^\s*<channel\b[^>]*>(.*)</channel>\s*$", re.DOTALL | re.IGNORECASE)
_CHANNEL_LEADING_RE = re.compile(
    r"^\s*<channel\b[^>]*>(.*?)</channel>\s*(.+)$",
    re.DOTALL | re.IGNORECASE,
)
_CHANNEL_OPEN_RE = re.compile(r"^\s*<channel\b[^>]*>(.*)$", re.DOTALL | re.IGNORECASE)
_CHANNEL_PREFIX_RE = re.compile(r"^\s*<channel\b", re.IGNORECASE)
_CONTEXT_SUMMARY_PREFIX_RE = re.compile(
    r"^\s*<CONTEXT_SUMMARY\b[^>]*>.*?</CONTEXT_SUMMARY>\s*",
    re.DOTALL | re.IGNORECASE,
)
_AUTOMATED_AUTHORS = frozenset({"loop_wakeup", "schedule_wakeup", "poll_event"})


def _cap_output(out: str, limit: int = _MAX_INJECT_CHARS) -> str:
    if len(out) <= limit:
        return out
    cutoff = limit - len(_TRUNCATION_MARKER)
    return out[:cutoff].rstrip() + _TRUNCATION_MARKER


def _has_non_channel_wrapper(text: str) -> bool:
    return bool(_PEER_PREAMBLE_RE.match(text) or _NON_CHANNEL_WRAPPER_RE.match(text))


def extract_prompt_query(prompt: str) -> str:
    """Extract searchable text from a real user prompt or outer `<channel>` envelope."""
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
        if cmd_base in ("/pull", "/ida:pull", "/crew:pull") or len(parts) == 1:
            return ""
        arg = parts[1].strip()
        if not arg:
            return ""
        return arg[:_MAX_QUERY_CHARS]

    return text[:_MAX_QUERY_CHARS]


def _preview(query: str) -> str:
    line = " ".join(query.split())
    return line if len(line) <= 80 else line[:80].rstrip() + "..."


def _with_codemode_off(mcp_url: str) -> str:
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
    prefix = os.environ.get("PKB_MCP_TOOL_PREFIX")
    if prefix is None:
        return "pkb_"
    if not prefix and urllib.parse.urlsplit(mcp_url).scheme == "https":
        return "pkb_"
    return prefix


def _parse_mcp_response(raw_body: str) -> str:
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
    texts = [
        item.get("text", "") if isinstance(item, dict) else str(item) for item in result["content"]
    ]
    texts = [t for t in texts if t]

    if result.get("isError"):
        raise RuntimeError(f"PKB search error: {' '.join(' '.join(texts).split())}")
    structured = result.get("structuredContent") or {}
    if structured.get("reranker_degraded") and not structured.get("count"):
        raise RuntimeError("the PKB was too busy to rank this search and withheld its matches")

    out = _ANSI_ESCAPE_RE.sub("", "\n".join(texts)).strip()
    return _cap_output(out)


def _post_mcp_search(mcp_url: str, query: str) -> str:
    """Search the PKB over a single stateless MCP 2026-07-28 POST."""
    prefix = _resolve_mcp_tool_prefix(mcp_url)
    tool_name = f"{prefix}search"
    req_headers: dict[str, str] = {
        "User-Agent": "academicOps/0.10 (prompt-hydration)",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2026-07-28",
        "Mcp-Method": "tools/call",
        "Mcp-Name": tool_name,
        **cf_access_headers(),
    }
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": {
                "query": query,
                "limit": _DEFAULT_SEARCH_LIMIT,
                "detail": _DEFAULT_SEARCH_DETAIL,
            },
            "_meta": {
                "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                "io.modelcontextprotocol/clientCapabilities": {},
                "io.modelcontextprotocol/clientInfo": {
                    "name": "academicOps",
                    "version": "0.10",
                },
            },
        },
    }
    req = urllib.request.Request(
        _with_codemode_off(mcp_url),
        data=json.dumps(payload).encode("utf-8"),
        headers=req_headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=_SEARCH_TIMEOUT_SECONDS) as resp:
            status = resp.status if hasattr(resp, "status") else resp.getcode()
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read().decode("utf-8", errors="replace")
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
        raise RuntimeError(f"the PKB endpoint is unreachable ({mcp_url}): {exc.reason}") from exc

    if status in (401, 403):
        raise RuntimeError(
            f"the PKB endpoint refused authorisation (HTTP {status}); check CF_ACCESS_CLIENT_ID / CF_ACCESS_CLIENT_SECRET"
        )
    if status != 200:
        clean_body = " ".join(body.split())
        raise RuntimeError(f"the PKB endpoint failed with HTTP {status}: {clean_body}")

    return _parse_mcp_response(body)


def _extract_agy_turn_prompt(raw: dict[str, Any]) -> str:
    inv_num = raw.get("invocationNum")
    if inv_num is not None and inv_num != 0:
        return ""
    turn_start: dict[str, Any] | None = None
    for entry in reversed(read_agy_entries(raw)):
        entry_type = entry.get("type")
        if entry_type == "USER_INPUT":
            turn_start = entry
            break
        if entry_type == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            if is_session_start_or_harness_injection(content):
                continue
            return ""
        if entry_type != "EPHEMERAL_MESSAGE":
            return ""
    if turn_start is None:
        return ""
    content = str(turn_start.get("content") or "").strip()
    m = AGY_USER_REQUEST_RE.search(content)
    if m:
        return m.group(1).strip()
    return _CONTEXT_SUMMARY_PREFIX_RE.sub("", content).strip()


def _extract_claude_prompt(raw: dict[str, Any]) -> str:
    author = str(raw.get("author") or "").strip().lower()
    if author in _AUTOMATED_AUTHORS:
        return ""
    prompt = raw.get("prompt")
    if isinstance(prompt, dict):
        prompt = prompt.get("text") or prompt.get("content") or ""
    prompt_str = str(prompt or "").strip()
    if author == "system" and not _CHANNEL_PREFIX_RE.match(_ANSI_ESCAPE_RE.sub("", prompt_str)):
        return ""
    return prompt_str


def hydrate(raw: dict[str, Any], client: str) -> str | None:
    """Search PKB_MCP_URL once for a root interactive user prompt; return injected context or None."""
    mcp_url = (os.environ.get("PKB_MCP_URL") or "").strip()
    if not mcp_url:
        return None
    if not is_interactive_session(raw, client):
        return None
    if raw.get("agent_id") or raw.get("agentId"):
        return None
    if is_agy_subagent(raw):
        return None

    prompt_str = _extract_agy_turn_prompt(raw) if client == "agy" else _extract_claude_prompt(raw)
    query = extract_prompt_query(prompt_str)
    if not query:
        return None

    try:
        result = _post_mcp_search(mcp_url, query)
    except Exception as exc:
        notice = f"aops hooks: handler 'hydrate' failed with {exc!r} for: \"{_preview(query)}\""
        print(notice, file=sys.stderr)
        return notice

    out = result.strip()
    body = out if out else f'No match in the PKB for: "{_preview(query)}"'
    return f"<academicOps PKB search results>\n{body}\n</academicOps PKB search results>"


def render_hydrate(msg: str, client: str) -> dict[str, Any] | None:
    if client == "claude":
        return {
            "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}
        }
    if client == "agy":
        return {"injectSteps": [{"ephemeralMessage": msg}]}
    return None


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv
    if len(args) < 2:
        print("usage: hydrate.py <claude|agy>", file=sys.stderr)
        return 1
    client = args[1]
    if client == "claude":
        apply_plugin_options(os.environ)
    raw = read_stdin_json()
    msg = hydrate(raw, client)
    if msg:
        out = render_hydrate(msg, client)
        if out:
            print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
