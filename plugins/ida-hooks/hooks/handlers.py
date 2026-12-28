"""Outbound claim-check hooks for the standalone ``ida-hooks`` plugin.

Enforces ``POST ${HEARSAY_URL}/adjudicate`` at final user-facing exits:
- ``SessionStart``: emits a visible warning when ``HEARSAY_URL`` is unset.
- ``PreToolUse``: checks prose-bearing user-facing outbound send tools
  (unwrapping ``call_mcp_tool`` on ``agy``), never refusing two sends in a row.
- ``Stop``: checks root user-facing prose turns, skipping subagents, async
  background handoff waits, and turns with a succeeded outbound send tool.

Zero ``UserPromptSubmit`` slot state, zero agent-name matching, and zero
outage deadlocks (outages allow delivery with an advisory notice).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from dispatch import (
    HookContext,
    Result,
    _is_session_start_or_harness_injection,
    _is_subagent_conversation,
    _read_all_agy_entries,
    block,
    refuse,
    warn,
)

ADJUDICATE_TIMEOUT_SECS = 120
CAP_STATE_TTL_SECS = 3600

# Known prose-bearing outbound send tools matched by final `__` segment.
# Excludes inter-agent tools (SendMessage, send_message, Agent, Task,
# invoke_subagent, SubagentHandback) and non-prose tools (react,
# send_message_draft, send_chat_action, send_dice, send_location,
# send_venue, send_contact, AskUserQuestion, AskQuestion, ask_question).
OUTBOUND_PROSE_TOOLS: frozenset[str] = frozenset(
    {
        # ida-telegram / telegram-group-channel
        "send_rich_message",
        "ask_user",
        "edit_message",
        "send_poll",
        "send_group_message",
        "send_photo",
        "send_document",
        "send_video",
        "send_animation",
        "send_audio",
        "send_media_group",
        "send_widget",  # caption only; raw HTML body is excluded below
        # External chat/bot channels (Duet hearthbot, Telegram, Discord)
        "post_message",
        "update_message",
        "reply",
        "request_decision",
        "telegram_reply",
        "telegram_send_message",
        "discord_reply",
        "discord_send_message",
    }
)

ASYNC_HANDOFF_TOOLS: frozenset[str] = frozenset(
    {
        "SendMessage",
        "send_message",
        "invoke_subagent",
    }
)

_TG_THINKING_RE = re.compile(r"<tg-thinking\b[^>]*>.*?</tg-thinking>", re.IGNORECASE | re.DOTALL)
_TG_BUTTON_ROW_RE = re.compile(
    r"<tg-button-row\b[^>]*>.*?</tg-button-row>", re.IGNORECASE | re.DOTALL
)
_TAG_RE = re.compile(r"<[^>]+>")


def _hearsay_url() -> str:
    return (os.environ.get("HEARSAY_URL") or "").strip().rstrip("/")


def _tool_leaf(name: str) -> str:
    if not name:
        return ""
    return name.rsplit("__", 1)[-1] if "__" in name else name


def _unwrap_tool(tool_name: str, tool_input: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Unwrap agy's ``call_mcp_tool`` envelope into (leaf_tool_name, args_dict)."""
    if tool_name == "call_mcp_tool":
        raw_inner = tool_input.get("ToolName") or tool_input.get("tool_name") or ""
        inner_name = str(raw_inner).strip()
        if len(inner_name) >= 2 and inner_name[0] == '"' and inner_name[-1] == '"':
            try:
                inner_name = str(json.loads(inner_name)).strip()
            except json.JSONDecodeError:
                inner_name = inner_name.strip('"')
        raw_args = tool_input.get("Arguments")
        if raw_args is None:
            raw_args = tool_input.get("arguments")
        if isinstance(raw_args, str):
            try:
                parsed = json.loads(raw_args)
                inner_args = parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                inner_args = {}
        elif isinstance(raw_args, dict):
            inner_args = raw_args
        else:
            inner_args = {}
        return _tool_leaf(inner_name), inner_args
    return _tool_leaf(tool_name), tool_input


def _clean_rich_text(text: str) -> str:
    """Strip non-claim UI/thinking tags while keeping ``<details>`` content."""
    cleaned = _TG_THINKING_RE.sub(" ", text)
    cleaned = _TG_BUTTON_ROW_RE.sub(" ", cleaned)
    return cleaned.strip()


def _collect_block_values(val: Any, parts: list[str]) -> None:
    if isinstance(val, str):
        if val.strip():
            parts.append(_clean_rich_text(val))
    elif isinstance(val, list):
        for item in val:
            _collect_block_values(item, parts)
    elif isinstance(val, dict):
        btype = str(val.get("type") or "").strip().lower()
        if btype in ("thinking", "button_row", "divider", "hr"):
            return
        for key in (
            "markdown",
            "html",
            "text",
            "content",
            "summary",
            "title",
            "caption",
            "items",
            "blocks",
            "children",
            "headers",
            "rows",
            "cells",
        ):
            if key in val:
                _collect_block_values(val.get(key), parts)


def _extract_blocks(blocks: Any) -> list[str]:
    parts: list[str] = []
    if isinstance(blocks, list):
        _collect_block_values(blocks, parts)
    return parts


def _extract_questions(questions: Any) -> list[str]:
    parts: list[str] = []
    if not isinstance(questions, list):
        return parts
    for q in questions:
        if not isinstance(q, dict):
            continue
        for key in (
            "header",
            "question",
            "stakes",
            "context",
            "recommendation",
            "detail",
            "details",
        ):
            val = q.get(key)
            if isinstance(val, str) and val.strip():
                parts.append(_clean_rich_text(val))
        opts = q.get("options")
        if isinstance(opts, list):
            for opt in opts:
                if isinstance(opt, str) and opt.strip():
                    parts.append(opt.strip())
                elif isinstance(opt, dict):
                    for okey in ("label", "text", "description"):
                        oval = opt.get(okey)
                        if isinstance(oval, str) and oval.strip():
                            parts.append(oval.strip())
                    for lkey in ("pros", "cons"):
                        lval = opt.get(lkey)
                        if isinstance(lval, list):
                            for entry in lval:
                                if isinstance(entry, str) and entry.strip():
                                    parts.append(entry.strip())
    return parts


def extract_tool_prose(leaf_name: str, args: dict[str, Any]) -> str:
    """Extract user-visible prose from a matched outbound tool's arguments."""
    if not isinstance(args, dict):
        return ""
    if leaf_name == "send_widget":
        cap = args.get("caption")
        return _clean_rich_text(cap) if isinstance(cap, str) and cap.strip() else ""

    parts: list[str] = []
    for key in (
        "markdown",
        "html",
        "text",
        "body",
        "content",
        "message",
        "caption",
        "question",
        "explanation",
        "reason",
    ):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            parts.append(_clean_rich_text(val))

    if "blocks" in args:
        parts.extend(_extract_blocks(args.get("blocks")))

    if "quote_rich_texts" in args and isinstance(args["quote_rich_texts"], list):
        for qt in args["quote_rich_texts"]:
            if isinstance(qt, str) and qt.strip():
                parts.append(_clean_rich_text(qt))

    if "questions" in args:
        parts.extend(_extract_questions(args.get("questions")))

    if "options" in args and isinstance(args["options"], list):
        for opt in args["options"]:
            if isinstance(opt, str) and opt.strip():
                parts.append(opt.strip())
            elif isinstance(opt, dict):
                for okey in ("text", "label", "consequence"):
                    txt = opt.get(okey)
                    if isinstance(txt, str) and txt.strip():
                        parts.append(txt.strip())

    if "media" in args and isinstance(args["media"], list):
        for m in args["media"]:
            if isinstance(m, dict):
                cap = m.get("caption")
                if isinstance(cap, str) and cap.strip():
                    parts.append(_clean_rich_text(cap))

    joined = "\n\n".join(p for p in parts if p)
    # Reject tag-only residue with no readable text.
    if not _TAG_RE.sub("", joined).strip():
        return ""
    return joined


def _cap_state_dir() -> Path:
    return Path(tempfile.gettempdir()) / "aops-ida-hooks"


def _prune_stale_caps(cap_dir: Path, now: float) -> None:
    try:
        for path in cap_dir.glob("*.json"):
            try:
                if now - path.stat().st_mtime > CAP_STATE_TTL_SECS:
                    path.unlink(missing_ok=True)
            except OSError:
                pass
    except OSError:
        pass


def _agy_latest_turn_step_index(ctx: HookContext) -> str:
    """Latest turn-start step_index in an agy transcript (works for any invocationNum)."""
    latest = ""
    for entry in _read_all_agy_entries(ctx):
        etype = entry.get("type")
        if etype == "USER_INPUT":
            latest = str(entry.get("step_index", ""))
        elif etype == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            if not _is_session_start_or_harness_injection(content):
                latest = str(entry.get("step_index", ""))
    return latest


def _turn_cap_key(ctx: HookContext) -> str:
    turn_key = (ctx.prompt_id or "").strip()
    if not turn_key:
        if ctx.client == "agy":
            idx = _agy_latest_turn_step_index(ctx)
            turn_key = f"step-{idx}" if idx else ""
        elif ctx.transcript_path:
            turn_entries = _read_claude_turn_entries(ctx.transcript_path)
            if turn_entries:
                first_uuid = str(turn_entries[0].get("uuid") or "")
                turn_key = f"turn-{first_uuid}" if first_uuid else f"len-{len(turn_entries)}"
    raw_key = f"{ctx.session_id}|{ctx.agent_id}|{turn_key}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:16]


def _take_pass(ctx: HookContext) -> bool:
    """Return whether the last send this turn was refused, clearing that record."""
    cap_file = _cap_state_dir() / f"{_turn_cap_key(ctx)}.json"
    try:
        cap_file.unlink()
    except FileNotFoundError:
        return False
    except OSError:
        pass
    return True


def _record_denial(ctx: HookContext) -> bool:
    """Record a refusal so the next send goes through; return whether it was saved."""
    cap_dir = _cap_state_dir()
    try:
        cap_dir.mkdir(parents=True, exist_ok=True)
        now = time.time()
        _prune_stale_caps(cap_dir, now)
        cap_file = cap_dir / f"{_turn_cap_key(ctx)}.json"
        cap_file.write_text(json.dumps({"ts": now}), encoding="utf-8")
    except OSError:
        return False
    return True


def _call_adjudicate(base_url: str, claims: str) -> tuple[str, str]:
    """Call ``POST ${HEARSAY_URL}/adjudicate`` and classify the result.

    Returns ``(status, detail)`` where ``status`` is one of:
    - ``"clean"``: check passed with zero gaps/objections.
    - ``"reject"``: input rejected or gaps/objections found.
    - ``"outage"``: network/HTTP/timeout/unreadable/incomplete failure.
    """
    url = f"{base_url}/adjudicate"
    payload = json.dumps({"claims": claims}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        # Named because Cloudflare refuses Python's default "Python-urllib" agent (error 1010).
        headers={"Content-Type": "application/json", "User-Agent": "academicOps (ida-hooks)"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=ADJUDICATE_TIMEOUT_SECS) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            status_code = getattr(resp, "status", 200)
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:500]
        except Exception:
            pass
        return "outage", f"POST {url} returned HTTP {exc.code}: {err_body}".strip()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return "outage", f"POST {url} failed: {exc}"

    if status_code < 200 or status_code >= 300:
        return "outage", f"POST {url} returned HTTP {status_code}: {body[:500]}"

    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        return "outage", f"POST {url} returned non-JSON body: {body[:500]}"

    raw_data = parsed.get("result") if isinstance(parsed, dict) and "result" in parsed else parsed
    if not isinstance(raw_data, dict):
        return "outage", f"POST {url} returned unreadable response: {body[:500]}"

    clean = raw_data.get("clean")
    incomplete = raw_data.get("incomplete")
    if not isinstance(clean, bool) or not isinstance(incomplete, bool):
        return "outage", f"POST {url} returned unrecognised response: {body[:500]}"

    ref_id = str(raw_data.get("ref_id") or "").strip()
    exchange_id = str(raw_data.get("exchange_id") or "").strip()
    argdown = str(raw_data.get("argdown") or "").strip()
    rejection_reason = str(raw_data.get("rejection_reason") or "").strip()

    meta_parts = [
        p
        for p in (
            f"ref_id={ref_id}" if ref_id else "",
            f"exchange_id={exchange_id}" if exchange_id else "",
        )
        if p
    ]
    meta_suffix = f" ({', '.join(meta_parts)})" if meta_parts else ""

    incomplete_modules: list[str] = []
    objections: list[str] = []
    findings = raw_data.get("module_findings")
    if isinstance(findings, list):
        for item in findings:
            if not isinstance(item, dict):
                continue
            mod_id = str(item.get("module_id") or "unknown").strip() or "unknown"
            mod_status = str(item.get("status") or "").strip().upper()
            if mod_status in ("TIMEOUT", "PROVIDER_ERROR"):
                err_detail = str(item.get("error_detail") or "").strip()
                suffix = f": {err_detail}" if err_detail else ""
                incomplete_modules.append(f"{mod_id} ({mod_status}{suffix})")
            obj_text = item.get("objections_argdown")
            if isinstance(obj_text, str) and obj_text.strip():
                objections.append(f"[{mod_id}] {obj_text.strip()}")

    if raw_data.get("format_valid") is False:
        details = "\n".join(p for p in (rejection_reason, argdown) if p)[:2000]
        return (
            "reject",
            f"Claim check rejected the input{meta_suffix}.{f' {details}' if details else ''}",
        )

    if incomplete or incomplete_modules:
        parts = []
        if incomplete_modules:
            parts.append(f"incomplete modules: {'; '.join(incomplete_modules)}")
        if argdown:
            parts.append(argdown[:500])
        detail_str = f": {' | '.join(parts)}" if parts else ""
        return "outage", f"Incomplete claim check{meta_suffix}{detail_str}"

    if clean and not objections:
        return "clean", ref_id

    # Gaps and objections go first: the restated argument ahead of them can be
    # long enough that the cap below would otherwise cut off every finding.
    marker = re.search(r"^// (?:restate gaps|\w+ objections)", argdown, re.MULTILINE)
    split_at = marker.start() if marker else 0
    detail_parts: list[str] = [argdown[split_at:].strip()] if marker else []
    for obj in objections:
        bare = re.sub(r"^\[[^\]]+\]\s*", "", obj)
        if bare not in argdown:
            detail_parts.append(obj)
    restated = argdown[:split_at].strip() if marker else argdown
    if restated:
        detail_parts.append(restated)
    detail = ("\n".join(detail_parts) if detail_parts else body)[:2000]
    return "reject", f"Claim check found gaps or objections{meta_suffix}. {detail}"


def _read_claude_turn_entries(transcript_path: str) -> list[dict[str, Any]]:
    """Return transcript entries from the current Claude Code turn."""
    if not transcript_path:
        return []
    path = Path(transcript_path)
    if not path.is_file():
        return []
    try:
        entries = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip()
        ]
    except (OSError, json.JSONDecodeError):
        return []

    start_idx = 0
    for idx in range(len(entries) - 1, -1, -1):
        entry = entries[idx]
        if entry.get("type") != "user" or entry.get("isMeta"):
            continue
        msg = entry.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        is_tool_result = isinstance(content, list) and all(
            isinstance(item, dict) and item.get("type") == "tool_result" for item in content
        )
        if not is_tool_result:
            start_idx = idx
            break
    return entries[start_idx:]


def _claude_turn_flags(ctx: HookContext) -> tuple[bool, bool]:
    """Return ``(last_tool_is_async_handoff, has_succeeded_outbound_send)`` for Claude."""
    entries = _read_claude_turn_entries(ctx.transcript_path)
    tool_uses: list[tuple[str, str, dict[str, Any]]] = []
    tool_results: dict[str, bool] = {}  # tool_use_id -> is_error

    for entry in entries:
        etype = entry.get("type")
        msg = entry.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        if etype == "assistant":
            for block_item in content:
                if isinstance(block_item, dict) and block_item.get("type") == "tool_use":
                    tid = str(block_item.get("id") or "")
                    tname = str(block_item.get("name") or "")
                    raw_in = block_item.get("input")
                    tinput: dict[str, Any] = raw_in if isinstance(raw_in, dict) else {}
                    tool_uses.append((tid, tname, tinput))
        elif etype == "user":
            for block_item in content:
                if isinstance(block_item, dict) and block_item.get("type") == "tool_result":
                    tid = str(block_item.get("tool_use_id") or "")
                    if tid:
                        tool_results[tid] = bool(block_item.get("is_error"))

    last_is_async = False
    if tool_uses:
        _, last_name, last_input = tool_uses[-1]
        if last_name in ASYNC_HANDOFF_TOOLS or (
            last_name == "Agent" and bool(last_input.get("run_in_background"))
        ):
            last_is_async = True

    has_succeeded_outbound = False
    for tid, tname, tinput in tool_uses:
        leaf, args = _unwrap_tool(tname, tinput)
        if leaf in OUTBOUND_PROSE_TOOLS and extract_tool_prose(leaf, args):
            if tid and tid in tool_results and not tool_results[tid]:
                has_succeeded_outbound = True
                break

    return last_is_async, has_succeeded_outbound


def _agy_turn_state(ctx: HookContext) -> tuple[str, bool, bool]:
    """Return ``(final_text, last_tool_is_async_handoff, has_succeeded_outbound_send)`` for agy."""
    entries = _read_all_agy_entries(ctx)
    if not entries:
        return "", False, False

    start_idx = 0
    for idx in range(len(entries) - 1, -1, -1):
        etype = entries[idx].get("type")
        if etype == "USER_INPUT":
            start_idx = idx
            break
        if etype == "SYSTEM_MESSAGE":
            content = str(entries[idx].get("content") or "")
            if not _is_session_start_or_harness_injection(content):
                start_idx = idx
                break

    turn_entries = entries[start_idx:]
    final_text = ""
    last_tool_calls: list[tuple[str, dict[str, Any]]] = []
    has_succeeded_outbound = False

    for idx, entry in enumerate(turn_entries):
        if entry.get("type") != "PLANNER_RESPONSE":
            continue
        final_text = str(entry.get("response") or "").strip()
        raw_tcs = entry.get("tool_calls")
        if isinstance(raw_tcs, list) and raw_tcs:
            batch: list[tuple[str, dict[str, Any]]] = []
            for tc in raw_tcs:
                if not isinstance(tc, dict):
                    continue
                tname = str(tc.get("name") or "")
                raw_args = tc.get("args")
                targs = raw_args if isinstance(raw_args, dict) else {}
                batch.append((tname, targs))
                leaf, unwrapped = _unwrap_tool(tname, targs)
                if leaf in OUTBOUND_PROSE_TOOLS and extract_tool_prose(leaf, unwrapped):
                    # Require at least one following non-failed GENERIC step before marking succeeded.
                    saw_generic = False
                    failed = False
                    for follow in turn_entries[idx + 1 :]:
                        if follow.get("type") == "PLANNER_RESPONSE":
                            break
                        if follow.get("type") == "GENERIC":
                            saw_generic = True
                            status = str(follow.get("status") or "").upper()
                            if status in ("ERROR", "FAILED", "DENIED", "CANCELED"):
                                failed = True
                    if saw_generic and not failed:
                        has_succeeded_outbound = True
            if batch:
                last_tool_calls = batch

    last_is_async = any(name in ASYNC_HANDOFF_TOOLS for name, _ in last_tool_calls)
    return final_text, last_is_async, has_succeeded_outbound


def _has_running_background_task(raw: dict[str, Any]) -> bool:
    tasks = raw.get("background_tasks")
    if not isinstance(tasks, list):
        return False
    return any(
        isinstance(t, dict) and str(t.get("status") or "").lower() == "running" for t in tasks
    )


def session_start_handler(ctx: HookContext) -> Result | None:
    if not _hearsay_url():
        msg = "ida-hooks: HEARSAY_URL is unset; outbound claim checks are inactive."
        return warn(msg, user_text=msg)
    return None


def pre_tool_use_handler(ctx: HookContext) -> Result | None:
    base_url = _hearsay_url()
    if not base_url:
        return None
    leaf, args = _unwrap_tool(ctx.tool, ctx.tool_input)
    if leaf not in OUTBOUND_PROSE_TOOLS:
        return None
    prose = extract_tool_prose(leaf, args)
    if not prose:
        return None
    must_deliver = _take_pass(ctx)

    status, detail = _call_adjudicate(base_url, prose)
    if status == "clean":
        return None
    if status == "reject":
        if not must_deliver and _record_denial(ctx):
            return refuse(f"Outbound claim check failed before {leaf}: {detail}")
        return warn(
            f"This {leaf} goes out with claim-check faults still in it. Correct what stands: {detail}",
            user_text=f"ida-hooks: {leaf} went out with claim-check faults still in it",
        )

    outage_msg = f"ida-hooks: claim checker unavailable (allowing unchecked {leaf}): {detail}"
    return warn(outage_msg, user_text=outage_msg)


def stop_handler(ctx: HookContext) -> Result | None:
    base_url = _hearsay_url()
    if not base_url:
        return None
    if ctx.agent_id:
        return None
    if _is_subagent_conversation(ctx):
        return None

    raw = ctx.raw or {}
    if ctx.client == "agy":
        term = str(raw.get("terminationReason") or "").strip()
        if term and term != "NO_TOOL_CALL":
            return None
        prose, last_is_async, has_succeeded_outbound = _agy_turn_state(ctx)
        if not prose:
            return None
        if last_is_async and raw.get("fullyIdle") is False:
            return None
        if has_succeeded_outbound:
            return None
    else:
        prose = str(
            raw.get("last_assistant_message")
            or raw.get("lastAssistantMessage")
            or raw.get("message")
            or ""
        ).strip()
        if not prose:
            return None
        last_is_async, has_succeeded_outbound = _claude_turn_flags(ctx)
        if last_is_async and _has_running_background_task(raw):
            return None
        if has_succeeded_outbound:
            return None

    status, detail = _call_adjudicate(base_url, prose)
    if status == "clean":
        return None
    if status == "reject":
        return block(f"Outbound claim check failed before reply: {detail}")

    if ctx.client == "agy":
        return None
    outage_msg = f"ida-hooks: claim checker unavailable (allowing unchecked reply): {detail}"
    return warn(outage_msg, user_text=outage_msg)


HANDLERS = {
    "SessionStart": [session_start_handler],
    "PreToolUse": [pre_tool_use_handler],
    "Stop": [stop_handler],
}
