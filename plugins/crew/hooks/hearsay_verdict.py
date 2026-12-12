#!/usr/bin/env python3
"""Record a hearsay verdict, emit its OpenTelemetry span, and disarm the gate.

A verdict is one token (PASS, AMENDED, REVISE, FAIL) and a non-empty natural-language
reason. The reason may come from a file or stdin so that free text stays off
the command line, where harness guards scan it. Substantive review of reports
and reasons belongs to checking agents; this recorder enforces only gate slot
integrity, token validity, non-empty reasons, and fail-closed OTel emission.

A verdict is traced once its span is exported: an unacknowledged export raises,
and the gate stays armed. When tracing is not configured at all (no endpoint),
holding the gate would deadlock the checker into silence, so the verdict is
appended to a local ledger instead, the gate disarms, and the result and stderr
carry an explicit ``untraced`` flag.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from hearsay_gate import (
    _canonical_agent_id,
    _normalized_body_hash,
    _safe_token,
    _state_dir,
    disarm,
    find_armed_owner,
    get_judged,
    get_state,
    is_armed,
    mint_verification_id,
)

_GATE_MINTED_ID_RE = re.compile(r"^(?:report-[0-9a-f]{8}(?:-|$)|toolu_)", re.IGNORECASE)


def is_gate_minted_id(identifier: str) -> bool:
    """True for gate-generated report-<8hex> or tool_use_id report identifiers."""
    return bool(_GATE_MINTED_ID_RE.match((identifier or "").strip()))


VERDICTS: tuple[str, ...] = ("PASS", "AMENDED", "REVISE", "FAIL")

_TASK_ID_RE = re.compile(
    r"^(?:task|epic|aops|wf)[_-][a-zA-Z0-9_-]+$"
    r"|^(?:[a-z][a-z0-9-]*[_-])?[0-9a-f]{8}$"
    r"|^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
    r"|^(?:engine-)?task-\d+$",
    re.IGNORECASE,
)
_NON_TASK_PREFIXES = ("verdict-", "report-", "toolu_")
_KNOWN_NON_TASK_IDS = {"ns", "default", "academicops", "aops"}


def is_task_id(identifier: str) -> bool:
    """Return True if identifier resembles a task or epic ID."""
    if not identifier:
        return False
    tid = identifier.strip()
    low = tid.lower()
    if low in _KNOWN_NON_TASK_IDS:
        return False
    if any(low.startswith(p) for p in _NON_TASK_PREFIXES):
        return False
    if _TASK_ID_RE.match(tid):
        return True
    if re.match(r"^[a-z][a-z0-9_.-]*[_-][0-9a-f]{6,}$", tid, re.IGNORECASE):
        return True
    return False


class TracingUnconfigured(RuntimeError):
    """No OTel endpoint is configured, so no span can be exported."""


def untraced_ledger_path() -> Path:
    """Durable fallback ledger for verdicts that could not be traced."""
    return _state_dir() / "untraced_verdicts.jsonl"


def _append_untraced_ledger(entry: dict[str, Any]) -> Path:
    """Append one verdict record to the local ledger; raises OSError if it cannot land."""
    path = untraced_ledger_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return path


def _import_claude_code_tracer() -> Any:
    import claude_code_tracer  # type: ignore[import-not-found]

    return claude_code_tracer


def _surface(state: dict[str, Any] | None) -> str:
    if os.environ.get("GITHUB_ACTIONS"):
        return "github-actions"
    if state and state.get("surface") == "agy":
        return "agy"
    if os.environ.get("ANTIGRAVITY_CLI") or os.environ.get("GEMINI_CLI"):
        return "agy"
    return "claude-code"


_TRACEPARENT_RE = re.compile(r"^([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$")


def _parse_traceparent(raw: str | None) -> tuple[str, str, str] | None:
    tp = (raw or "").strip().lower()
    m = _TRACEPARENT_RE.fullmatch(tp)
    if not m:
        return None
    version, trace_id, span_id, _flags = m.groups()
    if version == "ff" or trace_id == "0" * 32 or span_id == "0" * 16:
        return None
    return trace_id, span_id, tp


def _export_tool_span(
    tracer_mod: Any,
    session_id: str,
    tool_name: str,
    tool_input: dict[str, Any],
    tool_response: dict[str, Any],
    attributes: dict[str, Any],
    config: dict[str, Any] | None,
    agent_id: str | None = None,
) -> None:
    """Ship one TOOL span through claude_code_tracer's pipeline, or raise RuntimeError."""
    if config is None:
        config = tracer_mod.discover_config()
    if config is None:
        raise TracingUnconfigured("hearsay_verdict: tracing is not configured (no OTel endpoint)")

    now_ns = time.time_ns()
    trace_id = tracer_mod._new_trace_id()
    parent_span_id = tracer_mod._new_span_id()

    env_session_id = os.environ.get("AOPS_SESSION_ID")
    canon_agent = _canonical_agent_id(session_id, agent_id)
    state = (tracer_mod._load_state(canon_agent) if canon_agent else None) or (
        tracer_mod._load_state(session_id) if session_id else {}
    )
    if not state and env_session_id and env_session_id != session_id:
        state = tracer_mod._load_state(env_session_id)

    resolved_agent_id: str | None = None
    parent_session_id = None
    if state and hasattr(tracer_mod, "_resolve_agent_and_parent_ids"):
        phoenix_session_id, resolved_agent_id, parent_session_id = (
            tracer_mod._resolve_agent_and_parent_ids(state)
        )
    else:
        raw_phx = (
            (state.get("phoenix_session_id") if state else None) or env_session_id or session_id
        )
        phoenix_session_id = str(raw_phx).split("/", 1)[0]
        if session_id and session_id != phoenix_session_id:
            resolved_agent_id = session_id.split("/", 1)[1] if "/" in session_id else session_id
            parent_session_id = (
                state.get("parent_session_id") if state else None
            ) or phoenix_session_id

    if canon_agent:
        resolved_agent_id = canon_agent
        if not parent_session_id and phoenix_session_id and canon_agent != phoenix_session_id:
            parent_session_id = phoenix_session_id

    parsed_tp = _parse_traceparent(os.environ.get("TRACEPARENT"))
    current_trace = state.get("current_trace") if isinstance(state, dict) else None
    clean_tp: str | None = None
    if parsed_tp is not None:
        trace_id, parent_span_id, clean_tp = parsed_tp
    elif (
        isinstance(current_trace, dict)
        and current_trace.get("trace_id")
        and current_trace.get("root_span_id")
    ):
        trace_id = current_trace["trace_id"]
        parent_span_id = current_trace["root_span_id"]

    attrs_to_apply = dict(attributes)
    if "hearsay.judged_text" in attrs_to_apply:
        attrs_to_apply["hearsay.judged_text"] = tracer_mod._redact_secrets(
            attrs_to_apply["hearsay.judged_text"]
        )

    record = tracer_mod._build_tool_span_record(
        tool_name=tool_name,
        tool_input=tool_input,
        tool_response=tool_response,
        start_ns=now_ns,
        end_ns=now_ns + 1_000_000,
        trace_id=trace_id,
        root_span_id=parent_span_id,
    )
    surface = _surface(state)
    record["attributes"].update(attrs_to_apply)
    if isinstance(current_trace, dict) and current_trace.get("prompt_id"):
        record["attributes"].setdefault("prompt.id", str(current_trace["prompt_id"]))
    ccr_session_id = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or "").strip()
    if ccr_session_id:
        record["attributes"].setdefault("ccr.session.id", ccr_session_id)
    if clean_tp:
        record["attributes"].setdefault("claude_code.traceparent", clean_tp)
        tracestate = (os.environ.get("TRACESTATE") or "").strip()
        if tracestate:
            record["attributes"].setdefault("claude_code.tracestate", tracestate)
    if isinstance(tool_input, dict) and "judged_text" in tool_input:
        record["attributes"]["input.value"] = tracer_mod._redact_secrets(tool_input)
    record["attributes"]["service.name"] = "aops-verdict-hooks"
    record["attributes"]["aops.surface"] = surface
    if resolved_agent_id:
        record["attributes"]["hearsay.recipient_agent_id"] = resolved_agent_id
    if parent_session_id and not record["attributes"].get("hearsay.parent_session_id"):
        record["attributes"]["hearsay.parent_session_id"] = str(parent_session_id)

    username = os.environ.get("USER") or os.environ.get("USERNAME") or None
    export_kwargs: dict[str, Any] = {
        "config": config,
        "session_id": phoenix_session_id,
        "username": username,
        "span_records": [record],
        "service_name": "aops-verdict-hooks",
        "surface": surface,
    }
    if resolved_agent_id:
        export_kwargs["agent_id"] = resolved_agent_id
    if parent_session_id:
        export_kwargs["parent_session_id"] = parent_session_id
    try:
        exported = tracer_mod._build_and_export_spans(**export_kwargs)
    except Exception as exc:
        err_msg = (
            f"ERROR: Hearsay verdict cannot be recorded: OpenTelemetry export failed ({exc!r}). "
            "Gate remains armed."
        )
        print(err_msg, file=sys.stderr)
        raise RuntimeError(f"hearsay_verdict: OTel span export failed: {exc!r}") from exc
    if exported is not True:
        err_msg = (
            "ERROR: Hearsay verdict cannot be recorded: OpenTelemetry span export was not acknowledged. "
            "Gate remains armed."
        )
        print(err_msg, file=sys.stderr)
        raise RuntimeError("hearsay_verdict: OTel span export failed")


def emit_verdict_span(
    tracer_mod: Any,
    session_id: str,
    report_id: str,
    verdict: str,
    reason: str,
    verification_id: str = "",
    title: str | None = None,
    config: dict[str, Any] | None = None,
    attributes: dict[str, Any] | None = None,
    agent_id: str | None = None,
) -> bool:
    """Ship one TOOL span for this verdict via claude_code_tracer's pipeline.

    Returns True when the OTLP exporter reported SUCCESS for the span; raises
    RuntimeError when tracing is unconfigured or the export was not acknowledged.
    """
    tool_input: dict[str, Any] = {"report_id": report_id, "verdict": verdict, "reason": reason}
    if title:
        tool_input["title"] = title
    if attributes and "hearsay.judged_text" in attributes:
        tool_input["judged_text"] = attributes["hearsay.judged_text"]
    tool_response: dict[str, Any] = {"status": "recorded"}
    if verification_id:
        tool_response["verification_id"] = verification_id

    attrs: dict[str, Any] = {
        "hearsay.report_id": report_id,
        "hearsay.verdict": verdict,
        "hearsay.reason_text": tracer_mod._truncate(reason),
    }
    if verification_id:
        attrs["hearsay.verification_id"] = verification_id
    if title:
        attrs["hearsay.title"] = title
    attrs.update(attributes or {})

    _export_tool_span(
        tracer_mod,
        session_id,
        "hearsay_verdict",
        tool_input,
        tool_response,
        attrs,
        config,
        agent_id=agent_id,
    )
    return True


def emit_override_span(
    tracer_mod: Any,
    session_id: str,
    report_id: str,
    tool: str,
    event: str,
    variable: str,
    override_count: int,
) -> bool:
    """Ship one ``hearsay_override`` span; raises like ``emit_verdict_span``."""
    attrs = {
        "hearsay.report_id": report_id,
        "hearsay.override_var": variable,
        "hearsay.override_tool": tool,
        "hearsay.override_event": event,
        "hearsay.override_count": override_count,
    }
    _export_tool_span(
        tracer_mod,
        session_id,
        "hearsay_override",
        {"report_id": report_id, "tool": tool, "event": event, "variable": variable},
        {"status": "passed"},
        attrs,
        None,
    )
    return True


def emit_hearsay_span(
    tracer_mod: Any,
    session_id: str,
    report_id: str,
    event: str,
    judged_ref: str | None = None,
    attributes: dict[str, Any] | None = None,
    config: dict[str, Any] | None = None,
    agent_id: str | None = None,
) -> bool:
    """Ship one TOOL span for this hearsay check via claude_code_tracer's pipeline."""
    attrs: dict[str, Any] = {
        "hearsay.report_id": report_id,
        "hearsay.event": event,
        "hearsay.status": "armed",
    }
    if judged_ref:
        attrs["hearsay.judged_ref"] = judged_ref
    if attributes:
        attrs.update(attributes)

    _export_tool_span(
        tracer_mod,
        session_id,
        "hearsay_check",
        {"report_id": report_id, "event": event},
        {"status": "armed"},
        attrs,
        config,
        agent_id=agent_id,
    )
    return True


def _judged_matches_stored(jf_text: str, stored_text: str) -> bool:
    if _normalized_body_hash(jf_text) == _normalized_body_hash(stored_text):
        return True
    # Also accept unwrapped inner text if stored_text carries an outer XML envelope
    stripped = re.sub(
        r"^\s*<(?:cross-session-message|teammate-message|task-notification|subagent-handback|agent-message|coordinator-relay|relay)\b[^>]*>(.*?)</(?:cross-session-message|teammate-message|task-notification|subagent-handback|agent-message|coordinator-relay|relay)>\s*$",
        r"\1",
        stored_text,
        flags=re.DOTALL,
    )
    if stripped != stored_text and _normalized_body_hash(jf_text) == _normalized_body_hash(
        stripped
    ):
        return True
    return False


_REASON_FILE_CLOCK_SLACK_SECONDS = 2.0


def _refuse_stale_reason_file(reason_file: str | Path, cid: str, judged_entry: Any) -> None:
    """Refuse a reason file last written before the report it is offered for arrived."""
    if not isinstance(judged_entry, dict) or not judged_entry.get("armed_at"):
        return
    try:
        armed_at = datetime.fromisoformat(str(judged_entry["armed_at"])).timestamp()
    except ValueError:
        return
    written_at = Path(reason_file).stat().st_mtime
    if written_at + _REASON_FILE_CLOCK_SLACK_SECONDS < armed_at:
        raise ValueError(
            f"--reason-file {str(reason_file)!r} was last written before {cid!r} arrived, so it"
            " holds the reason for an earlier report; nothing was recorded. Write this report's"
            " reason to the file (or pass --reason) and run the command again."
        )


def record_verdict(
    session_id: str = "",
    report_id: str = "",
    verdict: str = "",
    reason: str = "",
    title: str | None = None,
    tracer_mod: Any | None = None,
    machine: bool = False,
    judged_file: str | Path | None = None,
    judged_text: str | None = None,
    agent_id: str | None = None,
    reason_file: str | Path | None = None,
) -> dict[str, Any]:
    """Validate, emit the span, and disarm the hearsay gate."""
    cid = (report_id or "").strip()
    if not cid:
        raise ValueError("a verdict needs a report id; got none")

    token = (verdict or "").strip().upper()
    if token not in VERDICTS:
        raise ValueError(f"verdict must be one of {', '.join(VERDICTS)}; got {verdict!r}")
    reason = (reason or "").strip()
    if not reason:
        raise ValueError("a verdict needs a reason; got none")

    target_agent = _canonical_agent_id(session_id, agent_id)
    armed = is_armed(session_id, agent_id=target_agent)
    is_task_report = is_task_id(cid)
    state = get_state(session_id, agent_id=target_agent)
    judged_map = state.get("judged") or {}
    disarmed_map = state.get("disarmed_reports") or {}
    expected_id = state.get("report_id")
    valid_ids = state.get("report_ids") or ([expected_id] if expected_id else [])

    # Check if this report belongs to a DIFFERENT active agent slot in this session
    foreign_owner = find_armed_owner(session_id, cid, exclude_agent=target_agent)
    if foreign_owner is not None and cid not in valid_ids:
        caller_label = target_agent or "main"
        raise ValueError(
            f"report {cid!r} is armed for agent {foreign_owner!r}, not {caller_label!r}"
        )

    is_active_in_slot = armed and (cid == expected_id or cid in valid_ids)
    if not is_active_in_slot:
        if not is_task_report and cid in disarmed_map:
            prev_verdict = (disarmed_map.get(cid) or {}).get("verdict") or "recorded"
            raise ValueError(
                f"report {cid!r} is already disarmed in gate state (last verdict: {prev_verdict}); not armed"
            )
        if not armed:
            if not is_task_report and (judged_file is None or is_gate_minted_id(cid)):
                raise ValueError(
                    f"no hearsay gate is currently armed for session {session_id!r}"
                    + (f" (agent {target_agent!r})" if target_agent else "")
                )
        else:
            if not is_task_report and (judged_file is None or is_gate_minted_id(cid)):
                raise ValueError(
                    f"unknown or mismatched report id {cid!r}; gate is armed for {expected_id!r}"
                )

    if is_active_in_slot and reason_file is not None:
        _refuse_stale_reason_file(reason_file, cid, judged_map.get(cid))

    if judged_file is not None:
        jf_path = Path(judged_file)
        if not jf_path.is_file():
            raise FileNotFoundError(f"judged file not found: {judged_file!r}")
        jf_text = jf_path.read_text(encoding="utf-8")
        if is_active_in_slot and cid in judged_map:
            stored_text, _ = get_judged(session_id, cid, agent_id=target_agent)
            if stored_text is not None and not _judged_matches_stored(jf_text, stored_text):
                raise ValueError(
                    f"--judged-file content mismatch: {str(judged_file)!r} does not match the report that armed {cid!r}"
                )
        judged_text = jf_text
        judged_ref = str(judged_file)
    elif judged_text is None:
        judged_text, judged_ref = get_judged(session_id, cid, agent_id=target_agent)
        if is_task_report and not judged_ref:
            judged_ref = cid
    else:
        judged_ref = cid if is_task_report else ""

    attributes: dict[str, Any] = {
        "hearsay.judged_ref": judged_ref or "",
        "hearsay.judged_text_sha256": (
            hashlib.sha256(judged_text.encode("utf-8")).hexdigest()
            if judged_text is not None
            else ""
        ),
    }
    if judged_text is not None:
        attributes["hearsay.judged_text"] = judged_text
    if is_active_in_slot:
        if state.get("armed_at"):
            attributes["hearsay.armed_at"] = str(state["armed_at"])
        judged_entry = judged_map.get(cid) or {}
        event = judged_entry.get("armed_via") or state.get("event")
        if event:
            attributes["hearsay.event"] = str(event)
        if state.get("parent_session_id"):
            attributes["hearsay.parent_session_id"] = str(state["parent_session_id"])
        entry_armed_at = judged_entry.get("armed_at")
        if entry_armed_at:
            attributes["hearsay.judged_entry_armed_at"] = str(entry_armed_at)
    if machine:
        attributes["hearsay.machine"] = True

    clean_title = (title or "").strip() or None
    verification_id = mint_verification_id(cid, token, reason, title=clean_title)

    if tracer_mod is None:
        tracer_mod = _import_claude_code_tracer()

    untraced_path: Path | None = None
    try:
        emit_verdict_span(
            tracer_mod,
            session_id,
            cid,
            token,
            reason,
            verification_id=verification_id,
            title=clean_title,
            attributes=attributes,
            agent_id=target_agent or None,
        )
    except TracingUnconfigured:
        # No endpoint exists, so retrying cannot help and holding the gate would
        # leave the checker unable to speak. Record durably, flag loudly, disarm.
        try:
            untraced_path = _append_untraced_ledger(
                {
                    "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    "session_id": session_id,
                    "agent_id": target_agent or "",
                    "report_id": cid,
                    "verdict": token,
                    "reason": reason,
                    "title": clean_title or "",
                    "verification_id": verification_id,
                    "judged_ref": judged_ref or "",
                    "judged_text_sha256": attributes["hearsay.judged_text_sha256"],
                    "untraced": True,
                }
            )
        except OSError as exc:
            print(
                f"ERROR: Hearsay verdict cannot be recorded: tracing unconfigured and the local ledger is unwritable ({exc!r}). Gate remains armed.",
                file=sys.stderr,
            )
            raise RuntimeError(f"hearsay_verdict: untraced ledger write failed: {exc!r}") from exc
        print(
            "WARNING: Hearsay verdict recorded UNTRACED: OpenTelemetry tracing is unconfigured "
            f"(no endpoint). Verdict saved to {untraced_path}; gate disarmed. "
            "Say in your report that this check is unlogged.",
            file=sys.stderr,
        )

    disarm(
        session_id,
        cid,
        token,
        reason,
        verification_id=verification_id,
        title=clean_title,
        machine=bool(attributes.get("hearsay.machine")),
        agent_id=target_agent,
    )

    result: dict[str, Any] = {
        "ok": True,
        "verification_id": verification_id,
        "report_id": cid,
        "verdict": token,
        "reason": reason,
        "span_emitted": untraced_path is None,
        "untraced": untraced_path is not None,
        "disarmed": True,
        "machine": bool(attributes.get("hearsay.machine")),
    }
    if untraced_path is not None:
        result["untraced_ledger"] = str(untraced_path)
    if clean_title:
        result["title"] = clean_title
    return result


def _read_reason(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def resolve_session_id(session_arg: str = "", report_id: str = "", agent_id: str = "") -> str:
    """Resolve active session ID from CLI arg, environment, or on-disk session state."""
    if session_arg and session_arg.strip():
        return session_arg.strip()

    for var in (
        "AOPS_SESSION_ID",
        "CLAUDE_SESSION_ID",
        "SESSION_ID",
        "ANTIGRAVITY_SESSION_ID",
        "GEMINI_SESSION_ID",
    ):
        val = os.environ.get(var, "").strip()
        if val:
            return val

    claude_env = os.environ.get("CLAUDE_ENV_FILE")
    if claude_env and Path(claude_env).is_file():
        try:
            content = Path(claude_env).read_text(encoding="utf-8")
            for line in content.splitlines():
                if "AOPS_SESSION_ID=" in line:
                    match = re.search(r'AOPS_SESSION_ID=["\']?([^"\'\s]+)', line)
                    if match:
                        return match.group(1).strip()
        except OSError:
            pass

    state_dir = _state_dir()
    if state_dir.is_dir() and report_id:
        canon_agent = _canonical_agent_id("", agent_id)
        if canon_agent:
            suffix = f".agent-{_safe_token(canon_agent, 'agent')}.json"
            state_files = [p for p in state_dir.glob(f"*{suffix}") if p.is_file()]
        else:
            # Strict scoping: omitted --agent checks ONLY root slot files (never .agent-* or .parents.json)
            state_files = [
                p
                for p in state_dir.glob("*.json")
                if p.is_file() and not p.name.endswith(".parents.json") and ".agent-" not in p.name
            ]
        for sfile in state_files:
            data = json.loads(sfile.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError(f"corrupt gate state in {sfile}: expected JSON object")
            cid = data.get("report_id")
            cids = data.get("report_ids") or []
            judged = data.get("judged") or {}
            last_verdict = data.get("last_verdict") or {}
            if (
                report_id == cid
                or report_id in cids
                or report_id in judged
                or report_id == last_verdict.get("report_id")
            ):
                explicit_sid = str(data.get("session_id") or "").strip()
                if explicit_sid:
                    return explicit_sid
                stem = sfile.stem
                if ".agent-" in stem:
                    return stem.split(".agent-", 1)[0]
                return stem

    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="hearsay_verdict.py",
        description="Record a hearsay verdict and disarm the hearsay gate.",
    )
    # Support both direct flags and optional 'verdict' subcommand
    if argv and argv[0] == "verdict":
        argv = argv[1:]

    parser.add_argument(
        "--report",
        dest="report",
        required=True,
        help="Report id the gate printed when it armed.",
    )
    parser.add_argument(
        "--verdict",
        type=str.upper,
        choices=VERDICTS,
        help="PASS, AMENDED, REVISE or FAIL.",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Optional short title for the verification.",
    )
    parser.add_argument(
        "--judged-file",
        dest="judged_file",
        default=None,
        help="Read the judged report or text from this file.",
    )
    reason = parser.add_mutually_exclusive_group()
    reason.add_argument("--reason", help="The checker's reason, inline.")
    reason.add_argument(
        "--reason-file",
        help="Read the reason from this file, or from stdin when '-'.",
    )
    parser.add_argument(
        "--session",
        default=os.environ.get("AOPS_SESSION_ID", ""),
        help="Session id. Defaults to $AOPS_SESSION_ID.",
    )
    parser.add_argument(
        "--agent",
        "--recipient",
        dest="agent_id",
        default="",
        help="Recipient agent_id owning the armed gate slot (empty for root coordinator).",
    )

    args = parser.parse_args(argv)

    session_id = resolve_session_id(args.session, args.report, args.agent_id)
    if not session_id:
        print(
            "hearsay_verdict: no session id ($AOPS_SESSION_ID unset, --session not given, and no session state available)",
            file=sys.stderr,
        )
        return 1

    if not args.verdict:
        print(
            "hearsay_verdict: error: the following arguments are required: --verdict",
            file=sys.stderr,
        )
        return 2

    if not args.reason and not args.reason_file:
        print(
            "hearsay_verdict: error: one of --reason or --reason-file is required",
            file=sys.stderr,
        )
        return 2

    try:
        text = args.reason if args.reason is not None else _read_reason(args.reason_file)
        result = record_verdict(
            session_id=session_id,
            report_id=args.report,
            verdict=args.verdict,
            reason=text,
            title=args.title,
            judged_file=args.judged_file,
            agent_id=args.agent_id or None,
            reason_file=(
                args.reason_file if args.reason_file and args.reason_file != "-" else None
            ),
        )
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        print(f"hearsay_verdict: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
