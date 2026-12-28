"""Out-of-band secret redaction and parallel subagent span timing for claude_code_tracer."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import claude_code_tracer as cct
import pytest
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

CONFIG = {"endpoint": "http://collector.invalid:4318", "project_name": "test"}
SESSION = "sess-session-events"
SECRET = "ghp_supersecretvalue123456"


class _CollectingExporter(SpanExporter):
    def __init__(self) -> None:
        self.spans = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass

    def named(self, name: str) -> list:
        return [s for s in self.spans if s.name == name]


@pytest.fixture
def tracer_env(tmp_path, monkeypatch):
    monkeypatch.setattr(cct, "STATE_DIR", tmp_path / "tracer")
    monkeypatch.setenv("HOME", str(tmp_path))
    for var in (
        "AOPS_SESSION_ID",
        "CLAUDE_PROJECT_DIR",
        "CLAUDE_CODE_REMOTE",
        "TRACEPARENT",
        "TRACESTATE",
        "CLAUDE_CODE_ENABLE_TELEMETRY",
        "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA",
        "ENABLE_ENHANCED_TELEMETRY_BETA",
        "ENABLE_BETA_TRACING_DETAILED",
        "BETA_TRACING_ENDPOINT",
        "OTEL_TRACES_EXPORTER",
        "AOPS_HOOK_EMIT_LLM_SPANS",
        "CLAUDE_CODE_REMOTE_SESSION_ID",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "GENAI_ENGINE_TRACE_PROTOCOL",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "OTEL_EXPORTER_OTLP_PROTOCOL",
        "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
    ):
        monkeypatch.delenv(var, raising=False)
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("", encoding="utf-8")
    return transcript


@pytest.fixture
def exporter():
    exp = _CollectingExporter()
    with patch.object(cct, "_create_exporter", return_value=exp):
        yield exp


def _hook(handler, transcript: Path, **payload) -> None:
    handler({"session_id": SESSION, "transcript_path": str(transcript), **payload}, CONFIG)


def test_exported_tool_span_is_redacted(tracer_env, exporter, monkeypatch):
    """Through the real PreToolUse/PostToolUse hooks, secrets do not reach exported tool spans."""
    monkeypatch.setenv("GH_TOKEN", SECRET)
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="go")
    tin = {"command": f"echo {SECRET}"}
    _hook(cct.handle_pre_tool, tracer_env, tool_name="Bash", tool_input=tin, tool_use_id="t1")
    _hook(
        cct.handle_post_tool,
        tracer_env,
        tool_name="Bash",
        tool_input=tin,
        tool_use_id="t1",
        tool_response={"stdout": SECRET},
    )
    (span,) = exporter.named("Bash")
    assert SECRET not in span.attributes["input.value"]
    assert SECRET not in span.attributes["output.value"]


def test_turn_root_redacts_prompt_and_stop_output(tracer_env, exporter, monkeypatch):
    """The turn root CHAIN span redacts prompt and stop output, including across preview limits."""
    monkeypatch.setenv("GH_TOKEN", SECRET)
    prompt = "x" * 490 + SECRET
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt=prompt)
    _hook(cct.handle_stop, tracer_env, last_assistant_message=f"done with {SECRET}")
    (span,) = exporter.named("claude-code-turn")
    assert SECRET not in span.attributes["input.value"]
    assert SECRET[:10] not in span.attributes["input.value"]
    assert SECRET not in span.attributes["output.value"]
    assert "<REDACTED_SECRET>" in span.attributes["output.value"]


@pytest.mark.parametrize("flags", ["00", "01"])
def test_cloud_sessions_launched_together_keep_separate_traces(
    tracer_env, exporter, monkeypatch, flags
):
    """Cloud sessions given one platform TRACEPARENT get their own traces and keep their model calls."""
    platform_tid = "11112222333344445555666677778888"
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")

    for sid, span in (("thread-a", "aaaabbbbccccdddd"), ("thread-b", "bbbbccccddddeeee")):
        monkeypatch.setenv("TRACEPARENT", f"00-{platform_tid}-{span}-{flags}")
        assert cct._native_claude_span_tracing_active() is False
        common = {"session_id": sid, "transcript_path": str(tracer_env)}
        cct.handle_user_prompt_submit({**common, "prompt": "go"}, CONFIG)
        cct.handle_stop({**common, "last_assistant_message": "done"}, CONFIG)

    roots = exporter.named("claude-code-turn")
    assert len(roots) == 2
    assert all(r.parent is None for r in roots)
    assert len({r.context.trace_id for r in roots} | {int(platform_tid, 16)}) == 3


def test_cloud_session_with_native_spans_joins_its_own_trace(monkeypatch):
    """In the cloud TRACEPARENT is the session's own once Claude Code exports native spans."""
    tid = "11112222333344445555666677778888"
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    monkeypatch.setenv("CLAUDE_CODE_ENABLE_TELEMETRY", "1")
    monkeypatch.setenv("CLAUDE_CODE_ENHANCED_TELEMETRY_BETA", "1")
    monkeypatch.setenv("TRACEPARENT", f"00-{tid}-aaaabbbbccccdddd-01")
    assert cct._env_trace_context()[0] == tid


def test_subagent_and_parallel_tool_durations_survive_main_thread_stop(
    tracer_env, exporter, monkeypatch
):
    """Overlapping subagent calls to the same tool across a main-thread Stop keep their real start_time."""
    clock = [1_700_000_000_000_000_000]
    monkeypatch.setattr(cct.time, "time_ns", lambda: clock[0])

    def at(sec: int) -> int:
        clock[0] = 1_700_000_000_000_000_000 + sec * 1_000_000_000
        return clock[0]

    at(0)
    _hook(cct.handle_user_prompt_submit, tracer_env, prompt="start twin")
    _hook(cct.handle_subagent_start, tracer_env, agent_id="sub-1", agent_type="ida:ida")

    shared_input = {"claims": "same"}
    t1_start = at(100)
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_use_id="toolu_1",
    )
    t2_start = at(102)
    _hook(
        cct.handle_pre_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_use_id="toolu_2",
    )

    at(105)
    _hook(cct.handle_stop, tracer_env, last_assistant_message="Dispatched.")

    t2_end = at(118)
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_response={"ok": 2},
        tool_use_id="toolu_2",
    )
    t1_end = at(123)
    _hook(
        cct.handle_post_tool,
        tracer_env,
        agent_id="sub-1",
        agent_type="ida:ida",
        tool_name="mcp__pkb__hearsay_verify_claims",
        tool_input=shared_input,
        tool_response={"ok": 1},
        tool_use_id="toolu_1",
    )

    by_id = {
        s.attributes["tool.call_id"]: (s.start_time, s.end_time)
        for s in exporter.named("mcp__pkb__hearsay_verify_claims")
    }
    assert by_id == {"toolu_1": (t1_start, t1_end), "toolu_2": (t2_start, t2_end)}
