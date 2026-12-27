"""The Claude Code tracer never emits spans whose parent links form a loop.

Phoenix's span insertion walks a new span's ancestors with a recursive CTE
that has no loop guard, so two spans that name each other as parent stall its
writer. These tests drive the real hook handlers and the real OTel SDK, and
inspect the parent ids of the spans that reach the exporter.
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path
from unittest.mock import patch

import pytest
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import claude_code_tracer as cct

CONFIG = {"endpoint": "http://collector.invalid:4318", "project_name": "test"}
SESSION = "sess-parent-cycles"
BARRIER_TIMEOUT_S = 1.0


class _CollectingExporter(SpanExporter):
    """Records every exported span; optionally holds named spans at a barrier."""

    def __init__(self, hold: set[str] | None = None, parties: int = 2) -> None:
        self.spans: list[ReadableSpan] = []
        self._lock = threading.Lock()
        self._hold = hold or set()
        self._barrier = threading.Barrier(parties)

    def export(self, spans):
        for sp in spans:
            if sp.name in self._hold:
                try:
                    self._barrier.wait(timeout=BARRIER_TIMEOUT_S)
                except threading.BrokenBarrierError:
                    pass
            with self._lock:
                self.spans.append(sp)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass


@pytest.fixture
def tracer_env(tmp_path, monkeypatch):
    monkeypatch.setattr(cct, "STATE_DIR", tmp_path / "tracer")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("AOPS_SESSION_ID", raising=False)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    return tmp_path


def _agent_input(desc: str) -> dict:
    return {"description": desc, "prompt": f"do {desc}", "subagent_type": "general-purpose"}


def _pre(tool_name: str, tool_input: dict) -> None:
    cct.handle_pre_tool(
        {"session_id": SESSION, "tool_name": tool_name, "tool_input": tool_input},
        CONFIG,
    )


def _post(tool_name: str, tool_input: dict) -> None:
    cct.handle_post_tool(
        {
            "session_id": SESSION,
            "tool_name": tool_name,
            "tool_input": tool_input,
            "tool_response": {"status": "ok"},
        },
        CONFIG,
    )


def _run_parallel(*fns) -> None:
    errors: list[BaseException] = []

    def wrap(fn):
        def run():
            try:
                fn()
            except BaseException as e:
                errors.append(e)

        return run

    threads = [threading.Thread(target=wrap(fn)) for fn in fns]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert not errors, errors


def _parent_map(spans: list[ReadableSpan]) -> dict[int, int | None]:
    out: dict[int, int | None] = {}
    for sp in spans:
        assert sp.context is not None
        out[sp.context.span_id] = sp.parent.span_id if sp.parent else None
    return out


def _cycles(parents: dict[int, int | None]) -> list[int]:
    """Span ids whose parent chain (within the exported set) returns to them."""
    looping = []
    for start in parents:
        seen: set[int] = set()
        cur = parents.get(start)
        while cur is not None and cur not in seen:
            if cur == start:
                looping.append(start)
                break
            seen.add(cur)
            cur = parents.get(cur)
    return looping


def test_parallel_agent_calls_completing_together_do_not_parent_each_other(tracer_env):
    """Two background Agent dispatches whose PostToolUse hooks run concurrently."""
    a, b = _agent_input("email sweep A"), _agent_input("email sweep B")
    _pre("Agent", a)
    _pre("Agent", b)

    exporter = _CollectingExporter(hold={"Agent"})
    with patch.object(cct, "_create_exporter", return_value=exporter):
        _run_parallel(lambda: _post("Agent", a), lambda: _post("Agent", b))

    agents = [sp for sp in exporter.spans if sp.name == "Agent"]
    assert len(agents) == 2
    parents = _parent_map(agents)
    agent_ids = set(parents.keys())
    assert _cycles(parents) == [], "Agent spans form a parent cycle"
    assert agent_ids.isdisjoint(parents.values()), "Agent span parented under another Agent span"


def _assistant(msg_id: str, ts: str, block: dict, stop_reason: str | None = None) -> dict:
    return {
        "type": "assistant",
        "timestamp": ts,
        "message": {
            "id": msg_id,
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [block],
            "usage": {"input_tokens": 3, "output_tokens": 20},
            "stop_reason": stop_reason,
        },
    }


def _human(text: str, ts: str) -> dict:
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}}


def _tool_use(tool_use_id: str, name: str, tool_input: dict) -> dict:
    return {"type": "tool_use", "id": tool_use_id, "name": name, "input": tool_input}


def _tool_result(tool_use_id: str, ts: str) -> dict:
    return {
        "type": "user",
        "timestamp": ts,
        "message": {
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": tool_use_id, "content": "ok"}],
        },
    }


def _write(path: Path, entries: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


def _hook(handler, session: str, transcript: Path, **payload) -> None:
    handler({"session_id": session, "transcript_path": str(transcript), **payload}, CONFIG)


def _tool_hooks(session: str, transcript: Path, name: str, tool_input: dict, tuid: str):
    payload = {"tool_name": name, "tool_input": tool_input, "tool_use_id": tuid}
    pre = lambda: _hook(cct.handle_pre_tool, session, transcript, **payload)  # noqa: E731
    post = lambda: _hook(  # noqa: E731
        cct.handle_post_tool, session, transcript, tool_response="done", **payload
    )
    return pre, post


def _start_session(session: str, transcript: Path) -> list[dict]:
    entries = [
        _human("hello", "2026-10-08T00:00:00.000Z"),
        _assistant("msg_0", "2026-10-08T00:00:01.000Z", {"type": "text", "text": "hi"}, "end_turn"),
    ]
    _write(transcript, entries)
    _hook(cct.handle_user_prompt_submit, session, transcript, prompt="dispatch")
    entries.append(_human("dispatch", "2026-10-08T00:00:02.000Z"))
    return entries


def test_concurrent_agent_calls_in_one_response_emit_no_parent_cycle(tracer_env):
    """One response dispatches two Agents; their PostToolUse hooks run together."""
    transcript = tracer_env / "session.jsonl"
    entries = _start_session(SESSION, transcript)
    a, b = _agent_input("sweep A"), _agent_input("sweep B")
    entries += [
        _assistant("msg_1", "2026-10-08T00:00:03.000Z", _tool_use("toolu_A", "Agent", a)),
        _assistant(
            "msg_1", "2026-10-08T00:00:04.000Z", _tool_use("toolu_B", "Agent", b), "tool_use"
        ),
    ]
    _write(transcript, entries)
    pre_a, post_a = _tool_hooks(SESSION, transcript, "Agent", a, "toolu_A")
    pre_b, post_b = _tool_hooks(SESSION, transcript, "Agent", b, "toolu_B")

    exporter = _CollectingExporter(hold={"Agent"})
    with patch.object(cct, "_create_exporter", return_value=exporter):
        _run_parallel(pre_a, pre_b)
        _run_parallel(post_a, post_b)
        entries += [
            _tool_result("toolu_A", "2026-10-08T00:00:05.000Z"),
            _tool_result("toolu_B", "2026-10-08T00:00:05.100Z"),
            _assistant(
                "msg_2", "2026-10-08T00:00:06.000Z", {"type": "text", "text": "ok"}, "end_turn"
            ),
        ]
        _write(transcript, entries)
        _hook(cct.handle_stop, SESSION, transcript)

    assert len([sp for sp in exporter.spans if sp.name == "Agent"]) == 2
    assert _cycles(_parent_map(exporter.spans)) == [], "an exported span is its own ancestor"
