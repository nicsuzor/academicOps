# Enable Collector-Routed, Full-Text Correlated Claude Code Native OTel Tracing

## Context and Problem Statement

How should the framework enable full-text, collector-routed native Claude Code OpenTelemetry tracing and correlate sessions, turns,
tool calls, subagents, verdicts, and MCP calls end-to-end across local host, container, and CI surfaces? Claude Code ignores OTel opt-in
keys in repo `.claude/settings.json` (requiring host/container managed settings or workflow env injection), strips `OTEL_*` from hook and
Bash subprocesses, and requires dynamic HTTP headers via `otelHeadersHelper` to authenticate with Access-protected collectors without
static secrets on disk. Without coordination, native `claude_code.llm_request` spans also double-count cost against hook-synthesized
`LLM` spans while leaving hooks, verdicts, `hydrate`, and subprocesses disconnected from the native trace tree.

## Considered Options

1. **Change nothing (hook tracer alone without native Claude Code OTel)** -- Keeps the Python hook tracer without first-party telemetry,
   missing live `claude_code.llm_request` spans, native OTLP log events (`user_prompt`, `assistant_response`, `tool_decision`, `tool_result`,
   `api_request_body`, `api_response_body`, `mcp_server_connection`), native outbound HTTP MCP `traceparent` propagation, and Bash
   subprocess `TRACEPARENT`.
2. **Clarify docs only or cut the Python hook tracer completely** -- Docs-only leaves CI unauthenticated against Access-protected collectors,
   hooks and verdicts disconnected from native traces, and `LLM` costs double-counted; cutting the hook tracer loses `agy` parity, hook
   gate/verdict/`hydrate` spans, `SubagentStart`/`SubagentStop` attribution, and turn `output.value` on trace-only backends when detailed
   beta tracing is off.
3. **Enable collector-routed full-text native Claude Code OTel (`http/protobuf` + `otelHeadersHelper`) paired with correlated, deduplicated hook and verdict spans** --
   Set `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`, `OTEL_{TRACES,LOGS,METRICS}_EXPORTER=otlp`,
   `OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf`, `OTEL_LOG_{USER_PROMPTS,ASSISTANT_RESPONSES,TOOL_DETAILS,TOOL_CONTENT,RAW_API_BODIES,MANAGED_SETTINGS}=1`,
   `CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH=524288`, `OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT=524288`, `CLAUDE_CODE_PROPAGATE_TRACEPARENT=1`,
   `OTEL_RESOURCE_INCLUDE_HOST=1`, and `OTEL_METRICS_INCLUDE_*=true` routed to the OTel collector (`https://otel-collector.example.com`) via
   a stdlib `otelHeadersHelper` (`lib/hooks/otel_headers_helper.py` emitting `CF-Access-Client-Id`, `CF-Access-Client-Secret`, and
   `openinference-project-name` from runtime env without static `OTEL_EXPORTER_OTLP_HEADERS`). Forward the full variable set in CI
   (`scripts/ci_otel_hooks.py`, `.github/workflows/claude.yml`, `.github/workflows/issue-sweep.yml`) and `scripts/macos-launchd/launchd-env.sh`,
   normalize HTTP `/v1/traces` paths for generic `OTEL_EXPORTER_OTLP_ENDPOINT`, drop `.envrc`'s `OTEL_SERVICE_NAME` override, correlate
   hook/verdict/`hydrate` spans via `TRACEPARENT`, `session.id`, `ccr.session.id`, `prompt.id`, `tool_use_id`/`gen_ai.tool.call.id`,
   `agent_id`, and `mcp_server.{name,source}`/`mcp_tool.name`, record `SubagentStart`, and suppress duplicate hook-synthesized `LLM` spans
   when native Claude Code span tracing is active.

## Decision Outcome

Chosen option: **Option 3**, because it satisfies `specs/VISION.md` ("Simple wins", "Subtract before adding", "Agents judge; mechanisms deliver",
"Current state only") and `specs/observability/observability.md`'s single-emitter and correlation invariants by combining first-party Claude
Code telemetry with the cross-surface hook/verdict layer rather than duplicating `LLM` spans or dropping non-Claude parity.

- **Delivery & leakage check (`instruction or feature`)**: Capture, header injection, and correlation run out-of-band in managed settings
  helpers and hook processes with zero agent prompt bloat. Access credentials stay in runtime env or `0700` helper scripts (never in
  `settings.json`), and payloads stay secret-scrubbed and routed strictly through the OTel collector rather than directly to the trace store.

## Consequences

- Good, because native LLM spans, full-text prompts/responses/tool payloads, outbound MCP `traceparent` headers, and hook/verdict/`hydrate`/`SubagentStart`
  spans join into one correlated trace tree without double-counting cost.
- Good, because Access authentication and project routing work dynamically across local, container, and CI surfaces via `otelHeadersHelper`
  without static secrets on disk.
- Good, because generic `OTEL_EXPORTER_OTLP_ENDPOINT` path normalization and `.envrc` cleanup remove exporter drift while keeping `agy` parity.
- Bad, because host/container managed settings must still be provisioned outside repo `.claude/settings.json` for Claude Code to honor
  `otelHeadersHelper` and telemetry opt-in locally, and `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA` + 512 KiB limits increase collector/storage
  volume and depend on Claude Code upstream beta behavior.
