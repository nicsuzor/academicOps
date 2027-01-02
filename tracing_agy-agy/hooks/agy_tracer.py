#!/usr/bin/env python3
"""
agy_tracer.py — OpenInference tracer for Antigravity (agy) hooks.

Direct native agy hook entry point mapping agy's hook lifecycle
(SessionStart, PreInvocation, PreToolUse, PostToolUse, Stop) to traces.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

_HOOKS_DIR = Path(__file__).resolve().parent
if str(_HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOKS_DIR))

log = logging.getLogger("tracing_agy.agy_tracer")

try:
    from token_extractor import resolve_gemini_model, resolve_gemini_tokens
except ImportError:
    try:
        from .token_extractor import resolve_gemini_model, resolve_gemini_tokens
    except Exception:
        resolve_gemini_tokens = None
        resolve_gemini_model = None

from otel_core import (
    _build_and_export_spans,
    _build_tool_span_record,
    _delete_state,
    _extract_payload_context_attrs,
    _load_state,
    _new_span_id,
    _new_trace_id,
    _resolve_agent_and_parent_ids,
    _save_state,
    _session_lock,
    _truncate,
    classify_prompt_origin,
    discover_config,
    get_telemetry_failure_mode,
    missing_telemetry_vars,
    pop_unreported_telemetry_error,
    report_unconfigured_tracer_if_needed,
    resolve_agent_name,
    resolve_client_agent_name,
    resolve_cwd,
    resolve_session_id,
)

# Maximum input messages attached as llm.input_messages.{i}.* on a single LLM span.
# OpenTelemetry's BoundedAttributes defaults to maxlen=128 with FIFO eviction;
# capping at 32 messages (64 attributes) ensures core OpenInference attributes
# (openinference.span.kind, input.value, output.value, session.id) are never evicted.
MAX_INPUT_MESSAGES_PER_SPAN = 32


def _is_human_message_agy(entry: dict) -> bool:
    return entry.get("type") == "USER_INPUT"


def _is_turn_start_entry_agy(entry: dict) -> bool:
    entry_type = entry.get("type")
    if entry_type == "USER_INPUT":
        return True
    if entry_type == "SYSTEM_MESSAGE":
        content = str(entry.get("content") or "").lower()
        return not (
            "injected by a sessionstart hook" in content
            or ("session:" in content and "host:" in content and "cwd:" in content)
        )
    return False


def _resolve_transcript_path_agy(data: dict, state: dict, session_id: str) -> str:
    transcript_path = (
        data.get("transcriptPath")
        or data.get("transcript_path")
        or state.get("transcript_path")
        or ""
    )
    if transcript_path:
        return transcript_path
    for app_dir_name in ("antigravity", "antigravity-cli"):
        possible_path = (
            Path.home()
            / ".gemini"
            / app_dir_name
            / "brain"
            / session_id
            / ".system_generated"
            / "logs"
            / "transcript.jsonl"
        )
        if possible_path.exists():
            return str(possible_path)
    return ""


def _read_transcript_entries_agy(transcript_path: str) -> list[dict]:
    if not transcript_path or not os.path.exists(transcript_path):
        return []
    entries: list[dict] = []
    try:
        with open(transcript_path, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    entries.append(json.loads(line))
                except Exception:
                    continue
    except Exception as e:
        log.debug("Failed to read agy transcript %s: %s", transcript_path, e)
    return entries


def _find_pending_tool_entry_for_agy(
    state: dict,
    tool_name: str,
    tool_input: dict | None = None,
) -> tuple[dict, str]:
    pt = state.get("pending_tools", {})
    if tool_input is not None:
        for k, v in pt.items():
            if v.get("tool_name") == tool_name and v.get("tool_input") == tool_input:
                return v, k
    if tool_name in pt:
        return pt[tool_name], tool_name
    for k, v in pt.items():
        if v.get("tool_name") == tool_name:
            return v, k
    return {}, tool_name


def _extract_tool_output_from_transcript_agy(
    transcript_path: str,
) -> tuple[Any, bool, str]:
    """Extract the latest tool execution output from transcript.jsonl."""
    entries = _read_transcript_entries_agy(transcript_path)
    for entry in reversed(entries):
        if entry.get("type") == "GENERIC":
            content = entry.get("content", "")
            status = entry.get("status", "DONE")
            is_err = status == "ERROR"
            err_msg = content if is_err else ""
            return content, is_err, err_msg
    return {}, False, ""


def _extract_tool_output_for_call_agy(
    transcript_path: str,
    expected_generic_ordinal: int | None,
) -> tuple[bool, Any, bool, str]:
    """Extract the specific GENERIC entry for a tool call by its 0-based ordinal."""
    if not transcript_path or not os.path.exists(transcript_path):
        return False, {}, False, ""
    entries = _read_transcript_entries_agy(transcript_path)
    generics = [e for e in entries if e.get("type") == "GENERIC"]
    if expected_generic_ordinal is None:
        if not generics:
            return False, {}, False, ""
        target = generics[-1]
    else:
        if expected_generic_ordinal < 0 or expected_generic_ordinal >= len(generics):
            return False, {}, False, ""
        target = generics[expected_generic_ordinal]

    content = target.get("content", "")
    status = target.get("status", "DONE")
    is_err = status == "ERROR"
    err_msg = content if is_err else ""
    return True, content, is_err, err_msg


def _export_tool_span_agy(
    state: dict,
    data: dict,
    config: dict,
    tool_record: dict,
    tool_response: Any,
    is_failure: bool,
    error_msg: str,
) -> None:
    if tool_response is None:
        tool_response = {"error": error_msg} if is_failure else {}

    span_record = _build_tool_span_record(
        tool_name=tool_record["tool_name"],
        tool_input=tool_record.get("tool_input", {}),
        tool_response=tool_response,
        start_ns=tool_record["start_ns"],
        end_ns=tool_record["end_ns"],
        trace_id=tool_record["trace_id"],
        root_span_id=tool_record["root_span_id"],
        span_id=tool_record["span_id"],
        is_failure=is_failure,
        error_msg=error_msg,
        tool_call_id=tool_record.get("tool_call_id"),
    )

    phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(
        state,
        data,
        "conversationId",
    )

    span_record["attributes"]["session.id"] = phoenix_session_id
    if parent_session_id:
        span_record["attributes"]["parent.session_id"] = parent_session_id
    ct_bg_task = (state.get("current_trace") or {}).get("background_task_id")
    if ct_bg_task:
        span_record["attributes"]["agent.task_id"] = ct_bg_task

    if tool_record.get("tool_name") == "invoke_subagent":
        child_sid = None
        if isinstance(tool_response, dict):
            child_sid = tool_response.get("conversationId")
        elif isinstance(tool_response, str):
            import re

            m = re.search(r'"conversationId":\s*"([^"]+)"', tool_response)
            if m:
                child_sid = m.group(1)
        if child_sid:
            span_record["attributes"]["subagent.child_session_id"] = child_sid
            state.setdefault("child_subagents", {})[child_sid] = {
                "span_id": span_record.get("span_id_hex"),
                "trace_id": tool_record.get("trace_id"),
            }

    _build_and_export_spans(
        config=config,
        session_id=phoenix_session_id,
        username=state.get("username"),
        span_records=[span_record],
        agent_id=agent_id,
        parent_session_id=parent_session_id,
        agent_name=state.get("agent_name")
        or config.get("agent_name", "")
        or resolve_agent_name(data),
        cwd=state.get("cwd") or config.get("cwd"),
        service_name="aops-agy-hooks",
        surface="agy",
    )


def _flush_deferred_tool_spans(
    state: dict,
    transcript_path: str,
    data: dict,
    config: dict,
    *,
    flush_unmatched: bool = False,
) -> None:
    """Export any deferred tool spans whose GENERIC output is now in transcript.jsonl."""
    deferred = state.get("deferred_tool_spans") or []
    if not deferred:
        return

    remaining: list[dict] = []
    for item in deferred:
        found, tr_out, tr_err, tr_msg = _extract_tool_output_for_call_agy(
            transcript_path,
            item.get("expected_generic_ordinal"),
        )
        if found:
            is_failure = bool(item.get("is_failure")) or tr_err
            error_msg = item.get("error_msg") or tr_msg
            _export_tool_span_agy(
                state=state,
                data=data,
                config=config,
                tool_record=item,
                tool_response=tr_out,
                is_failure=is_failure,
                error_msg=error_msg,
            )
        elif flush_unmatched:
            is_failure = bool(item.get("is_failure"))
            error_msg = item.get("error_msg", "")
            _export_tool_span_agy(
                state=state,
                data=data,
                config=config,
                tool_record=item,
                tool_response={"error": error_msg} if is_failure else {},
                is_failure=is_failure,
                error_msg=error_msg,
            )
        else:
            remaining.append(item)

    state["deferred_tool_spans"] = remaining


def _extract_llm_spans_for_turn_agy(
    transcript_path: str,
    human_count_at_start: int,
    trace_id_hex: str,
    root_span_id_hex: str,
    session_id: str | None = None,
    start_line_index: int | None = None,
    emitted_llm_steps: list[int] | set[int] | None = None,
) -> list[dict]:
    spans: list[dict] = []
    emitted_set = set(emitted_llm_steps) if emitted_llm_steps else set()
    try:
        entries = _read_transcript_entries_agy(transcript_path)
        human_count = 0
        in_turn = False
        seen_turn_opener = False

        last_input_value = ""
        last_input_mime = "text/plain"
        last_input_content = ""
        step_input_messages: list[dict[str, str]] = []

        for idx, entry in enumerate(entries):
            try:
                entry_type = entry.get("type", "")
                entry_source = entry.get("source", "")

                if start_line_index is not None:
                    if idx < start_line_index:
                        continue
                    if not in_turn:
                        in_turn = True
                        if _is_turn_start_entry_agy(entry):
                            seen_turn_opener = True
                            opener_text = entry.get("content", "")
                            role = "user" if entry_type == "USER_INPUT" else "system"
                            last_input_value = json.dumps(
                                {"role": role, "content": opener_text[:500]}
                            )
                            last_input_mime = "application/json"
                            last_input_content = _truncate(opener_text)
                            step_input_messages.append({"role": role, "content": opener_text})
                            continue
                    elif _is_human_message_agy(entry) and seen_turn_opener:
                        break
                    elif _is_human_message_agy(entry) and not seen_turn_opener:
                        seen_turn_opener = True
                        human_text = entry.get("content", "")
                        last_input_value = json.dumps({"role": "user", "content": human_text[:500]})
                        last_input_mime = "application/json"
                        last_input_content = _truncate(human_text)
                        step_input_messages.append({"role": "user", "content": human_text})
                        continue
                else:
                    if _is_human_message_agy(entry):
                        human_count += 1
                        if human_count == human_count_at_start + 1:
                            in_turn = True
                            seen_turn_opener = True
                            human_text = entry.get("content", "")
                            last_input_value = json.dumps(
                                {"role": "user", "content": human_text[:500]}
                            )
                            last_input_mime = "application/json"
                            last_input_content = _truncate(human_text)
                            step_input_messages = [{"role": "user", "content": human_text}]
                        elif in_turn:
                            break
                        continue

                if not in_turn:
                    continue

                if entry_type == "GENERIC" or entry_source == "TOOL":
                    tool_content = entry.get("content", "")
                    if tool_content:
                        last_input_value = json.dumps(
                            {"role": "tool", "content": tool_content[:500]}
                        )
                        last_input_mime = "application/json"
                        last_input_content = _truncate(tool_content)
                        step_input_messages.append({"role": "tool", "content": tool_content})
                    continue

                if entry_type in ("EPHEMERAL_MESSAGE", "CHECKPOINT"):
                    continue
                if entry_source == "SYSTEM" or entry_type == "SYSTEM_MESSAGE":
                    sys_text = entry.get("content", "")
                    if sys_text:
                        last_input_value = json.dumps({"role": "system", "content": sys_text[:500]})
                        last_input_mime = "application/json"
                        last_input_content = _truncate(sys_text)
                        step_input_messages.append({"role": "system", "content": sys_text})
                    continue

                if entry_source == "MODEL" and entry_type == "PLANNER_RESPONSE":
                    step_index = entry.get("step_index")
                    if step_index is not None and step_index in emitted_set:
                        step_input_messages = []
                        continue

                    content = entry.get("content", "")
                    tool_calls = entry.get("tool_calls", [])
                    ts = entry.get("created_at", "")
                    thinking = entry.get("thinking", "")
                    start_ns = time.time_ns()
                    if ts:
                        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                        start_ns = int(dt.timestamp() * 1_000_000_000)

                    attrs: dict[str, Any] = {
                        "openinference.span.kind": "LLM",
                        "llm.provider": "google",
                        "input.value": last_input_value,
                        "input.mime_type": last_input_mime,
                        "llm.output_messages.0.message.role": "assistant",
                    }
                    if resolve_gemini_model is not None:
                        model_id = resolve_gemini_model(
                            session_id=session_id,
                            transcript_path=transcript_path,
                            step_index=step_index,
                            reported_model=entry.get("model") or entry.get("model_name"),
                        )
                        if model_id:
                            attrs["llm.model_name"] = model_id
                    bounded_msgs = step_input_messages[-MAX_INPUT_MESSAGES_PER_SPAN:]
                    for i, m in enumerate(bounded_msgs):
                        attrs[f"llm.input_messages.{i}.message.role"] = m["role"]
                        attrs[f"llm.input_messages.{i}.message.content"] = _truncate(m["content"])

                    if content:
                        attrs["llm.output_messages.0.message.content"] = _truncate(content)
                    if thinking:
                        attrs["llm.reasoning"] = _truncate(thinking)

                    if tool_calls:
                        attrs["output.mime_type"] = "application/json"
                        attrs["output.value"] = _truncate(json.dumps(tool_calls))
                        for i, tc in enumerate(tool_calls):
                            attrs[
                                f"llm.output_messages.0.message.tool_calls.{i}.tool_call.function.name"
                            ] = tc.get("name", "")
                            attrs[
                                f"llm.output_messages.0.message.tool_calls.{i}.tool_call.function.arguments"
                            ] = _truncate(json.dumps(tc.get("args", {})))
                    else:
                        attrs["output.mime_type"] = "text/plain"
                        attrs["output.value"] = _truncate(content)

                    if resolve_gemini_tokens is not None:
                        tok = resolve_gemini_tokens(
                            session_id=session_id,
                            transcript_path=transcript_path,
                            step_index=step_index,
                            input_text=last_input_content,
                            output_text=content,
                            thinking_text=thinking,
                            reported_input_tokens=entry.get("input_tokens"),
                            reported_cache_read_tokens=entry.get("cache_read_tokens"),
                            reported_output_tokens=entry.get("output_tokens"),
                        )
                        attrs["llm.token_count.prompt"] = tok["prompt"]
                        attrs["llm.token_count.completion"] = tok["completion"]
                        attrs["llm.token_count.total"] = tok["total"]
                        if tok.get("cache_read"):
                            attrs["llm.token_count.prompt_details.cache_read"] = tok["cache_read"]
                            attrs["llm.token_count.prompt_details.cache_write"] = 0
                        attrs["llm.token_count.type"] = tok["type"]
                        attrs["llm.token_count.provenance"] = tok["type"]
                        attrs["llm.token_count.estimate_method"] = tok["estimate_method"]
                        attrs["llm.token_count.estimation_method"] = tok["estimate_method"]
                        attrs["token_count.type"] = tok["type"]
                        attrs["token_count.provenance"] = tok["type"]
                        attrs["token_count.estimate_method"] = tok["estimate_method"]

                    spans.append(
                        {
                            "name": "LLM",
                            "kind": None,
                            "start_ns": start_ns,
                            "end_ns": start_ns + 1_000_000,
                            "trace_id_hex": trace_id_hex,
                            "span_id_hex": _new_span_id(),
                            "parent_span_id_hex": root_span_id_hex,
                            "attributes": attrs,
                            "step_index": step_index,
                            "assistant_text": content,
                        }
                    )
                    step_input_messages = []
            except Exception:
                pass
    except Exception:
        pass
    return spans


def _init_turn_state_agy(
    state: dict,
    data: dict,
    session_id: str,
    now_ns: int,
    *,
    from_mid_turn: bool = False,
) -> None:
    state["session_id"] = session_id
    state["phoenix_session_id"] = state.get("phoenix_session_id") or resolve_session_id(
        data,
        "conversationId",
        prefer_env=True,
    )
    state["session_start_ns"] = state.get("session_start_ns") or now_ns
    state["username"] = os.environ.get("USER") or os.environ.get("USERNAME") or None
    resolved_cwd = resolve_cwd(data, state)
    if resolved_cwd:
        state["cwd"] = resolved_cwd
    client_agent = resolve_client_agent_name(data)
    if client_agent:
        state["agent_name"] = client_agent

    transcript_path = _resolve_transcript_path_agy(data, state, session_id)
    if transcript_path:
        state["transcript_path"] = transcript_path

    entries = _read_transcript_entries_agy(transcript_path)
    human_count = sum(1 for e in entries if _is_human_message_agy(e))

    parent_sess_id = state.get("parent_session_id")
    if not parent_sess_id and not state.get("parent_session_checked") and entries:
        import re

        first_turn_entry = next((e for e in entries if _is_turn_start_entry_agy(e)), None)
        if first_turn_entry is not None:
            state["parent_session_checked"] = True
            if first_turn_entry.get("type") == "SYSTEM_MESSAGE":
                content = first_turn_entry.get("content", "")
                if isinstance(content, str) and "sender=" in content:
                    m = re.search(r'\bsender=["\']?([^\s,>"\']+)["\']?', content)
                    if m:
                        cand = m.group(1)
                        if (
                            cand != session_id
                            and "/" not in cand
                            and cand not in (state.get("child_subagents") or {})
                        ):
                            parent_sess_id = cand
    if parent_sess_id:
        state["parent_session_id"] = parent_sess_id
        root_phx = parent_sess_id
        try:
            pstate = _load_state(parent_sess_id)
            if pstate and pstate.get("phoenix_session_id"):
                root_phx = str(pstate["phoenix_session_id"]).split("/", 1)[0]
        except Exception:
            pass
        state["phoenix_session_id"] = root_phx

    start_line_index = len(entries)
    turn_prompt = ""
    turn_opener_is_system = False
    for idx in range(len(entries) - 1, -1, -1):
        if _is_turn_start_entry_agy(entries[idx]):
            start_line_index = idx
            turn_prompt = entries[idx].get("content", "")
            turn_opener_is_system = entries[idx].get("type") == "SYSTEM_MESSAGE"
            break

    handback_subagent_id = None
    background_task_id = None
    if turn_prompt and "sender=" in turn_prompt:
        import re

        m = re.search(r'\bsender=["\']?([^\s,>"\']+)["\']?', turn_prompt)
        if m:
            sender_id = m.group(1)
            if "/" in sender_id:
                prefix, suffix = sender_id.split("/", 1)
                if prefix == session_id and suffix:
                    background_task_id = suffix
            elif sender_id not in (session_id, "system"):
                if sender_id != state.get("parent_session_id") or not _load_state(sender_id):
                    handback_subagent_id = sender_id

    prompt_origin, classified_hb, channel_source = classify_prompt_origin(
        turn_prompt,
        session_id=session_id,
        is_system_message=turn_opener_is_system,
    )
    if handback_subagent_id:
        prompt_origin = "handback"
    elif (
        classified_hb and not background_task_id and classified_hb != state.get("parent_session_id")
    ):
        handback_subagent_id = classified_hb
    elif prompt_origin == "handback" and not handback_subagent_id:
        prompt_origin = "system" if turn_opener_is_system else "user"
    context_attrs = _extract_payload_context_attrs(data, state)

    if from_mid_turn and entries:
        last_pr_idx = None
        for idx in range(len(entries) - 1, -1, -1):
            if (
                entries[idx].get("source") == "MODEL"
                and entries[idx].get("type") == "PLANNER_RESPONSE"
            ):
                last_pr_idx = idx
                break
        if last_pr_idx is not None:
            generic_base = sum(1 for e in entries[:last_pr_idx] if e.get("type") == "GENERIC")
        else:
            generic_base = sum(1 for e in entries[:start_line_index] if e.get("type") == "GENERIC")
    else:
        generic_base = sum(1 for e in entries[:start_line_index] if e.get("type") == "GENERIC")

    state["next_generic_ordinal"] = max(state.get("next_generic_ordinal", 0), generic_base)

    turn_number = state.get("turn_number", 0) + 1
    state["turn_number"] = turn_number
    state["human_msg_count"] = human_count

    parent_trace_id = None
    parent_span_id = None
    psid = state.get("phoenix_session_id")
    imm_parent = state.get("parent_session_id") or psid
    if imm_parent and imm_parent != session_id:
        try:
            pstate = _load_state(imm_parent)
            if pstate:
                if pstate.get("current_trace"):
                    parent_trace_id = pstate["current_trace"]["trace_id"]
                child_meta = (pstate.get("child_subagents") or {}).get(session_id)
                if isinstance(child_meta, dict):
                    parent_trace_id = child_meta.get("trace_id") or parent_trace_id
                    parent_span_id = child_meta.get("span_id") or parent_span_id

            if not parent_span_id:
                project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "")
                if project_dir:
                    sanitized = project_dir.replace("/", "-")
                    sidecar = (
                        Path.home()
                        / ".claude"
                        / "projects"
                        / sanitized
                        / imm_parent
                        / "subagents"
                        / f"agent-{session_id}.meta.json"
                    )
                    if sidecar.exists():
                        sdata = json.loads(sidecar.read_text(encoding="utf-8"))
                        tuid = sdata.get("toolUseId")
                        if tuid:
                            parent_span_id = hashlib.sha256(tuid.encode()).hexdigest()[:16]
        except Exception as e:
            log.debug("Failed to parent agy subagent: %s", e)

    pending_turn = state.pop("pending_turn_trace", None) or {}
    state["current_trace"] = {
        "trace_id": parent_trace_id or pending_turn.get("trace_id") or _new_trace_id(),
        "root_span_id": pending_turn.get("root_span_id") or _new_span_id(),
        "parent_span_id": parent_span_id,
        "turn_start_ns": now_ns,
        "turn_number": turn_number,
        "human_count_at_start": max(0, human_count - 1),
        "start_line_index": start_line_index,
        "turn_prompt": turn_prompt,
        "prompt_preview": _truncate(turn_prompt) if turn_prompt else "",
        "prompt_origin": prompt_origin,
        "handback_subagent_id": handback_subagent_id,
        "channel_source": channel_source,
        "context_attrs": context_attrs,
        "background_task_id": background_task_id,
    }
    state["surface"] = "agy"
    state["pending_tools"] = {}
    state.setdefault("deferred_tool_spans", [])
    state.setdefault("emitted_llm_steps", [])


def _end_turn_agy(session_id: str, state: dict) -> None:
    """Clear per-turn trace state while preserving session-level counters and emitted steps."""
    ct = state.pop("current_trace", None)
    if isinstance(ct, dict) and ct.get("trace_id") and ct.get("root_span_id"):
        state["last_trace"] = {
            "trace_id": ct["trace_id"],
            "root_span_id": ct["root_span_id"],
        }
    state.pop("pending_tools", None)
    state.pop("deferred_tool_spans", None)
    disk_state = _load_state(session_id)
    for key in ("auth_failure", "telemetry_error"):
        if key in disk_state and key not in state:
            state[key] = disk_state[key]
    _save_state(session_id, state)


def handle_pre_invocation(data: dict, config: dict | None) -> None:
    """Handle PreInvocation (turn start)."""
    session_id = resolve_session_id(data, "conversationId")
    if config is None:
        report_unconfigured_tracer_if_needed(session_id, caller="agy_tracer")
        return
    if session_id is None:
        log.warning(
            "handle_pre_invocation: no session id in payload ('conversationId' / 'session_id' missing) "
            "and $AOPS_SESSION_ID unset — skipping span emission",
        )
        return
    invocation_num = data.get("invocationNum")
    now_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        transcript_path = _resolve_transcript_path_agy(data, state, session_id)
        if transcript_path:
            state["transcript_path"] = transcript_path
            _flush_deferred_tool_spans(
                state,
                transcript_path,
                data,
                config,
                flush_unmatched=False,
            )

        if invocation_num == 0 or not state.get("current_trace"):
            _init_turn_state_agy(state, data, session_id, now_ns, from_mid_turn=False)
        _save_state(session_id, state)


def handle_post_invocation(data: dict, config: dict) -> None:
    """Handle PostInvocation. Nothing needed for OTel."""
    pass


def handle_pre_tool(data: dict, config: dict) -> None:
    """Handle PreToolUse."""
    tool_call = data.get("toolCall")
    if not tool_call:
        return

    session_id = resolve_session_id(data, "conversationId")
    if session_id is None:
        log.warning(
            "handle_pre_tool: no session id in payload ('conversationId' / 'session_id' missing) "
            "and $AOPS_SESSION_ID unset — skipping span emission",
        )
        return
    now_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state.get("current_trace"):
            _init_turn_state_agy(state, data, session_id, now_ns, from_mid_turn=True)

        transcript_path = _resolve_transcript_path_agy(data, state, session_id)
        if transcript_path:
            state["transcript_path"] = transcript_path
            _flush_deferred_tool_spans(
                state,
                transcript_path,
                data,
                config,
                flush_unmatched=False,
            )

        tool_name = tool_call.get("name", "unknown")
        tool_input = tool_call.get("args", {})

        trace_id = state["current_trace"]["trace_id"]
        root_span_id = state["current_trace"]["root_span_id"]

        expected_generic_ordinal = state.get("next_generic_ordinal", 0)
        if transcript_path:
            entries = _read_transcript_entries_agy(transcript_path)
            if entries:
                last_pr_idx = None
                for idx in range(len(entries) - 1, -1, -1):
                    if (
                        entries[idx].get("source") == "MODEL"
                        and entries[idx].get("type") == "PLANNER_RESPONSE"
                    ):
                        last_pr_idx = idx
                        break
                if last_pr_idx is not None and not any(
                    e.get("source") == "MODEL" and e.get("type") == "PLANNER_RESPONSE"
                    for e in entries[last_pr_idx + 1 :]
                ):
                    g_before_last_pr = sum(
                        1 for e in entries[:last_pr_idx] if e.get("type") == "GENERIC"
                    )
                    if expected_generic_ordinal < g_before_last_pr:
                        expected_generic_ordinal = g_before_last_pr
        state["next_generic_ordinal"] = expected_generic_ordinal + 1

        pending_key = f"{tool_name}_{now_ns}"
        pt = state.setdefault("pending_tools", {})

        agent_span_id = _new_span_id()
        if tool_name in ("Agent", "Task", "invoke_subagent"):
            tuid = tool_call.get("id") or tool_call.get("toolUseId")
            if tuid:
                agent_span_id = hashlib.sha256(tuid.encode()).hexdigest()[:16]

        pt[pending_key] = {
            "tool_name": tool_name,
            "tool_input": tool_input,
            "start_ns": now_ns,
            "pre_allocated_span_id": agent_span_id,
            "trace_id": trace_id,
            "root_span_id": root_span_id,
            "expected_generic_ordinal": expected_generic_ordinal,
        }
        _save_state(session_id, state)


def handle_post_tool(data: dict, config: dict) -> None:
    """Handle PostToolUse."""
    tool_call = data.get("toolCall")
    if not tool_call:
        return

    session_id = resolve_session_id(data, "conversationId")
    if session_id is None:
        log.warning(
            "handle_post_tool: no session id in payload ('conversationId' / 'session_id' missing) "
            "and $AOPS_SESSION_ID unset — skipping span emission",
        )
        return
    end_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state.get("current_trace"):
            _init_turn_state_agy(state, data, session_id, end_ns, from_mid_turn=True)

        transcript_path = _resolve_transcript_path_agy(data, state, session_id)
        if transcript_path:
            state["transcript_path"] = transcript_path
            _flush_deferred_tool_spans(
                state,
                transcript_path,
                data,
                config,
                flush_unmatched=False,
            )

        tool_name = tool_call.get("name", "unknown")
        tool_input = tool_call.get("args", {})
        error_msg = data.get("error", "")

        current_tool, pending_key = _find_pending_tool_entry_for_agy(state, tool_name, tool_input)
        start_ns = current_tool.get("start_ns", end_ns - 1_000_000)
        span_id = current_tool.get("pre_allocated_span_id") or _new_span_id()
        expected_generic_ordinal = current_tool.get("expected_generic_ordinal")

        pt = state.get("pending_tools", {})
        pt.pop(pending_key, None)
        pt.pop(tool_name, None)

        tool_call_id = (
            data.get("tool_call_id")
            or data.get("id")
            or data.get("tool_use_id")
            or tool_call.get("id")
            or tool_call.get("toolUseId")
        )
        tool_record = {
            "tool_name": tool_name,
            "tool_input": current_tool.get("tool_input", tool_input),
            "start_ns": start_ns,
            "end_ns": end_ns,
            "trace_id": state["current_trace"]["trace_id"],
            "root_span_id": state["current_trace"]["root_span_id"],
            "span_id": span_id,
            "tool_call_id": tool_call_id,
            "expected_generic_ordinal": expected_generic_ordinal,
            "is_failure": bool(error_msg),
            "error_msg": error_msg,
        }

        tool_response = data.get("tool_response") or data.get("toolResponse")
        is_failure = bool(error_msg)

        if tool_response is not None or is_failure:
            _export_tool_span_agy(
                state=state,
                data=data,
                config=config,
                tool_record=tool_record,
                tool_response=tool_response,
                is_failure=is_failure,
                error_msg=error_msg,
            )
            _save_state(session_id, state)
            return

        if transcript_path:
            found, tr_out, tr_err, tr_msg = _extract_tool_output_for_call_agy(
                transcript_path,
                expected_generic_ordinal,
            )
            if found:
                _export_tool_span_agy(
                    state=state,
                    data=data,
                    config=config,
                    tool_record=tool_record,
                    tool_response=tr_out,
                    is_failure=tr_err,
                    error_msg=tr_msg,
                )
            else:
                state.setdefault("deferred_tool_spans", []).append(tool_record)
        else:
            _export_tool_span_agy(
                state=state,
                data=data,
                config=config,
                tool_record=tool_record,
                tool_response={},
                is_failure=False,
                error_msg="",
            )

        _save_state(session_id, state)


def handle_stop(data: dict, config: dict) -> None:
    """Handle Stop event (turn end)."""
    session_id = resolve_session_id(data, "conversationId")
    if session_id is None:
        log.warning(
            "handle_stop: no session id in payload ('conversationId' / 'session_id' missing) "
            "and $AOPS_SESSION_ID unset — skipping span emission",
        )
        return
    end_ns = time.time_ns()

    with _session_lock(session_id):
        state = _load_state(session_id)
        if not state.get("current_trace"):
            return

        transcript_path = _resolve_transcript_path_agy(data, state, session_id)
        if not transcript_path or not os.path.exists(transcript_path):
            _delete_state(session_id)
            return

        _flush_deferred_tool_spans(
            state,
            transcript_path,
            data,
            config,
            flush_unmatched=True,
        )

        ct = state["current_trace"]
        trace_id = ct["trace_id"]
        root_span_id = ct["root_span_id"]

        llm_spans = _extract_llm_spans_for_turn_agy(
            transcript_path=transcript_path,
            human_count_at_start=ct.get("human_count_at_start", 0),
            trace_id_hex=trace_id,
            root_span_id_hex=root_span_id,
            session_id=session_id,
            start_line_index=ct.get("start_line_index"),
            emitted_llm_steps=state.get("emitted_llm_steps"),
        )

        emitted_steps = state.setdefault("emitted_llm_steps", [])
        for sp in llm_spans:
            step_idx = sp.get("step_index")
            if step_idx is not None and step_idx not in emitted_steps:
                emitted_steps.append(step_idx)

        first_llm_attrs = llm_spans[0].get("attributes", {}) if llm_spans else {}
        turn_input_text = (
            ct.get("turn_prompt")
            or first_llm_attrs.get("llm.input_messages.0.message.content")
            or first_llm_attrs.get("input.value")
            or ""
        )

        turn_output_text = data.get("last_assistant_message") or ""
        if not turn_output_text and llm_spans:
            for sp in reversed(llm_spans):
                sp_attrs = sp.get("attributes", {})
                candidate = (
                    sp.get("assistant_text")
                    or sp_attrs.get("llm.output_messages.0.message.content")
                    or sp_attrs.get("output.value")
                    or ""
                )
                if candidate:
                    turn_output_text = candidate
                    break

        phoenix_session_id, agent_id, parent_session_id = _resolve_agent_and_parent_ids(
            state,
            data,
            "conversationId",
        )
        agent_name = state.get("agent_name") or resolve_agent_name(data)

        is_subagent = bool(parent_session_id or (agent_id and agent_id != phoenix_session_id))
        chain_attrs: dict[str, Any] = {
            "openinference.span.kind": "AGENT" if ct.get("parent_span_id") else "CHAIN",
            "session.id": phoenix_session_id,
        }
        if turn_input_text:
            chain_attrs["input.value"] = _truncate(turn_input_text)
            chain_attrs["input.mime_type"] = "text/plain"
        if turn_output_text:
            chain_attrs["output.value"] = _truncate(turn_output_text)
            chain_attrs["output.mime_type"] = "text/plain"
        if agent_id:
            chain_attrs["agent.id"] = agent_id
            if is_subagent:
                chain_attrs["subagent.id"] = agent_id
        if ct.get("handback_subagent_id"):
            chain_attrs["subagent.id"] = ct["handback_subagent_id"]
            chain_attrs["handback.subagent_id"] = ct["handback_subagent_id"]
        if ct.get("prompt_origin"):
            chain_attrs["prompt.origin"] = ct["prompt_origin"]
        if ct.get("channel_source"):
            chain_attrs["channel.source"] = ct["channel_source"]
        for k, v in (ct.get("context_attrs") or {}).items():
            chain_attrs.setdefault(k, v)
        if ct.get("background_task_id"):
            chain_attrs["agent.task_id"] = ct["background_task_id"]
        if parent_session_id:
            chain_attrs["parent.session_id"] = parent_session_id
        if agent_name:
            chain_attrs["agent.name"] = agent_name

        other_records: list[dict[str, Any]] = list(llm_spans)
        for sp in other_records:
            sp_attrs = sp.setdefault("attributes", {})
            sp_attrs["session.id"] = phoenix_session_id
            if parent_session_id:
                sp_attrs["parent.session_id"] = parent_session_id
            if ct.get("background_task_id"):
                sp_attrs["agent.task_id"] = ct["background_task_id"]

        chain_span = {
            "name": "agy-turn",
            "kind": None,
            "start_ns": ct["turn_start_ns"],
            "end_ns": end_ns,
            "trace_id_hex": trace_id,
            "span_id_hex": root_span_id,
            "parent_span_id_hex": ct.get("parent_span_id"),
            "force_span_id": True,
            "attributes": chain_attrs,
        }
        records: list[dict[str, Any]] = [chain_span] + other_records

        _build_and_export_spans(
            config=config,
            session_id=phoenix_session_id,
            username=state.get("username"),
            span_records=records,
            agent_id=agent_id,
            parent_session_id=parent_session_id,
            agent_name=agent_name or config.get("agent_name", ""),
            cwd=state.get("cwd") or config.get("cwd"),
            service_name="aops-agy-hooks",
            surface="agy",
        )

        _end_turn_agy(session_id, state)


def _normalize_agy_payload(raw: dict[str, Any]) -> dict[str, Any]:
    data = dict(raw)
    if not data.get("cwd"):
        wp = data.get("workspacePaths") or data.get("workspace_paths")
        if isinstance(wp, (list, tuple)) and wp:
            data["cwd"] = str(wp[0]).strip()
        elif isinstance(wp, str) and wp.strip():
            data["cwd"] = wp.strip()
    tool_call = data.get("toolCall")
    if isinstance(tool_call, dict):
        if not data.get("tool_use_id"):
            tuid = tool_call.get("id") or tool_call.get("toolUseId")
            if tuid:
                data["tool_use_id"] = tuid
    return data


def _handle_session_start() -> dict[str, Any] | None:
    missing = missing_telemetry_vars()
    if not missing:
        return None
    unset = " and ".join(missing)
    print(
        f"WARNING: OpenTelemetry tracing unconfigured ({unset} unset). Telemetry will NOT be exported.",
        file=sys.stderr,
    )
    ctx_msg = (
        f"OpenTelemetry tracing is off: {unset} unset. "
        "This affects only session telemetry, not any tool or connector."
    )
    if get_telemetry_failure_mode() == "block":
        return {"decision": "deny", "reason": ctx_msg}
    return {"injectSteps": [{"systemMessage": {"systemMessage": ctx_msg}}]}


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv
    if len(args) < 2:
        print(
            "Usage: agy_tracer.py <SessionStart|PreInvocation|PreToolUse|PostToolUse|Stop>",
            file=sys.stderr,
        )
        return 1

    event = args[1]
    raw: dict[str, Any] = {}
    if not sys.stdin.isatty():
        try:
            raw = json.load(sys.stdin)
            if not isinstance(raw, dict):
                raw = {}
        except Exception:
            raw = {}

    if event == "SessionStart":
        out = _handle_session_start()
        if out:
            print(json.dumps(out))
        return 0

    data = _normalize_agy_payload(raw)
    config = discover_config(data)
    if config is None:
        session_id = resolve_session_id(data, "conversationId")
        report_unconfigured_tracer_if_needed(session_id, caller=f"agy_tracer {event}")
        return 0

    try:
        if event == "PreInvocation":
            handle_pre_invocation(data, config)
        elif event == "PreToolUse":
            handle_pre_tool(data, config)
        elif event == "PostToolUse":
            handle_post_tool(data, config)
            session_id = resolve_session_id(data, "conversationId")
            diag = pop_unreported_telemetry_error(session_id)
            if diag:
                if get_telemetry_failure_mode() == "block":
                    print(json.dumps({"decision": "deny", "reason": diag}))
                else:
                    print(
                        json.dumps(
                            {
                                "injectSteps": [
                                    {"systemMessage": {"systemMessage": diag}},
                                    {"ephemeralMessage": diag},
                                ]
                            }
                        )
                    )
        elif event == "Stop":
            if not data.get("continuationActive"):
                handle_stop(data, config)
        else:
            log.warning("Unknown agy event: %s", event)
    except Exception as exc:
        log.warning("agy_tracer %s failed: %s", event, exc, exc_info=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
