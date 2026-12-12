---
title: Cross-surface observability
status: ready
---

# Cross-surface observability

Every execution surface exports complete, secret-scrubbed OpenTelemetry spans to a single trace store project (`openinference.project.name = "academicOps"`, `project.name = "academicOps"`), joining the **Task Graph**, **Trace Store**, **Container Runtime**, and **Session Log Archive** by explicit correlation keys so any task, session, or verdict can be audited directly without agent processing.

## Correlation keys and span invariants

- **Single emitter and test isolation:** One canonical emitter instruments each surface (no duplicate secondary exporters); `crew` hook tracing defaults to the OTLP collector (`https://otel.suzor.com/v1/traces`, `http/protobuf`) when OTel endpoint env vars are unset (env vars override); automated test runs emit zero spans to the production trace store.
- **Hop-by-hop correlation:**
  - `task.id` joins task composition (`reified_by_session_id`, `reified_by_trace_id`, `workflow_templates` / `aops.workflow.templates`), worker execution (`session.id`, `parent.session_id`, `polecat.exit_code`, container labels `polecat.task_id`/`polecat.session_id`/`polecat.parent_session_id`/`polecat.project`, and archived logs at `<sessions_root>/logs/<date>/<task.id>/`), and verdicts (`verdict.id`, `hearsay.report_id`, `verdict`, `verdict.reason`, `worker.session_id`, `worker.span_id`, `revises.verdict_id`).
  - `session.id` (36-char UUID, mirrored in `service.instance.id`) groups all turns (`CHAIN` root per turn: `claude-code-turn` or `agy-turn`), child `LLM`, `TOOL`, `AGENT`, hook-decision (`aops.hook.event`/`gate`/`decision`), debug (`aops-debug.<event>` via `emit_debug_hook_span` in `lib/hooks/claude_code_tracer.py`, carrying secret-scrubbed JSON in `input.value` without duplicating into `hook.raw_payload`), and verdict spans. Subagents share the root `session.id`, record `parent.session_id`/`parent.span_id`/`agent.id`/`subagent.id`, and tag hand-backs with `handback.subagent_id`.
- **Attribution and cost views:** Every span exposes `service.name`, `aops.surface`, `host.name`, and (when repo-bound) `aops.repo`, `project.dir`, `cwd` (plus `github.*` in CI). `agent.name` is attached only when explicitly reported (client payload, Linux `--agent` CLI flag, or `CLAUDE_AGENT_NAME`/`AGY_AGENT_NAME`/`AOPS_AGENT_NAME`) and omitted otherwise with no directory or settings-file heuristics. Only `LLM` spans carry `llm.model_name`, `llm.provider`, and `llm.token_count.*` (`prompt`, `completion`, `total`, `prompt_details.cache_read`/`cache_write`, plus `llm.token_count.type = "estimated"` when unmeasured) so trace-store cost views never double-count. Turn roots carry non-empty scrubbed `input.value`/`output.value` and `prompt.origin`; client-internal binary calls (classifiers, summaries, manual `/compact`) remain documented residuals.

## Stateless MCP caller-session tracing

- **Transport and propagation:** Programmatic HTTP callers use stateless MCP `2026-07-28` (`MCP-Protocol-Version: 2026-07-28`, `Mcp-Method`, `Mcp-Name`, `?codemode=off` on Code Mode portals, zero stateful `initialize`/`mcp-session-id` handshakes) and propagate W3C `traceparent`/`tracestate` and allowlisted `baggage` (`session.id`, `agent.id`, `prompt.id`, `parent.session_id`, `task.id`) in `params._meta` (primary) and HTTP headers (secondary), falling back to client-native `antigravity.google/root_conversation_id` or `conversation_id`.
- **Clean domain schemas:** MCP servers never declare `session_id` or `_session` correlation parameters in `tools/list`, and client `PreToolUse` hooks never inject them. Hook-traced Code Mode calls (`portal_codemode_execute`) rely on the client hook tracer's `TOOL` spans for session grouping; unattributed server calls succeed with `session.id` unset and `aops.session.source = "none"` (otherwise `"meta"` or `"header"`).
- **Server span attributes and fail-fast config:** Instrumented MCP servers emit `openinference.span.kind = "TOOL"`, `aops.surface = "mcp-service"`, `service.name`, `tool.name`, `mcp.client.name`, `task.id` (when task-targeted), and secret-scrubbed `input.value`/`output.value`, parenting under caller `traceparent`. Servers resolve the OTLP endpoint from `GENAI_ENGINE_ENDPOINT` then `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` (aborting startup if neither is set) and build Cloudflare Access headers from `CF_ACCESS_CLIENT_ID`/`CF_ACCESS_CLIENT_SECRET` (never via `OTEL_EXPORTER_OTLP_HEADERS`).

## Telemetry failure surfacing and session gating

- **Zero silence and secret scrubbing:** Unconfigured endpoints, HTTP 401/403 refusals, network/timeout errors, and 5xx responses never fail silently; emitters log sanitized diagnostics (endpoint, status, error type -- never tokens) to stderr, inject session-context notices on interactive surfaces (throttling repeated 401/403 round-trips), and emit job annotations in CI.
- **Bounded latency:** Export connection and request timeouts are strictly capped at `<= 2s` per batch.
- **Failure mode (`AOPS_TELEMETRY_FAILURE_MODE`):** Defaults to `warn` on every surface (prominent warnings without halting tools); `block` halts or refuses execution on unconfigured endpoints or export errors. Premise-check verdict recording always requires remote span export and leaves the gate armed on failure.
