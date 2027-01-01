"""Behaviour tests for standalone plugins/tracing_agy/hooks/agy_tracer.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult

REPO_ROOT = Path(__file__).resolve().parent.parent
TRACING_AGY_HOOKS = REPO_ROOT / "plugins" / "tracing_agy" / "hooks"

if str(TRACING_AGY_HOOKS) not in sys.path:
    sys.path.insert(0, str(TRACING_AGY_HOOKS))

import agy_tracer  # type: ignore[import-not-found]
import otel_core  # type: ignore[import-not-found]


class _CollectingExporter(SpanExporter):
    def __init__(self) -> None:
        self.spans = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        pass


def test_agy_tracer_turn_lifecycle_emits_chain_tool_and_llm_spans(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "claude_code_tracer", None)  # type: ignore[arg-type]
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "http://collector.invalid:4318/v1/traces")
    monkeypatch.setenv("GENAI_ENGINE_TRACE_PROTOCOL", "http/protobuf")

    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "step_index": 0,
                        "type": "USER_INPUT",
                        "content": "<USER_REQUEST>Read notes</USER_REQUEST>",
                    }
                ),
                json.dumps(
                    {
                        "step_index": 1,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "model": "gemini-2.5-pro",
                        "content": "",
                        "tool_calls": [{"name": "read_file", "args": {"Path": "/tmp/a.md"}}],
                        "input_tokens": 50,
                        "output_tokens": 12,
                    }
                ),
                json.dumps(
                    {
                        "step_index": 2,
                        "type": "GENERIC",
                        "status": "DONE",
                        "content": "note body",
                    }
                ),
                json.dumps(
                    {
                        "step_index": 3,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "model": "gemini-2.5-pro",
                        "content": "Done reading.",
                        "input_tokens": 70,
                        "output_tokens": 8,
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    exporter = _CollectingExporter()
    config = otel_core.discover_config({"conversationId": "agy-sess-1"})
    assert config is not None

    with patch.object(otel_core, "_create_exporter", return_value=exporter):
        agy_tracer.handle_pre_invocation(
            {
                "conversationId": "agy-sess-1",
                "invocationNum": 0,
                "transcriptPath": str(transcript),
            },
            config,
        )
        agy_tracer.handle_pre_tool(
            {
                "conversationId": "agy-sess-1",
                "transcriptPath": str(transcript),
                "toolCall": {"name": "read_file", "args": {"Path": "/tmp/a.md"}},
            },
            config,
        )
        agy_tracer.handle_post_tool(
            {
                "conversationId": "agy-sess-1",
                "transcriptPath": str(transcript),
                "toolCall": {"name": "read_file", "args": {"Path": "/tmp/a.md"}},
            },
            config,
        )
        agy_tracer.handle_stop(
            {
                "conversationId": "agy-sess-1",
                "transcriptPath": str(transcript),
                "last_assistant_message": "Done reading.",
            },
            config,
        )

    names = [sp.name for sp in exporter.spans]
    assert "agy-turn" in names
    assert "read_file" in names
    assert names.count("LLM") == 2
    llm_totals = [
        sp.attributes["llm.token_count.total"] for sp in exporter.spans if sp.name == "LLM"
    ]
    assert llm_totals == [62, 78]
