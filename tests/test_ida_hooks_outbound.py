"""Behaviour tests for standalone ``ida-hooks`` outbound claim checks and ``dispatch.py`` agy Stop/subagent fixes.

Necessity bar (ADR 0026): Each test guards a silent, out-of-band, or irreversible
failure in deterministic hook code -- an unchecked message reaching an external
channel, an agy Stop infinite loop / silent protojson fail-open, or a subagent
conversation firing root Stop.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
LIB_HOOKS = REPO_ROOT / "lib" / "hooks"
IDA_HOOKS = REPO_ROOT / "plugins" / "ida-hooks" / "hooks"


def _load_modules() -> tuple[Any, Any]:
    if str(LIB_HOOKS) not in sys.path:
        sys.path.insert(0, str(LIB_HOOKS))
    import dispatch  # type: ignore[import-not-found]

    spec = importlib.util.spec_from_file_location("ida_hooks_handlers", IDA_HOOKS / "handlers.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return dispatch, mod


class _MockHearsay:
    """Loopback stub for POST /adjudicate."""

    def __init__(self, responses: list[tuple[int, dict[str, Any]]]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []
        parent = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length).decode("utf-8") if length else "{}"
                parent.calls.append(
                    {"path": self.path, "headers": self.headers, "body": json.loads(body)}
                )
                status, payload = (
                    parent.responses.pop(0)
                    if parent.responses
                    else (200, {"clean": True, "incomplete": False, "ref_id": "hearsay-deadbeef"})
                )
                encoded = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

        self._server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> str:
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return str(path)


def test_dispatch_agy_stop_contract_and_subagent_isolation(tmp_path: Path) -> None:
    dispatch, _ = _load_modules()

    # 1. agy continuationActive stops re-entry without dropping terminal exits from is_continuation
    assert dispatch.is_continuation("Stop", {"continuationActive": True}) is True
    assert (
        dispatch.is_continuation(
            "Stop", {"continuationActive": False, "terminationReason": "ERROR"}
        )
        is False
    )

    # 2. agy Stop renders {"decision": "continue"} on NO_TOOL_CALL, {} on terminal errors or ADVISE
    blk = dispatch.block("Fix unsupported claim")
    assert dispatch.render("agy", "Stop", blk, raw={"terminationReason": "NO_TOOL_CALL"}) == {
        "decision": "continue",
        "reason": "Fix unsupported claim",
    }
    assert dispatch.render("agy", "Stop", blk, raw={"terminationReason": "USER_CANCELED"}) == {}
    assert dispatch.render("agy", "Stop", blk, raw={"terminationReason": "ERROR"}) == {}
    assert (
        dispatch.render(
            "agy", "Stop", dispatch.warn("advisory"), raw={"terminationReason": "NO_TOOL_CALL"}
        )
        == {}
    )

    # 3. _is_subagent_conversation distinguishes live agy subagent Stop from root USER_INPUT and system wakes
    sub_tx = _write_jsonl(
        tmp_path / "sub.jsonl",
        [
            {
                "step_index": 0,
                "source": "SYSTEM_SDK",
                "type": "SYSTEM_MESSAGE",
                "content": "The following system message was injected by a SessionStart hook:",
            },
            {
                "step_index": 1,
                "source": "SYSTEM",
                "type": "SYSTEM_MESSAGE",
                "content": "[Message] timestamp=2026-12-28T00:00:00Z sender=parent-uuid content=Do work",
            },
            {"step_index": 2, "source": "MODEL", "type": "PLANNER_RESPONSE", "response": "Done"},
        ],
    )
    root_tx = _write_jsonl(
        tmp_path / "root.jsonl",
        [
            {
                "step_index": 0,
                "source": "USER_EXPLICIT",
                "type": "USER_INPUT",
                "content": "<USER_REQUEST>Hello</USER_REQUEST>",
            },
            {"step_index": 1, "source": "MODEL", "type": "PLANNER_RESPONSE", "response": "Hi"},
        ],
    )
    sys_tx = _write_jsonl(
        tmp_path / "sys.jsonl",
        [
            {
                "step_index": 0,
                "source": "SYSTEM",
                "type": "SYSTEM_MESSAGE",
                "content": "[Message] sender=system content=Timer fired",
            },
        ],
    )
    assert (
        dispatch._is_subagent_conversation(
            dispatch.HookContext(client="agy", event="Stop", transcript_path=sub_tx)
        )
        is True
    )
    assert (
        dispatch._is_subagent_conversation(
            dispatch.HookContext(client="agy", event="Stop", transcript_path=root_tx)
        )
        is False
    )
    assert (
        dispatch._is_subagent_conversation(
            dispatch.HookContext(client="agy", event="Stop", transcript_path=sys_tx)
        )
        is False
    )


def test_session_start_warns_when_hearsay_url_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    dispatch, handlers = _load_modules()
    monkeypatch.delenv("HEARSAY_URL", raising=False)
    res = handlers.session_start_handler(
        dispatch.HookContext(client="claude", event="SessionStart")
    )
    assert res is not None and res.kind is dispatch.Kind.ADVISE and "HEARSAY_URL" in res.inject_text

    monkeypatch.setenv("HEARSAY_URL", "http://127.0.0.1:8787")
    assert (
        handlers.session_start_handler(dispatch.HookContext(client="claude", event="SessionStart"))
        is None
    )


def test_pre_tool_use_checks_outbound_tools_caps_denials_and_handles_outages(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dispatch, handlers = _load_modules()
    monkeypatch.setattr(handlers, "_cap_state_dir", lambda: tmp_path / "caps")
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Uncited claim",
                },
            ),
            (200, {"clean": True, "incomplete": False, "ref_id": "hearsay-00112233"}),
            (200, {"clean": True, "incomplete": False, "ref_id": "hearsay-11223344"}),
            (200, {"clean": True, "incomplete": False, "ref_id": "hearsay-55667788"}),
            (500, {"error": "boom"}),
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # 1. send_rich_message strips <tg-thinking> and <tg-button-row>, keeps <details>, refuses once on objections
        ctx1 = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            session_id="s1",
            agent_id="tg-1",
            prompt_id="p1",
            tool="mcp__plugin_ida-telegram_telegram__send_rich_message",
            tool_input={
                "markdown": "<tg-thinking>internal</tg-thinking>Answer<details><summary>Src</summary>Proof</details><tg-button-row>btn</tg-button-row>"
            },
        )
        res1 = handlers.pre_tool_use_handler(ctx1)
        assert res1 is not None and res1.kind is dispatch.Kind.REFUSE
        sent_claims = stub.calls[0]["body"]["claims"]
        assert "internal" not in sent_claims and "btn" not in sent_claims and "Proof" in sent_claims

        # 2. The resend after a refusal goes through (never loops)
        assert handlers.pre_tool_use_handler(ctx1) is None

        # 3. agy call_mcp_tool unwrapping + clean pass on new turn
        agy_tx = _write_jsonl(
            tmp_path / "agy.jsonl",
            [
                {
                    "step_index": 5,
                    "type": "USER_INPUT",
                    "content": "<USER_REQUEST>Post update</USER_REQUEST>",
                }
            ],
        )
        ctx_agy = dispatch.HookContext(
            client="agy",
            event="PreToolUse",
            session_id="s-agy",
            transcript_path=agy_tx,
            tool="call_mcp_tool",
            tool_input={
                "ToolName": '"mcp__hearthbot__post_message"',
                "Arguments": json.dumps({"text": "Clean update"}),
            },
        )
        assert handlers.pre_tool_use_handler(ctx_agy) is None
        assert stub.calls[2]["body"]["claims"] == "Clean update"

        # 3b. Structured blocks extract table headers, 2D rows, and cells while dropping thinking blocks
        ctx_blocks = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            session_id="s1",
            prompt_id="p1b",
            tool="mcp__plugin_ida-telegram_telegram__send_rich_message",
            tool_input={
                "blocks": [
                    {"type": "thinking", "text": "hidden thought"},
                    {
                        "type": "table",
                        "headers": ["Metric", "Value"],
                        "rows": [["Precision", "99%"]],
                    },
                    {"type": "row", "cells": ["CellClaim"]},
                ]
            },
        )
        assert handlers.pre_tool_use_handler(ctx_blocks) is None
        block_claims = stub.calls[3]["body"]["claims"]
        assert "hidden thought" not in block_claims
        assert all(tok in block_claims for tok in ("Metric", "Precision", "99%", "CellClaim"))

        # 4. Non-prose tools and inter-agent tools never hit /adjudicate
        before = len(stub.calls)
        for tool_name, tool_input in (
            ("mcp__plugin_ida-telegram_telegram__react", {"reaction": "👍"}),
            ("mcp__plugin_ida-telegram_telegram__send_photo", {"photo": "/tmp/a.png"}),
            ("mcp__plugin_ida-telegram_telegram__send_widget", {"html": "<div>ui</div>"}),
            ("SendMessage", {"message": "hello subagent"}),
        ):
            ctx_skip = dispatch.HookContext(
                client="claude", event="PreToolUse", tool=tool_name, tool_input=tool_input
            )
            assert handlers.pre_tool_use_handler(ctx_skip) is None
        assert len(stub.calls) == before

        # 5. Checker HTTP 500 outage allows delivery with advisory warning (zero deadlock)
        ctx_outage = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            session_id="s1",
            prompt_id="p2",
            tool="mcp__plugin_ida-telegram_telegram__send_poll",
            tool_input={"question": "Ship?", "options": ["Yes", "No"]},
        )
        res_out = handlers.pre_tool_use_handler(ctx_outage)
        assert (
            res_out is not None
            and res_out.kind is dispatch.Kind.ADVISE
            and "unavailable" in res_out.inject_text
        )
    finally:
        stub.close()


def test_stop_filters_subagents_async_waits_and_succeeded_channel_sends(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dispatch, handlers = _load_modules()
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Unsupported",
                },
            ),
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Unsupported",
                },
            ),
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Unconfirmed send",
                },
            ),
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # 1. Claude async wait turn (Agent(run_in_background=True) + running background_tasks) is skipped
        async_tx = _write_jsonl(
            tmp_path / "claude-async.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Check repo"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "t1",
                                "name": "Agent",
                                "input": {"run_in_background": True},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {"type": "tool_result", "tool_use_id": "t1", "is_error": False}
                        ],
                    },
                },
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Waiting."}],
                    },
                },
            ],
        )
        ctx_wait = dispatch.HookContext(
            client="claude",
            event="Stop",
            transcript_path=async_tx,
            raw={
                "last_assistant_message": "Waiting.",
                "background_tasks": [{"id": "a1", "status": "running"}],
            },
        )
        assert handlers.stop_handler(ctx_wait) is None
        assert len(stub.calls) == 0

        # 2. Claude turn with a SUCCEEDED outbound channel send skips Stop, whereas a FAILED send still checks Stop
        sent_ok_tx = _write_jsonl(
            tmp_path / "claude-sent-ok.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Post to Duet"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "t2",
                                "name": "mcp__hearthbot__post_message",
                                "input": {"text": "Done"},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {"type": "tool_result", "tool_use_id": "t2", "is_error": False}
                        ],
                    },
                },
            ],
        )
        assert (
            handlers.stop_handler(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=sent_ok_tx,
                    raw={"last_assistant_message": "Posted."},
                )
            )
            is None
        )

        sent_fail_tx = _write_jsonl(
            tmp_path / "claude-sent-fail.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Post to Duet"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "t3",
                                "name": "mcp__hearthbot__post_message",
                                "input": {"text": "Bad"},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "tool_use_id": "t3", "is_error": True}],
                    },
                },
            ],
        )
        res_fail = handlers.stop_handler(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                transcript_path=sent_fail_tx,
                raw={"last_assistant_message": "Fallback claim."},
            )
        )
        assert res_fail is not None and res_fail.kind is dispatch.Kind.BLOCK

        # 3. agy root Stop with unrelated running background task (no async handoff in THIS turn) still blocks
        agy_root_tx = _write_jsonl(
            tmp_path / "agy-root.jsonl",
            [
                {
                    "step_index": 0,
                    "source": "USER_EXPLICIT",
                    "type": "USER_INPUT",
                    "content": "<USER_REQUEST>Answer me</USER_REQUEST>",
                },
                {
                    "step_index": 1,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "response": "Unsupported direct answer",
                },
            ],
        )
        res_agy = handlers.stop_handler(
            dispatch.HookContext(
                client="agy",
                event="Stop",
                transcript_path=agy_root_tx,
                raw={"terminationReason": "NO_TOOL_CALL", "fullyIdle": False},
            )
        )
        assert res_agy is not None and res_agy.kind is dispatch.Kind.BLOCK
        assert dispatch.render(
            "agy", "Stop", res_agy, raw={"terminationReason": "NO_TOOL_CALL"}
        ) == {
            "decision": "continue",
            "reason": res_agy.inject_text,
        }

        # 4. agy outbound call without a following GENERIC result step fails closed (does not skip Stop)
        agy_unconfirmed_tx = _write_jsonl(
            tmp_path / "agy-unconfirmed.jsonl",
            [
                {
                    "step_index": 0,
                    "source": "USER_EXPLICIT",
                    "type": "USER_INPUT",
                    "content": "<USER_REQUEST>Send update</USER_REQUEST>",
                },
                {
                    "step_index": 1,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "response": "Fallback prose claim",
                    "tool_calls": [
                        {
                            "name": "call_mcp_tool",
                            "args": {
                                "ToolName": '"mcp__hearthbot__post_message"',
                                "Arguments": '{"text": "Update"}',
                            },
                        }
                    ],
                },
            ],
        )
        res_unconfirmed = handlers.stop_handler(
            dispatch.HookContext(
                client="agy",
                event="Stop",
                transcript_path=agy_unconfirmed_tx,
                raw={"terminationReason": "NO_TOOL_CALL"},
            )
        )
        assert res_unconfirmed is not None and res_unconfirmed.kind is dispatch.Kind.BLOCK
    finally:
        stub.close()


def test_final_reply_is_checked_after_a_progress_note_was_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """One refusal used to switch the check off for the rest of the turn, final reply included."""
    dispatch, handlers = _load_modules()
    monkeypatch.setattr(handlers, "_cap_state_dir", lambda: tmp_path / "caps")
    objection = {
        "clean": False,
        "incomplete": False,
        "argdown": "// logic objections\n[Gap]: No source",
    }
    clean = {"clean": True, "incomplete": False}
    server = _MockHearsay([(200, r) for r in (objection, objection, objection, clean, objection)])
    monkeypatch.setenv("HEARSAY_URL", server.url)

    def send(text: str):
        return handlers.pre_tool_use_handler(
            dispatch.HookContext(
                client="claude",
                event="PreToolUse",
                session_id="s1",
                prompt_id="p1",
                tool="mcp__hearthbot__post_message",
                tool_input={"text": text},
            )
        )

    try:
        assert send("Progress note").kind is dispatch.Kind.REFUSE
        delivered = send("Progress note, still unsourced")
        assert delivered.kind is dispatch.Kind.ADVISE and "No source" in delivered.inject_text
        assert send("Final reply").kind is dispatch.Kind.REFUSE
        assert send("Corrected final reply") is None
        monkeypatch.setattr(handlers, "_record_denial", lambda ctx: False)
        assert send("Refusal that cannot be saved").kind is dispatch.Kind.ADVISE
    finally:
        server.close()
    assert len(server.calls) == 5


def test_refusal_names_the_unsourced_figure_even_when_the_restatement_is_long(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A cut-off refusal is silent: the agent resends the figure and the resend goes out unchecked."""
    dispatch, handlers = _load_modules()
    monkeypatch.setattr(handlers, "_cap_state_dir", lambda: tmp_path / "caps")
    restated = "[Plate spacing]: The plates sit on the extrusion.\n" * 80
    gap = "[Unsupported: wheel width]: No source is given for the wheel being 36 mm wide."
    server = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "ref_id": "hearsay-0000aaaa",
                    "argdown": f"{restated}\n// restate gaps\n{gap}",
                },
            )
        ]
    )
    monkeypatch.setenv("HEARSAY_URL", server.url)
    try:
        ctx = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            tool="mcp__hearthbot__request_decision",
            tool_input={
                "question": "Order the clevis plates?",
                "options": [{"label": "Order", "consequence": "The wheel is 36 mm wide."}],
                "reason": "The gap is 40 mm.",
            },
            session_id="s1",
            prompt_id="p1",
        )
        result = handlers.pre_tool_use_handler(ctx)
    finally:
        server.close()

    assert result is not None and result.kind is dispatch.Kind.REFUSE
    assert gap in result.inject_text
    sent = server.calls[0]
    assert "36 mm wide" in sent["body"]["claims"] and "gap is 40 mm" in sent["body"]["claims"]
    assert not sent["headers"]["User-Agent"].startswith("Python-urllib")
