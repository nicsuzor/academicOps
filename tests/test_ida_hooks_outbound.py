"""Behaviour tests for ``ida`` outbound claim checks and agy Stop/subagent isolation."""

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
IDA_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"


def _load_modules() -> tuple[Any, Any, Any]:
    if str(IDA_HOOKS) not in sys.path:
        sys.path.insert(0, str(IDA_HOOKS))

    def load(name: str, filename: str) -> Any:
        spec = importlib.util.spec_from_file_location(name, IDA_HOOKS / filename)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    common = load("ida_common_test", "_common.py")
    session_start = load("ida_session_start_test", "session_start.py")
    hearsay_gate = load("ida_hearsay_gate_test", "hearsay_gate.py")
    return common, session_start, hearsay_gate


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


def test_agy_stop_contract_and_subagent_isolation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    common, _, hearsay_gate = _load_modules()
    stub = _MockHearsay(
        [
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Fix unsupported claim",
                },
            )
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)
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

        # 1. agy continuationActive stops re-entry
        assert (
            hearsay_gate.handle_stop(
                {
                    "continuationActive": True,
                    "terminationReason": "NO_TOOL_CALL",
                    "transcript_path": root_tx,
                },
                "agy",
            )
            is None
        )
        # 2. Non-NO_TOOL_CALL exits emit nothing
        assert (
            hearsay_gate.handle_stop(
                {
                    "continuationActive": False,
                    "terminationReason": "USER_CANCELED",
                    "transcript_path": root_tx,
                },
                "agy",
            )
            is None
        )
        assert (
            hearsay_gate.handle_stop(
                {
                    "continuationActive": False,
                    "terminationReason": "ERROR",
                    "transcript_path": root_tx,
                },
                "agy",
            )
            is None
        )
        assert len(stub.calls) == 0

        # 3. Normal NO_TOOL_CALL emits {"decision": "continue", "reason": ...}
        res = hearsay_gate.handle_stop(
            {"terminationReason": "NO_TOOL_CALL", "transcript_path": root_tx},
            "agy",
        )
        assert res is not None and res["decision"] == "continue"
        assert "Fix unsupported claim" in res["reason"]

        # 4. is_agy_subagent distinguishes subagent Stop from root USER_INPUT and system wakes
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
                {
                    "step_index": 2,
                    "source": "MODEL",
                    "type": "PLANNER_RESPONSE",
                    "response": "Done",
                },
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
        assert common.is_agy_subagent({"transcript_path": sub_tx}) is True
        assert common.is_agy_subagent({"transcript_path": root_tx}) is False
        assert common.is_agy_subagent({"transcript_path": sys_tx}) is False
    finally:
        stub.close()


def test_session_start_warns_when_hearsay_url_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    _, session_start, _ = _load_modules()
    monkeypatch.delenv("HEARSAY_URL", raising=False)
    res = session_start.build_session_start({}, "claude")
    assert res is not None
    assert (
        "ida: HEARSAY_URL is unset; outbound claim checks are inactive."
        in res["hookSpecificOutput"]["additionalContext"]
    )
    assert "ida: HEARSAY_URL is unset; outbound claim checks are inactive." in res["systemMessage"]

    monkeypatch.setenv("HEARSAY_URL", "http://127.0.0.1:8787")
    res_set = session_start.build_session_start({}, "claude")
    assert res_set is not None
    assert "HEARSAY_URL" not in res_set["hookSpecificOutput"]["additionalContext"]
    assert "HEARSAY_URL" not in res_set["systemMessage"]


def test_adjudicate_cf_access_headers_require_both_vars(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, hearsay_gate = _load_modules()
    monkeypatch.setattr(hearsay_gate, "_cap_state_dir", lambda: tmp_path / "caps")
    stub = _MockHearsay(
        [(200, {"clean": True, "incomplete": False, "ref_id": "hearsay-a1b2c3d4"})] * 4
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)
        raw = {
            "session_id": "s-cf",
            "prompt_id": "p-cf",
            "tool_name": "mcp__hearthbot__post_message",
            "tool_input": {"text": "Status update"},
        }

        assert hearsay_gate.handle_pre_tool_use(raw, "claude") is None
        monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "id-only")
        assert hearsay_gate.handle_pre_tool_use(raw, "claude") is None
        monkeypatch.delenv("CF_ACCESS_CLIENT_ID", raising=False)
        monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "sec-only")
        assert hearsay_gate.handle_pre_tool_use(raw, "claude") is None
        monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "cid-1")
        monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "csec-1")
        assert hearsay_gate.handle_pre_tool_use(raw, "claude") is None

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
    _, _, hearsay_gate = _load_modules()
    monkeypatch.setattr(hearsay_gate, "_cap_state_dir", lambda: tmp_path / "caps")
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

        raw1 = {
            "session_id": "s1",
            "agent_id": "tg-1",
            "prompt_id": "p1",
            "tool_name": "mcp__plugin_ida-telegram_telegram__send_rich_message",
            "tool_input": {
                "markdown": "<tg-thinking>internal</tg-thinking>Answer<details><summary>Src</summary>Proof</details><tg-button-row>btn</tg-button-row>"
            },
        }
        res1 = hearsay_gate.handle_pre_tool_use(raw1, "claude")
        assert res1 is not None
        assert res1["hookSpecificOutput"]["permissionDecision"] == "deny"
        sent_claims = stub.calls[0]["body"]["claims"]
        assert "internal" not in sent_claims and "btn" not in sent_claims and "Proof" in sent_claims

        # 2. Second attempt in same turn is capped (never loops)
        assert hearsay_gate.handle_pre_tool_use(raw1, "claude") is None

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
        raw_agy = {
            "conversationId": "s-agy",
            "transcript_path": agy_tx,
            "tool_name": "call_mcp_tool",
            "tool_input": {
                "ToolName": '"mcp__hearthbot__post_message"',
                "Arguments": json.dumps({"text": "Clean update"}),
            },
        }
        assert hearsay_gate.handle_pre_tool_use(raw_agy, "agy") is None
        assert stub.calls[1]["body"]["claims"] == "Clean update"

        # 3b. Structured blocks extract table headers, 2D rows, and cells while dropping thinking blocks
        raw_blocks = {
            "session_id": "s1",
            "prompt_id": "p1b",
            "tool_name": "mcp__plugin_ida-telegram_telegram__send_rich_message",
            "tool_input": {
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
        }
        assert hearsay_gate.handle_pre_tool_use(raw_blocks, "claude") is None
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
            assert (
                hearsay_gate.handle_pre_tool_use(
                    {"tool_name": tool_name, "tool_input": tool_input}, "claude"
                )
                is None
            )
        assert len(stub.calls) == before

        # 5. Checker HTTP 500 outage allows delivery with advisory warning (zero deadlock)
        raw_outage = {
            "session_id": "s1",
            "prompt_id": "p2",
            "tool_name": "mcp__plugin_ida-telegram_telegram__send_poll",
            "tool_input": {"question": "Ship?", "options": ["Yes", "No"]},
        }
        res_out = hearsay_gate.handle_pre_tool_use(raw_outage, "claude")
        assert res_out is not None
        assert "permissionDecision" not in res_out["hookSpecificOutput"]
        assert "unavailable" in res_out["hookSpecificOutput"]["additionalContext"]
    finally:
        stub.close()


def test_stop_filters_succeeded_channel_sends_and_checks_unverified_turns(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, hearsay_gate = _load_modules()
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
            hearsay_gate.handle_stop(
                {"transcript_path": sent_ok_tx, "last_assistant_message": "Posted."},
                "claude",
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
        res_fail = hearsay_gate.handle_stop(
            {"transcript_path": sent_fail_tx, "last_assistant_message": "Fallback claim."},
            "claude",
        )
        assert res_fail is not None and res_fail["decision"] == "block"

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
        res_agy = hearsay_gate.handle_stop(
            {
                "transcript_path": agy_root_tx,
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": False,
            },
            "agy",
        )
        assert res_agy is not None and res_agy["decision"] == "continue"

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
        res_unconfirmed = hearsay_gate.handle_stop(
            {"transcript_path": agy_unconfirmed_tx, "terminationReason": "NO_TOOL_CALL"},
            "agy",
        )
        assert res_unconfirmed is not None and res_unconfirmed["decision"] == "continue"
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
    _, _, hearsay_gate = _load_modules()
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

        tx1 = _claude_verify_tx(
            tmp_path / "c-json.jsonl",
            all_four,
            [{"type": "text", "text": clean_json}],
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx1, "last_assistant_message": "Verified."}, "claude"
            )
            is None
        )

        tx2 = _claude_verify_tx(
            tmp_path / "c-text.jsonl",
            all_four,
            clean_text,
            tool_name="mcp__portal__hearsay_verify_claims",
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx2, "last_assistant_message": "Verified."}, "claude"
            )
            is None
        )

        tx3 = _agy_verify_tx(tmp_path / "a-json.jsonl", all_four, clean_json)
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx3, "terminationReason": "NO_TOOL_CALL"}, "agy"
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
    _, _, hearsay_gate = _load_modules()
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
        res = hearsay_gate.handle_stop(
            {"transcript_path": tx, "last_assistant_message": "Unverified reply."}, "claude"
        )
        assert res is not None and res["decision"] == "block"
        assert len(stub.calls) == 1
    finally:
        stub.close()


def test_stop_fast_path_fails_closed_on_agy_error_and_trailing_tool(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, hearsay_gate = _load_modules()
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
        res_err = hearsay_gate.handle_stop(
            {"transcript_path": tx_err, "terminationReason": "NO_TOOL_CALL"}, "agy"
        )
        assert res_err is not None and res_err["decision"] == "continue"

        tx_trail = _agy_verify_tx(
            tmp_path / "agy-trail.jsonl",
            all_four,
            clean_json,
            trailing_tool=("read_file", {"Path": "/tmp/x"}),
        )
        res_trail = hearsay_gate.handle_stop(
            {"transcript_path": tx_trail, "terminationReason": "NO_TOOL_CALL"}, "agy"
        )
        assert res_trail is not None and res_trail["decision"] == "continue"
        assert len(stub.calls) == 2
    finally:
        stub.close()


def test_refusal_names_the_unsourced_figure_even_when_the_restatement_is_long(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A cut-off refusal is silent: the agent resends the figure and the one-refusal cap lets it out."""
    _, _, hearsay_gate = _load_modules()
    monkeypatch.setattr(hearsay_gate, "_cap_state_dir", lambda: tmp_path / "caps")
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
        raw = {
            "tool_name": "mcp__hearthbot__request_decision",
            "tool_input": {
                "question": "Order the clevis plates?",
                "options": [{"label": "Order", "consequence": "The wheel is 36 mm wide."}],
                "reason": "The gap is 40 mm.",
            },
            "session_id": "s1",
            "prompt_id": "p1",
        }
        result = hearsay_gate.handle_pre_tool_use(raw, "claude")
    finally:
        server.close()

    assert result is not None
    assert result["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert gap in result["hookSpecificOutput"]["permissionDecisionReason"]
    sent = server.calls[0]
    assert "36 mm wide" in sent["body"]["claims"] and "gap is 40 mm" in sent["body"]["claims"]
    assert not sent["headers"]["User-Agent"].startswith("Python-urllib")


def test_stop_skips_tag_only_prose_and_forwards_async_handoff_prose(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, hearsay_gate = _load_modules()
    stub = _MockHearsay(
        [
            (200, {"clean": True, "incomplete": False, "ref_id": "hearsay-deadbeef"}),
            (
                200,
                {
                    "clean": False,
                    "incomplete": False,
                    "argdown": "// logic objections\n[Gap]: Unsupported claim on handoff turn",
                },
            ),
        ]
    )
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # 1. Tag-only prose skipped on both Claude and agy without calling /adjudicate
        tx_plain = _write_jsonl(
            tmp_path / "c-plain.jsonl",
            [{"type": "user", "message": {"role": "user", "content": "Hello"}}],
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx_plain, "last_assistant_message": "<br>"},
                "claude",
            )
            is None
        )
        agy_tag_tx = _write_jsonl(
            tmp_path / "a-tag.jsonl",
            [
                {
                    "step_index": 0,
                    "source": "USER_EXPLICIT",
                    "type": "USER_INPUT",
                    "content": "<USER_REQUEST>Hello</USER_REQUEST>",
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
            hearsay_gate.handle_stop(
                {"transcript_path": agy_tag_tx, "terminationReason": "NO_TOOL_CALL"},
                "agy",
            )
            is None
        )
        assert len(stub.calls) == 0

        # 2. Async Agent launch with non-empty prose forwards to /adjudicate (clean -> allow)
        tx_async_agent = _write_jsonl(
            tmp_path / "c-async-agent.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Investigate"}},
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
            ],
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx_async_agent, "last_assistant_message": "Waiting on twin."},
                "claude",
            )
            is None
        )
        assert len(stub.calls) == 1

        # 3. SendMessage handoff with non-empty prose forwards to /adjudicate (reject -> block)
        tx_sendmsg = _write_jsonl(
            tmp_path / "c-sendmsg.jsonl",
            [
                {"type": "user", "message": {"role": "user", "content": "Notify"}},
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "t2",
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
                        "content": [
                            {"type": "tool_result", "tool_use_id": "t2", "is_error": False}
                        ],
                    },
                },
            ],
        )
        res_block = hearsay_gate.handle_stop(
            {"transcript_path": tx_sendmsg, "last_assistant_message": "Waiting on twin."},
            "claude",
        )
        assert res_block is not None and res_block["decision"] == "block"
        assert len(stub.calls) == 2
    finally:
        stub.close()


def test_claude_stop_skips_channel_originated_console_echoes_only(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, _, hearsay_gate = _load_modules()
    reject = (
        200,
        {
            "clean": False,
            "incomplete": False,
            "argdown": "// logic objections\n[Gap]: Unsupported",
        },
    )
    stub = _MockHearsay([reject, reject])
    try:
        monkeypatch.setenv("HEARSAY_URL", stub.url)

        # 1. <channel ...> -> <task-notification> -> skips Stop
        tx_ch_task = _write_jsonl(
            tmp_path / "ch-task.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": '<channel source="telegram">Check build</channel>',
                    },
                },
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "On it."}],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<task-notification>Worker finished</task-notification>",
                    },
                },
            ],
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx_ch_task, "last_assistant_message": "Console echo."},
                "claude",
            )
            is None
        )

        # 2. <channel ...> -> direct console prompt -> <task-notification> -> runs Stop
        tx_ch_console = _write_jsonl(
            tmp_path / "ch-console.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": '<channel source="telegram">Check build</channel>',
                    },
                },
                {
                    "type": "user",
                    "message": {"role": "user", "content": "Now explain the error here."},
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<task-notification>Worker finished</task-notification>",
                    },
                },
            ],
        )
        res_console = hearsay_gate.handle_stop(
            {"transcript_path": tx_ch_console, "last_assistant_message": "Console reply."},
            "claude",
        )
        assert res_console is not None and res_console["decision"] == "block"

        # 3. <channel ...> -> <scheduled-task> -> does NOT inherit channel skip, runs Stop
        tx_ch_sched = _write_jsonl(
            tmp_path / "ch-sched.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": '<channel source="telegram">Hi</channel>',
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<scheduled-task>Run nightly check</scheduled-task>",
                    },
                },
            ],
        )
        res_sched = hearsay_gate.handle_stop(
            {"transcript_path": tx_ch_sched, "last_assistant_message": "Scheduled report."},
            "claude",
        )
        assert res_sched is not None and res_sched["decision"] == "block"

        # 4. User entry with [<system-reminder>, <channel ...>] -> <task-notification> -> skips Stop
        tx_rem_ch = _write_jsonl(
            tmp_path / "ch-reminder.jsonl",
            [
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "<system-reminder>Hook note</system-reminder>",
                            },
                            {"type": "text", "text": '<channel source="telegram">Ping</channel>'},
                        ],
                    },
                },
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": "<task-notification>Done</task-notification>",
                    },
                },
            ],
        )
        assert (
            hearsay_gate.handle_stop(
                {"transcript_path": tx_rem_ch, "last_assistant_message": "Console echo."},
                "claude",
            )
            is None
        )
        assert len(stub.calls) == 2
    finally:
        stub.close()
