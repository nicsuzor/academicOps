#!/usr/bin/env python3
"""Outbound claim-check hooks (PreToolUse and root Stop) for plugins/ida."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

_HOOKS_DIR = Path(__file__).resolve().parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

from _common import (
    ANSI_ESCAPE_RE,
    CHANNEL_PREFIX_RE,
    CLAUDE_TURN_CONTINUATION_RE,
    apply_plugin_options,
    cf_access_headers,
    is_agy_subagent,
    is_session_start_or_harness_injection,
    read_agy_entries,
    read_stdin_json,
    resolve_session_id,
)

ADJUDICATE_TIMEOUT_SECS = 120
CAP_STATE_TTL_SECS = 3600

OUTBOUND_PROSE_TOOLS: frozenset[str] = frozenset(
    {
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
        "send_widget",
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

_TG_THINKING_RE = re.compile(r"<tg-thinking\b[^>]*>.*?</tg-thinking>", re.IGNORECASE | re.DOTALL)
_TG_BUTTON_ROW_RE = re.compile(
    r"<tg-button-row\b[^>]*>.*?</tg-button-row>", re.IGNORECASE | re.DOTALL
)
_TAG_RE = re.compile(r"<[^>]+>")

_VERIFY_CLAIMS_LENSES: frozenset[str] = frozenset({"logic", "hearsay", "axioms", "summary"})
_AGY_ERROR_STATUSES: frozenset[str] = frozenset(
    {"ERROR", "FAILED", "DENIED", "CANCELED", "CANCELLED"}
)
_VERIFY_HANDLE_RE = re.compile(r"\bhearsay-[0-9a-f]{8}\b")
_VERIFY_OBJECTION_HEADER_RE = re.compile(
    r"^//\s*(?:restate gaps|\w+ objections)\b", re.MULTILINE | re.IGNORECASE
)
_VERIFY_FORMAT_INVALID_RE = re.compile(r"format_valid.*false", re.IGNORECASE)
_VERIFY_REJECTED_RE = re.compile(
    r'(?:"status"\s*:\s*"rejected"'
    r"|^\s*(?:status|verdict|result|outcome)\s*[:=]\s*['\"]?rejected\b"
    r"|^//\s*rejected\b"
    r"|^\s*claim check rejected\b)",
    re.IGNORECASE | re.MULTILINE,
)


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
                _collect_block_values(val[key], parts)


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


def _agy_latest_turn_step_index(raw: dict[str, Any]) -> str:
    latest = ""
    for entry in read_agy_entries(raw):
        etype = entry.get("type")
        if etype == "USER_INPUT":
            latest = str(entry.get("step_index", ""))
        elif etype == "SYSTEM_MESSAGE":
            content = str(entry.get("content") or "")
            if not is_session_start_or_harness_injection(content):
                latest = str(entry.get("step_index", ""))
    return latest


def _turn_cap_key(raw: dict[str, Any], client: str) -> str:
    turn_key = str(raw.get("prompt_id") or raw.get("promptId") or "").strip()
    if not turn_key:
        if client == "agy":
            idx = _agy_latest_turn_step_index(raw)
            turn_key = f"step-{idx}" if idx else ""
        else:
            transcript_path = str(raw.get("transcript_path") or raw.get("transcriptPath") or "")
            if transcript_path:
                turn_entries = _read_claude_turn_entries(transcript_path)
                if turn_entries:
                    first_uuid = str(turn_entries[0].get("uuid") or "")
                    turn_key = f"turn-{first_uuid}" if first_uuid else f"len-{len(turn_entries)}"
    session_id = resolve_session_id(raw, client)
    agent_id = str(raw.get("agent_id") or raw.get("agentId") or "")
    raw_key = f"{session_id}|{agent_id}|{turn_key}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:16]


def _was_denied_this_turn(raw: dict[str, Any], client: str) -> bool:
    cap_file = _cap_state_dir() / f"{_turn_cap_key(raw, client)}.json"
    return cap_file.is_file()


def _record_denial_this_turn(raw: dict[str, Any], client: str) -> None:
    cap_dir = _cap_state_dir()
    try:
        cap_dir.mkdir(parents=True, exist_ok=True)
        now = time.time()
        _prune_stale_caps(cap_dir, now)
        cap_file = cap_dir / f"{_turn_cap_key(raw, client)}.json"
        cap_file.write_text(json.dumps({"ts": now}), encoding="utf-8")
    except OSError:
        pass


def _call_adjudicate(base_url: str, claims: str) -> tuple[str, str]:
    """Call ``POST ${HEARSAY_URL}/adjudicate`` and classify the result."""
    url = f"{base_url}/adjudicate"
    payload = json.dumps({"claims": claims}).encode("utf-8")
    req_headers: dict[str, str] = {
        "Content-Type": "application/json",
        "User-Agent": "academicOps (ida)",
    }
    req_headers.update(cf_access_headers())
    req = urllib.request.Request(
        url,
        data=payload,
        headers=req_headers,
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


def _is_verify_claims_tool(leaf: str) -> bool:
    return leaf == "verify_claims" or leaf.endswith("_verify_claims")


def _has_all_verify_lenses(args: dict[str, Any]) -> bool:
    modules = args.get("modules")
    if not isinstance(modules, (list, tuple)):
        return False
    normalized = {m.strip().lower() for m in modules if isinstance(m, str)}
    return _VERIFY_CLAIMS_LENSES.issubset(normalized)


def _is_verify_claims_text_clean(text: str) -> bool:
    if not text or not text.strip():
        return False
    if not _VERIFY_HANDLE_RE.search(text):
        return False
    if "[check-incomplete" in text.lower():
        return False
    if _VERIFY_OBJECTION_HEADER_RE.search(text):
        return False
    if _VERIFY_FORMAT_INVALID_RE.search(text):
        return False
    if _VERIFY_REJECTED_RE.search(text):
        return False
    return True


def _is_verify_claims_result_clean(raw_content: Any) -> bool:
    parsed_dict: dict[str, Any] | None = None
    text = ""

    if isinstance(raw_content, dict):
        parsed_dict = raw_content
    elif isinstance(raw_content, list):
        chunks: list[str] = []
        for item in raw_content:
            if isinstance(item, dict) and item.get("type") == "text":
                t = item.get("text")
                if isinstance(t, str):
                    chunks.append(t)
            elif isinstance(item, str):
                chunks.append(item)
        text = "\n".join(chunks)
    elif isinstance(raw_content, str):
        text = raw_content
    else:
        return False

    if parsed_dict is None:
        stripped = text.strip()
        if not stripped:
            return False
        try:
            loaded = json.loads(stripped)
        except json.JSONDecodeError:
            loaded = None
        if isinstance(loaded, dict):
            parsed_dict = loaded

    if parsed_dict is not None:
        raw_data: Any = parsed_dict
        if "result" in parsed_dict:
            inner = parsed_dict["result"]
            if isinstance(inner, dict):
                raw_data = inner
            elif isinstance(inner, str):
                try:
                    inner_loaded = json.loads(inner)
                except json.JSONDecodeError:
                    return _is_verify_claims_text_clean(inner)
                if isinstance(inner_loaded, dict):
                    raw_data = inner_loaded
                else:
                    return _is_verify_claims_text_clean(inner)
        if not isinstance(raw_data, dict):
            return False
        if raw_data.get("format_valid") is False:
            return False
        if str(raw_data.get("status") or "").strip().lower() == "rejected":
            return False
        if raw_data.get("clean") is not True or raw_data.get("incomplete") is not False:
            return False
        findings = raw_data.get("module_findings")
        if isinstance(findings, list):
            for item in findings:
                if not isinstance(item, dict):
                    return False
                mod_status = str(item.get("status") or "").strip().upper()
                if mod_status in ("TIMEOUT", "PROVIDER_ERROR", "ERROR", "FAILED", "REJECTED"):
                    return False
                obj_text = item.get("objections_argdown")
                if isinstance(obj_text, str) and obj_text.strip():
                    return False
        return True

    return _is_verify_claims_text_clean(text)


def _claude_entry_text(entry: dict[str, Any]) -> str:
    msg = entry.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, str):
        return ANSI_ESCAPE_RE.sub("", content).strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                cleaned = ANSI_ESCAPE_RE.sub("", item).strip()
                if cleaned:
                    parts.append(cleaned)
            elif isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if isinstance(text, str):
                    cleaned = ANSI_ESCAPE_RE.sub("", text).strip()
                    if cleaned:
                        parts.append(cleaned)
        if not parts:
            return ""
        non_cont = [p for p in parts if not CLAUDE_TURN_CONTINUATION_RE.match(p)]
        return "\n".join(non_cont if non_cont else parts)
    return ""


def _read_claude_transcript_entries(transcript_path: str) -> list[dict[str, Any]]:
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
    return [e for e in entries if isinstance(e, dict)]


def _is_claude_tool_result_entry(entry: dict[str, Any]) -> bool:
    msg = entry.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    return (
        isinstance(content, list)
        and bool(content)
        and all(isinstance(item, dict) and item.get("type") == "tool_result" for item in content)
    )


def _slice_claude_turn_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    start_idx = 0
    for idx in range(len(entries) - 1, -1, -1):
        entry = entries[idx]
        if entry.get("type") != "user" or entry.get("isMeta"):
            continue
        if not _is_claude_tool_result_entry(entry):
            start_idx = idx
            break
    return entries[start_idx:]


def _read_claude_turn_entries(transcript_path: str) -> list[dict[str, Any]]:
    return _slice_claude_turn_entries(_read_claude_transcript_entries(transcript_path))


def _is_channel_originated_claude(entries: list[dict[str, Any]]) -> bool:
    for entry in reversed(entries):
        if entry.get("type") != "user" or entry.get("isMeta"):
            continue
        if _is_claude_tool_result_entry(entry):
            continue
        text = _claude_entry_text(entry)
        if not text or CLAUDE_TURN_CONTINUATION_RE.match(text):
            continue
        return bool(CHANNEL_PREFIX_RE.match(text))
    return False


def _claude_turn_flags(transcript_path: str) -> tuple[bool, bool, bool]:
    all_entries = _read_claude_transcript_entries(transcript_path)
    entries = _slice_claude_turn_entries(all_entries)
    tool_uses: list[tuple[str, str, dict[str, Any]]] = []
    tool_results: dict[str, tuple[bool, Any]] = {}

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
                        tool_results[tid] = (
                            bool(block_item.get("is_error")),
                            block_item.get("content"),
                        )

    has_clean_final_verify = False
    if tool_uses:
        last_tid, last_name, last_input = tool_uses[-1]
        last_leaf, last_args = _unwrap_tool(last_name, last_input)
        if _is_verify_claims_tool(last_leaf) and _has_all_verify_lenses(last_args):
            if last_tid and last_tid in tool_results:
                is_err, res_content = tool_results[last_tid]
                if not is_err and _is_verify_claims_result_clean(res_content):
                    has_clean_final_verify = True

    has_succeeded_outbound = False
    for tid, tname, tinput in tool_uses:
        leaf, args = _unwrap_tool(tname, tinput)
        if leaf in OUTBOUND_PROSE_TOOLS and extract_tool_prose(leaf, args):
            if tid and tid in tool_results and not tool_results[tid][0]:
                has_succeeded_outbound = True
                break

    is_channel_originated = _is_channel_originated_claude(all_entries)
    return has_succeeded_outbound, has_clean_final_verify, is_channel_originated


def _agy_turn_state(raw: dict[str, Any]) -> tuple[str, bool, bool]:
    entries = read_agy_entries(raw)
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
            if not is_session_start_or_harness_injection(content):
                start_idx = idx
                break

    turn_entries = entries[start_idx:]
    final_text = ""
    last_tool_calls: list[tuple[str, dict[str, Any]]] = []
    last_tc_generics: list[dict[str, Any]] = []
    has_succeeded_outbound = False

    for idx, entry in enumerate(turn_entries):
        if entry.get("type") != "PLANNER_RESPONSE":
            continue
        final_text = str(entry.get("response") or "").strip()
        raw_tcs = entry.get("tool_calls")
        if isinstance(raw_tcs, list) and raw_tcs:
            batch: list[tuple[str, dict[str, Any]]] = []
            generics: list[dict[str, Any]] = []
            for follow in turn_entries[idx + 1 :]:
                if follow.get("type") == "PLANNER_RESPONSE":
                    break
                if follow.get("type") == "GENERIC":
                    generics.append(follow)
            batch_failed = any(
                str(g.get("status") or "").upper() in _AGY_ERROR_STATUSES or bool(g.get("is_error"))
                for g in generics
            )
            for tc in raw_tcs:
                if not isinstance(tc, dict):
                    continue
                tname = str(tc.get("name") or "")
                raw_args = tc.get("args")
                targs = raw_args if isinstance(raw_args, dict) else {}
                batch.append((tname, targs))
                leaf, unwrapped = _unwrap_tool(tname, targs)
                if leaf in OUTBOUND_PROSE_TOOLS and extract_tool_prose(leaf, unwrapped):
                    if generics and not batch_failed:
                        has_succeeded_outbound = True
            if batch:
                last_tool_calls = batch
                last_tc_generics = generics

    has_clean_final_verify = False
    if last_tool_calls and last_tc_generics:
        last_name, last_args = last_tool_calls[-1]
        last_leaf, unwrapped = _unwrap_tool(last_name, last_args)
        if _is_verify_claims_tool(last_leaf) and _has_all_verify_lenses(unwrapped):
            target_generics: list[dict[str, Any]] = []
            if len(last_tool_calls) == 1:
                target_generics = last_tc_generics
            elif len(last_tc_generics) == len(last_tool_calls):
                target_generics = [last_tc_generics[-1]]
            if target_generics and not any(
                str(g.get("status") or "").upper() in _AGY_ERROR_STATUSES
                or bool(g.get("is_error"))
                or "content" in (g.get("truncated_fields") or [])
                for g in target_generics
            ):
                if len(target_generics) == 1:
                    has_clean_final_verify = _is_verify_claims_result_clean(
                        target_generics[0].get("content")
                    )
                else:
                    for g in reversed(target_generics):
                        c = g.get("content")
                        if c is not None and (not isinstance(c, str) or c.strip()):
                            has_clean_final_verify = _is_verify_claims_result_clean(c)
                            break

    return final_text, has_succeeded_outbound, has_clean_final_verify


def handle_pre_tool_use(raw: dict[str, Any], client: str) -> dict[str, Any] | None:
    """Run POST ${HEARSAY_URL}/adjudicate before user-facing outbound prose send tools."""
    base_url = _hearsay_url()
    if not base_url:
        return None
    raw_tc = raw.get("toolCall")
    tool_call: dict[str, Any] = raw_tc if isinstance(raw_tc, dict) else {}
    tool_name = str(raw.get("tool_name") or raw.get("toolName") or tool_call.get("name") or "")
    raw_input = raw.get("tool_input") or raw.get("toolInput") or tool_call.get("args")
    tool_input = raw_input if isinstance(raw_input, dict) else {}

    leaf, args = _unwrap_tool(tool_name, tool_input)
    if leaf not in OUTBOUND_PROSE_TOOLS:
        return None
    prose = extract_tool_prose(leaf, args)
    if not prose:
        return None
    if _was_denied_this_turn(raw, client):
        return None

    status, detail = _call_adjudicate(base_url, prose)
    if status == "clean":
        return None
    if status == "reject":
        _record_denial_this_turn(raw, client)
        reason = f"Outbound claim check failed before {leaf}: {detail}"
        if client == "agy":
            return {"decision": "deny", "reason": reason}
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }
        }

    outage_msg = f"ida: claim checker unavailable (allowing unchecked {leaf}): {detail}"
    if client == "agy":
        return {
            "injectSteps": [
                {"systemMessage": {"systemMessage": outage_msg}},
                {"ephemeralMessage": outage_msg},
            ]
        }
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": outage_msg,
        },
        "systemMessage": outage_msg,
    }


def handle_stop(raw: dict[str, Any], client: str) -> dict[str, Any] | None:
    """Run POST ${HEARSAY_URL}/adjudicate on root final replies unless already verified or sent."""
    if raw.get("stop_hook_active") or raw.get("continuationActive"):
        return None
    base_url = _hearsay_url()
    if not base_url:
        return None
    if raw.get("agent_id") or raw.get("agentId"):
        return None
    if is_agy_subagent(raw):
        return None

    if client == "agy":
        term = str(raw.get("terminationReason") or "").strip()
        if term and term != "NO_TOOL_CALL":
            return None
        prose, has_succeeded_outbound, has_clean_verify = _agy_turn_state(raw)
        if not prose or not _TAG_RE.sub("", prose).strip():
            return None
        if has_succeeded_outbound or has_clean_verify:
            return None
    else:
        prose = str(
            raw.get("last_assistant_message")
            or raw.get("lastAssistantMessage")
            or raw.get("message")
            or ""
        ).strip()
        if not prose or not _TAG_RE.sub("", prose).strip():
            return None
        transcript_path = str(raw.get("transcript_path") or raw.get("transcriptPath") or "")
        has_succeeded_outbound, has_clean_verify, is_channel_originated = _claude_turn_flags(
            transcript_path
        )
        if is_channel_originated:
            return None
        if has_succeeded_outbound or has_clean_verify:
            return None

    status, detail = _call_adjudicate(base_url, prose)
    if status == "clean":
        return None
    if status == "reject":
        reason = f"Outbound claim check failed before reply: {detail}"
        if client == "agy":
            return {"decision": "continue", "reason": reason}
        return {"decision": "block", "reason": reason}

    if client == "agy":
        return None
    outage_msg = f"ida: claim checker unavailable (allowing unchecked reply): {detail}"
    return {
        "hookSpecificOutput": {
            "hookEventName": "Stop",
            "additionalContext": outage_msg,
        },
        "systemMessage": outage_msg,
    }


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv
    if len(args) < 3:
        print("usage: hearsay_gate.py <claude|agy> <PreToolUse|Stop>", file=sys.stderr)
        return 1
    client, event = args[1], args[2]
    if client == "claude":
        apply_plugin_options(os.environ)
    raw = read_stdin_json()
    if event == "PreToolUse":
        out = handle_pre_tool_use(raw, client)
    elif event == "Stop":
        out = handle_stop(raw, client)
    else:
        print(f"hearsay_gate: unknown event {event!r}", file=sys.stderr)
        return 1
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
