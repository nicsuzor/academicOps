# tracing_agy

OpenTelemetry / OpenInference session tracing for Antigravity (`agy`).

Ships directly in native Antigravity plugin format with zero build processing (`plugin.json`, `hooks.json`, `hooks/agy_tracer.py`, `hooks/otel_core.py`, and `hooks/token_extractor.py`).

## Hooks

| Event | Handler | Behaviour |
| :- | :- | :- |
| `SessionStart` | `hooks/agy_tracer.py SessionStart` | Reports missing `GENAI_ENGINE_TRACE_ENDPOINT` / `GENAI_ENGINE_TRACE_PROTOCOL` (warning or deny when `AOPS_TELEMETRY_FAILURE_MODE=block`). |
| `PreInvocation` | `hooks/agy_tracer.py PreInvocation` | Opens per-turn trace state and flushes deferred tool spans. |
| `PreToolUse` | `hooks/agy_tracer.py PreToolUse` | Records tool start timing and transcript `GENERIC` ordinal. |
| `PostToolUse` | `hooks/agy_tracer.py PostToolUse` | Emits or defers `TOOL`/`AGENT` span and surfaces export errors once per session. |
| `Stop` | `hooks/agy_tracer.py Stop` | Flushes deferred tool spans, extracts `LLM` spans + Gemini token/model telemetry, and exports the turn `CHAIN`/`AGENT` span. |

## Environment variables

- `GENAI_ENGINE_TRACE_ENDPOINT`: Full OTLP traces URL (required for tracing).
- `GENAI_ENGINE_TRACE_PROTOCOL`: `http/protobuf` or `grpc` (required for tracing).
- `CF_ACCESS_CLIENT_ID` / `CF_ACCESS_CLIENT_SECRET`: Cloudflare Access service-token headers (attached only when both are set).
- `ANTIGRAVITY_APP_DATA_DIR`: Override path for Antigravity conversation SQLite databases (`conversations/<session_id>.db`) used by `token_extractor.py`.
- `AOPS_TRACER_STATE_DIR`: Directory for per-session tracer state files.
- `AOPS_TELEMETRY_FAILURE_MODE`: Set to `block` to deny on missing tracing config or export errors; defaults to `warn`.
- `OTEL_SERVICE_NAME`, `OTEL_SPAN_ATTRIBUTE_VALUE_LENGTH_LIMIT`, `PHOENIX_PROJECT_NAME`, `AOPS_AGENT_NAME`, `AOPS_TASK_ID`, `AOPS_SESSIONS`.
