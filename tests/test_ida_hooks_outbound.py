"""Behaviour tests for ``ida`` outbound claim checks and ``dispatch.py`` agy Stop/subagent fixes.

Necessity bar (ADR 0026): Each test guards a silent, out-of-band, or irreversible
failure in deterministic hook code -- an unchecked message reaching an external
channel, an agy Stop infinite loop / silent protojson fail-open, a subagent
conversation firing root Stop, or a faulty verify_claims fast-path skip.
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
IDA_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"


def _load_modules() -> tuple[Any, Any]:
    if str(LIB_HOOKS) not in sys.path:
        sys.path.insert(0, str(LIB_HOOKS))
    import dispatch  # type: ignore[import-not-found]

    spec = importlib.util.spec_from_file_location(
        "ida_handlers_outbound", IDA_HOOKS / "handlers.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return dispatch, mod


@pytest.fixture(autouse=True)
def _clean_outbound_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ("HEARSAY_URL", "CF_ACCESS_CLIENT_ID", "CF_ACCESS_CLIENT_SECRET"):
        monkeypatch.delenv(var, raising=False)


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
    res = handlers.session_start(dispatch.HookContext(client="claude", event="SessionStart"))
    assert res is not None and res.kind is dispatch.Kind.ADVISE
    assert "ida: HEARSAY_URL is unset; outbound claim checks are inactive." in res.inject_text
    assert "ida: HEARSAY_URL is unset; outbound claim checks are inactive." in (res.user_text or "")

    monkeypatch.setenv("HEARSAY_URL", "http://127.0.0.1:8787")
    res_set = handlers.session_start(dispatch.HookContext(client="claude", event="SessionStart"))
    assert res_set is not None
    assert "HEARSAY_URL" not in res_set.inject_text
    assert "HEARSAY_URL" not in (res_set.user_text or "")


def test_adjudicate_cf_access_headers_require_both_vars(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dispatch, handlers = _load_modules()
    monkeypatch.setattr(handlers, "_cap_state_dir", lambda: tmp_path / "caps")
    stub = _MockHearsay(
        [(200, {"clean": True, "incomplete": False, "ref_id": "hearsay-a1b2c3d4"})] * 4
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)
        ctx = dispatch.HookContext(
            client="claude",
            event="PreToolUse",
            session_id="s-cf",
            prompt_id="p-cf",
            tool="mcp__hearthbot__post_message",
            tool_input={"text": "Status update"},
        )

        # Unset -> omitted
        assert handlers.outbound_pre_tool_use(ctx) is None
        # Only ID set -> omitted
        monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "id-only")
        assert handlers.outbound_pre_tool_use(ctx) is None
        # Only secret set -> omitted
        monkeypatch.delenv("CF_ACCESS_CLIENT_ID", raising=False)
        monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "sec-only")
        assert handlers.outbound_pre_tool_use(ctx) is None
        # Both set -> sent
        monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "cid-1")
        monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "csec-1")
        assert handlers.outbound_pre_tool_use(ctx) is None

        assert len(stub.calls) == 4
        for idx in (0, 1, 2):
            hdrs = {k.lower(): v for k, v in stub.calls[idx]["headers"].items()}
            assert "cf-access-client-id" not in hdrs
            assert "cf-access-client-secret" not in hdrs
            assert hdrs["user-agent"] == "academicOps (ida)"
            assert hdrs["content-type"] == "application/json"

        both_hdrs = {k.lower(): v for k, v in stub.calls[3]["headers"].items()}
        assert both_hdrs["cf-access-client-id"] == "cid-1"
        assert both_hdrs["cf-access-client-secret"] == "csec-1"
        assert both_hdrs["user-agent"] == "academicOps (ida)"
        assert both_hdrs["content-type"] == "application/json"
    finally:
        stub.close()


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
        res1 = handlers.outbound_pre_tool_use(ctx1)
        assert res1 is not None and res1.kind is dispatch.Kind.REFUSE
        sent_claims = stub.calls[0]["body"]["claims"]
        assert "internal" not in sent_claims and "btn" not in sent_claims and "Proof" in sent_claims

        # 2. Second attempt in same turn is capped (never loops)
        assert handlers.outbound_pre_tool_use(ctx1) is None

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
        assert handlers.outbound_pre_tool_use(ctx_agy) is None
        assert stub.calls[1]["body"]["claims"] == "Clean update"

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
        assert handlers.outbound_pre_tool_use(ctx_blocks) is None
        block_claims = stub.calls[2]["body"]["claims"]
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
            assert handlers.outbound_pre_tool_use(ctx_skip) is None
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
        res_out = handlers.outbound_pre_tool_use(ctx_outage)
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
        assert handlers.outbound_stop(ctx_wait) is None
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
            handlers.outbound_stop(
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
        res_fail = handlers.outbound_stop(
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
        res_agy = handlers.outbound_stop(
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
        res_unconfirmed = handlers.outbound_stop(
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


def _claude_verify_tx(
    path: Path,
    modules: list[str],
    result_content: Any,
    *,
    is_error: bool = False,
    tool_name: str = "mcp__hearsay__verify_claims",
    trailing_tool: tuple[str, dict[str, Any]] | None = None,
) -> str:
    rows: list[dict[str, Any]] = [
        {"type": "user", "message": {"role": "user", "content": "Answer"}},
        {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [
                    {
                        "type": "tool_use",
                        "id": "v1",
                        "name": tool_name,
                        "input": {"claims": "Claim", "modules": modules},
                    }
                ],
            },
        },
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "v1",
                        "is_error": is_error,
                        "content": result_content,
                    }
                ],
            },
        },
    ]
    if trailing_tool is not None:
        tname, tinput = trailing_tool
        rows.extend(
            [
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {"type": "tool_use", "id": "t-after", "name": tname, "input": tinput}
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "t-after",
                                "is_error": False,
                                "content": "ok",
                            }
                        ],
                    },
                },
            ]
        )
    rows.append(
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "text", "text": "Reply."}]},
        }
    )
    return _write_jsonl(path, rows)


def _agy_verify_tx(
    path: Path,
    modules: list[str],
    generic_content: Any,
    *,
    generic_status: str = "DONE",
    trailing_tool: tuple[str, dict[str, Any]] | None = None,
) -> str:
    rows: list[dict[str, Any]] = [
        {
            "step_index": 0,
            "source": "USER_EXPLICIT",
            "type": "USER_INPUT",
            "content": "<USER_REQUEST>Answer</USER_REQUEST>",
        },
        {
            "step_index": 1,
            "source": "MODEL",
            "type": "PLANNER_RESPONSE",
            "response": "",
            "tool_calls": [
                {
                    "name": "call_mcp_tool",
                    "args": {
                        "ToolName": '"mcp__hearsay__verify_claims"',
                        "Arguments": json.dumps({"claims": "Claim", "modules": modules}),
                    },
                }
            ],
        },
        {
            "step_index": 2,
            "type": "GENERIC",
            "status": generic_status,
            "content": generic_content,
        },
    ]
    step = 3
    if trailing_tool is not None:
        tname, targs = trailing_tool
        rows.append(
            {
                "step_index": step,
                "source": "MODEL",
                "type": "PLANNER_RESPONSE",
                "response": "",
                "tool_calls": [{"name": tname, "args": targs}],
            }
        )
        rows.append({"step_index": step + 1, "type": "GENERIC", "status": "DONE", "content": "ok"})
        step += 2
    rows.append(
        {
            "step_index": step,
            "source": "MODEL",
            "type": "PLANNER_RESPONSE",
            "response": "Verified reply.",
        }
    )
    return _write_jsonl(path, rows)


def test_stop_fast_path_skips_adjudicate_for_clean_final_four_lens_verify_claims(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dispatch, handlers = _load_modules()
    stub = _MockHearsay([])
    all_four = ["Logic", "hearsay", " axioms ", "summary"]
    clean_json = json.dumps(
        {
            "result": {
                "clean": True,
                "incomplete": False,
                "format_valid": True,
                "ref_id": "hearsay-deadbeef",
                "module_findings": [{"module_id": "logic", "status": "OK"}],
            }
        }
    )
    clean_text = "Verified clean.\nref_id: hearsay-0123abcd\nThe court rejected the motion."
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # Claude JSON result
        tx1 = _claude_verify_tx(
            tmp_path / "c-json.jsonl",
            all_four,
            [{"type": "text", "text": clean_json}],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=tx1,
                    raw={"last_assistant_message": "Verified."},
                )
            )
            is None
        )

        # Claude text result with handle (ordinary prose containing "rejected" does not misfire)
        tx2 = _claude_verify_tx(
            tmp_path / "c-text.jsonl",
            all_four,
            clean_text,
            tool_name="mcp__portal__hearsay_verify_claims",
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=tx2,
                    raw={"last_assistant_message": "Verified."},
                )
            )
            is None
        )

        # agy call_mcp_tool JSON result
        tx3 = _agy_verify_tx(tmp_path / "a-json.jsonl", all_four, clean_json)
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="agy",
                    event="Stop",
                    transcript_path=tx3,
                    raw={"terminationReason": "NO_TOOL_CALL"},
                )
            )
            is None
        )

        assert stub.calls == []
    finally:
        stub.close()


@pytest.mark.parametrize(
    ("case", "modules", "result_content", "is_error", "trailing"),
    [
        (
            "missing-summary-lens",
            ["logic", "hearsay", "axioms"],
            json.dumps({"clean": True, "incomplete": False, "ref_id": "hearsay-deadbeef"}),
            False,
            None,
        ),
        (
            "json-objections",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps(
                {
                    "clean": True,
                    "incomplete": False,
                    "module_findings": [
                        {"module_id": "logic", "objections_argdown": "[Gap]: Unsupported"}
                    ],
                }
            ),
            False,
            None,
        ),
        (
            "json-timeout",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps(
                {
                    "clean": True,
                    "incomplete": False,
                    "module_findings": [{"module_id": "axioms", "status": "TIMEOUT"}],
                }
            ),
            False,
            None,
        ),
        (
            "json-incomplete",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": True}),
            False,
            None,
        ),
        (
            "json-format-invalid",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": False, "format_valid": False}),
            False,
            None,
        ),
        (
            "text-objections-header",
            ["logic", "hearsay", "axioms", "summary"],
            "hearsay-deadbeef\n// logic objections\n[Gap]: Bad",
            False,
            None,
        ),
        (
            "text-restate-gaps",
            ["logic", "hearsay", "axioms", "summary"],
            "hearsay-deadbeef\n// restate gaps\n[Gap]: Missing",
            False,
            None,
        ),
        (
            "text-incomplete",
            ["logic", "hearsay", "axioms", "summary"],
            "hearsay-deadbeef\n[Check-Incomplete: timeout]",
            False,
            None,
        ),
        (
            "text-no-handle",
            ["logic", "hearsay", "axioms", "summary"],
            "All clean, trust me.",
            False,
            None,
        ),
        (
            "text-rejected-status",
            ["logic", "hearsay", "axioms", "summary"],
            "hearsay-deadbeef\nstatus: rejected",
            False,
            None,
        ),
        (
            "tool-error",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": False}),
            True,
            None,
        ),
        (
            "trailing-read",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": False}),
            False,
            ("Read", {"file_path": "/tmp/x"}),
        ),
        (
            "trailing-bash",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": False}),
            False,
            ("Bash", {"command": "echo hi"}),
        ),
        (
            "trailing-pkb-search",
            ["logic", "hearsay", "axioms", "summary"],
            json.dumps({"clean": True, "incomplete": False}),
            False,
            ("mcp__pkb__pkb_search", {"query": "new evidence"}),
        ),
    ],
)
def test_stop_fast_path_fails_closed_on_claude(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    case: str,
    modules: list[str],
    result_content: Any,
    is_error: bool,
    trailing: tuple[str, dict[str, Any]] | None,
) -> None:
    dispatch, handlers = _load_modules()
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Must re-check",
                },
            )
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)
        tx = _claude_verify_tx(
            tmp_path / f"{case}.jsonl",
            modules,
            result_content,
            is_error=is_error,
            trailing_tool=trailing,
        )
        res = handlers.outbound_stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                transcript_path=tx,
                raw={"last_assistant_message": "Unverified reply."},
            )
        )
        assert res is not None and res.kind is dispatch.Kind.BLOCK
        assert len(stub.calls) == 1
    finally:
        stub.close()


def test_stop_fast_path_fails_closed_on_agy_error_and_trailing_tool(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dispatch, handlers = _load_modules()
    all_four = ["logic", "hearsay", "axioms", "summary"]
    clean_json = json.dumps({"clean": True, "incomplete": False, "ref_id": "hearsay-deadbeef"})
    stub = _MockHearsay(
        [
            (
                200,
                {"clean": False, "incomplete": False, "argdown": "// logic objections\n[Gap]: A"},
            ),
            (
                200,
                {"clean": False, "incomplete": False, "argdown": "// logic objections\n[Gap]: B"},
            ),
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        tx_err = _agy_verify_tx(
            tmp_path / "agy-err.jsonl", all_four, clean_json, generic_status="ERROR"
        )
        res_err = handlers.outbound_stop(
            dispatch.HookContext(
                client="agy",
                event="Stop",
                transcript_path=tx_err,
                raw={"terminationReason": "NO_TOOL_CALL"},
            )
        )
        assert res_err is not None and res_err.kind is dispatch.Kind.BLOCK

        tx_trail = _agy_verify_tx(
            tmp_path / "agy-trail.jsonl",
            all_four,
            clean_json,
            trailing_tool=("read_file", {"Path": "/tmp/x"}),
        )
        res_trail = handlers.outbound_stop(
            dispatch.HookContext(
                client="agy",
                event="Stop",
                transcript_path=tx_trail,
                raw={"terminationReason": "NO_TOOL_CALL"},
            )
        )
        assert res_trail is not None and res_trail.kind is dispatch.Kind.BLOCK
        assert len(stub.calls) == 2
    finally:
        stub.close()


def test_refusal_names_the_unsourced_figure_even_when_the_restatement_is_long(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A cut-off refusal is silent: the agent resends the figure and the one-refusal cap lets it out."""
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
        result = handlers.outbound_pre_tool_use(ctx)
    finally:
        server.close()

    assert result is not None and result.kind is dispatch.Kind.REFUSE
    assert gap in result.inject_text
    sent = server.calls[0]
    assert "36 mm wide" in sent["body"]["claims"] and "gap is 40 mm" in sent["body"]["claims"]
    assert not sent["headers"]["User-Agent"].startswith("Python-urllib")


def test_claude_stop_skips_async_launches_without_background_tasks_and_tag_only_prose(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Claude Stop skips isAsync/async_launched Agent results, SendMessage, and tag-only prose."""
    dispatch, handlers = _load_modules()
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Failed handoff fallback",
                },
            ),
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Sync agent answer",
                },
            ),
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # 1. Agent without run_in_background whose tool_result returns isAsync/async_launched
        #    and no background_tasks field in Stop raw payload -> skipped
        async_result_tx = _write_jsonl(
            tmp_path / "claude-async-result.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Check plugin version"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "a1",
                                "name": "Agent",
                                "input": {"description": "Resend revised answer"},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "a1",
                                "is_error": False,
                                "content": json.dumps(
                                    {
                                        "isAsync": True,
                                        "status": "async_launched",
                                        "agentId": "ab6c447cdc0f6c957",
                                    }
                                ),
                            }
                        ],
                    },
                },
            ],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=async_result_tx,
                    raw={"last_assistant_message": "Started the sender again; waiting on it."},
                )
            )
            is None
        )

        # 2. Agent with entry-level toolUseResult carrying status=async_launched -> skipped
        tur_tx = _write_jsonl(
            tmp_path / "claude-async-tur.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Run check"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "id": "a2", "name": "Agent", "input": {}}],
                    },
                },
                {
                    "type": "user",
                    "toolUseResult": {"isAsync": True, "status": "async_launched"},
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "a2",
                                "is_error": False,
                                "content": "Async agent launched.",
                            }
                        ],
                    },
                },
            ],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=tur_tx,
                    raw={"last_assistant_message": "Handed off to helper."},
                )
            )
            is None
        )

        # 3. SendMessage without background_tasks in Stop raw payload -> skipped
        send_tx = _write_jsonl(
            tmp_path / "claude-sendmsg.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Follow up"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "s1",
                                "name": "SendMessage",
                                "input": {"to": "twin", "message": "Check this"},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {"type": "tool_result", "tool_use_id": "s1", "is_error": False}
                        ],
                    },
                },
            ],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=send_tx,
                    raw={"last_assistant_message": "Noted."},
                )
            )
            is None
        )

        # 4. Tag-only prose ("<br>") on Claude and agy -> skipped without calling /adjudicate
        plain_tx = _write_jsonl(
            tmp_path / "claude-plain.jsonl",
            [{"type": "user", "message": {"role": "user", "content": "Hi"}}],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=plain_tx,
                    raw={"last_assistant_message": "<br>"},
                )
            )
            is None
        )
        agy_br_tx = _write_jsonl(
            tmp_path / "agy-br.jsonl",
            [
                {
                    "step_index": 0,
                    "source": "USER_EXPLICIT",
                    "type": "USER_INPUT",
                    "content": "<USER_REQUEST>Hi</USER_REQUEST>",
                },
                {
                    "step_index": 1,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "response": "  <br/> ",
                },
            ],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="agy",
                    event="Stop",
                    transcript_path=agy_br_tx,
                    raw={"terminationReason": "NO_TOOL_CALL"},
                )
            )
            is None
        )
        assert len(stub.calls) == 0

        # 5. Failed SendMessage (is_error=True) still checks Stop
        failed_send_tx = _write_jsonl(
            tmp_path / "claude-sendmsg-fail.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Follow up"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "s2",
                                "name": "SendMessage",
                                "input": {"to": "twin", "message": "Check"},
                            }
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "tool_use_id": "s2", "is_error": True}],
                    },
                },
            ],
        )
        res_failed = handlers.outbound_stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                transcript_path=failed_send_tx,
                raw={"last_assistant_message": "Twin is unreachable."},
            )
        )
        assert res_failed is not None and res_failed.kind is dispatch.Kind.BLOCK

        # 6. Synchronous blocking Agent (no run_in_background, non-async result) still checks Stop
        sync_agent_tx = _write_jsonl(
            tmp_path / "claude-sync-agent.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Answer"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "id": "a3", "name": "Agent", "input": {}}],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "a3",
                                "is_error": False,
                                "content": "Final subagent answer.",
                            }
                        ],
                    },
                },
            ],
        )
        res_sync = handlers.outbound_stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                transcript_path=sync_agent_tx,
                raw={"last_assistant_message": "Unsupported claim from sync agent."},
            )
        )
        assert res_sync is not None and res_sync.kind is dispatch.Kind.BLOCK
        assert len(stub.calls) == 2
    finally:
        stub.close()


def test_claude_stop_skips_channel_originated_console_echoes_only(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Skip console Stop on <channel>-originated turns (including <task-notification> wakes),
    while keeping Stop active once a direct console user prompt follows."""
    dispatch, handlers = _load_modules()
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Console answer unchecked",
                },
            )
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # Turn 1: Telegram <channel> prompt -> Turn 2: <task-notification> from telegram-ida
        tg_tx = _write_jsonl(
            tmp_path / "claude-telegram-echo.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": '<channel source="plugin:ida-telegram:telegram" message_id="3984">on beta 4?</channel>',
                    },
                },
                {
                    "type": "assistant",
                    "message": {"role": "assistant", "content": [{"type": "text", "text": "<br>"}]},
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<task-notification><task-id>ab6c</task-id>Posted message_id 3985</task-notification>",
                    },
                },
            ],
        )
        assert (
            handlers.outbound_stop(
                dispatch.HookContext(
                    client="claude",
                    event="Stop",
                    transcript_path=tg_tx,
                    raw={
                        "last_assistant_message": 'The beta 4 answer is posted on Telegram: {"success":true,"message_id":3985}.'
                    },
                )
            )
            is None
        )
        assert len(stub.calls) == 0

        # Later in the SAME session: direct console user prompt followed by <task-notification>
        mixed_tx = _write_jsonl(
            tmp_path / "claude-mixed-console.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": '<channel source="plugin:ida-telegram:telegram" message_id="3984">on beta 4?</channel>',
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "What branch is academicOps on?",
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<task-notification><task-id>twin1</task-id>Result ready</task-notification>",
                    },
                },
            ],
        )
        res_console = handlers.outbound_stop(
            dispatch.HookContext(
                client="claude",
                event="Stop",
                transcript_path=mixed_tx,
                raw={"last_assistant_message": "It is on v3."},
            )
        )
        assert res_console is not None and res_console.kind is dispatch.Kind.BLOCK
        assert len(stub.calls) == 1
    finally:
        stub.close()
