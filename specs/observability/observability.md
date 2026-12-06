---
title: Cross-surface observability
status: ready
---

# Cross-surface observability

Cross-surface observability lets the user inspect any unit of work across the task graph, trace store, container runtime, and session log archive by opening links or querying identifiers directly on the project's infrastructure, with no agent processing. It serves the user auditing how tasks were composed into a workflow from templates, how workers executed them, and how supervisors received reports, verified claims, and caught mistakes.

## User stories

### US-1 Trace workflow composition, execution, and supervision across surfaces

As the user, I want to open a task identifier, a session identifier, or a verdict identifier directly on the project's infrastructure without agent processing and trace how tasks were composed from workflow templates, how workers executed them, and how supervisors received reports and caught mistakes, so that I can audit any workflow from end to end across every surface.

- **AC-1.1** Given a task composed from workflow templates, when the user looks up the task identifier on the task graph or in the trace store, then both surfaces resolve the composing session, composition turn trace, and ordered list of workflow templates resolved during composition.
- **AC-1.2** Given a task claimed or executed by a worker, when the user looks up the task identifier on the task graph, trace store, container runtime, or session log archive, then each surface resolves the worker session, dispatching parent session, container identity, deliverable link, and harvested session logs through that task's correlation keys.
- **AC-1.3** Given a worker handback evaluated by a supervisor across any delivery route (subagent return, peer message, or task record), when the user looks up the task identifier on the task graph or in the trace store, then both surfaces resolve the verdict outcome, verdict identifier, evaluating supervisor session, and judged worker session, and for a rejected or revision verdict (`REVISE` or `FAIL`), resolve the resulting feedback message and replacement task.
- **AC-1.4** Given a session identifier, when the user opens that session in the trace store or queries the other surfaces, then the session view resolves every task composed, claimed, or mutated in that session, every in-session subagent, every spawned worker container session, every peer-session message hand-off, and every verdict rendered by or on that session.
- **AC-1.5** Given a verdict or report identifier, when the user queries the trace store or task graph by that identifier, then the matching record resolves the evaluating supervisor session and turn trace, the judged worker session and report delivery span, the full judged report argument, the verdict and reason, and any downstream retry message or replacement task.

### US-2 Read complete turn, model, tool, skill, and hook execution in one trace project

As the user, I want every session across every execution surface to export complete, secret-scrubbed turn, model, tool, skill, and hook-decision spans into a single trace store project, so that I can read what any session received, reasoned, decided, and produced in one place without missing content on injected turns.

- **AC-2.1** Given telemetry emitted from any execution surface, when spans arrive at the trace store, then every span lands in the single `academicOps` project with queryable span attributes identifying the emitting service, surface class, host, and (for repository-bound work) canonical repository slug and checkout root.
- **AC-2.2** Given a completed turn triggered by direct user input, a channel message, a cross-session peer message, or a background notification, when the user opens the turn trace in `academicOps`, then the turn root span (`CHAIN`) carries non-empty `input.value` and `output.value` with the final assistant reply, and child `LLM` spans carry `openinference.span.kind = "LLM"`, model name, prompt/completion/total token counts, and secret-scrubbed prompt and completion message arrays (including any expanded skill instructions loaded during the turn).
- **AC-2.3** Given a turn in which tools execute, runtime hooks evaluate gates or inject context, or rule/verdict evaluations run, when the user inspects the turn trace, then every tool span (`TOOL`) carries secret-scrubbed input, output, tool name, and call ID, every hook action emits a child span recording the hook event, gate, decision, and injected or refusal text, and every evaluation span parents under the active turn root span in the same `trace_id`.
- **AC-2.4** Given a session on any surface, when spans or resources are exported to the trace store, then `agent.name` is attached only when explicitly reported by the client hook payload, an explicit `--agent` CLI flag on an ancestor `agy` process (Linux), or explicit agent environment variables (`CLAUDE_AGENT_NAME`, `AGY_AGENT_NAME`, `AOPS_AGENT_NAME`); with no reported identity, `agent.name` is omitted across all spans and resources with no directory heuristics, settings-file scans, or fallback defaults (subagent spans retain their explicit subagent type).
- **AC-2.5** Given a model call executed during a turn on a client-hook surface, when its `LLM` span reaches the trace store, then the span carries complete input and output message payloads from the client invocation, with model name and token counts (`prompt`, `completion`, `total`, `cache_read`, `cache_write`) resolved and attached prior to turn-root span completion, and calls whose counts are delayed in the session transcript resolved on subsequent emissions or final flush.
- **AC-2.6** Given a debug hook span emitted via `emit_debug_hook_span` (`lib/hooks/claude_code_tracer.py`) for any hook event on Claude Code or agy, when the span is exported to the trace store, then the span carries the full secret-scrubbed hook payload in `input.value` (`input.mime_type = "application/json"`) and identifying metadata attributes (`hook.plugin`, `hook.client`, `hook.event`, `hook.event_name`, `session.id`, `description`, and for tool calls `tool.name`, `tool.type`, and `tool.call_id`) without duplicating the payload into `hook.raw_payload`.

### US-3 Correlate upstream MCP service spans with the calling session

As the user, I want task-graph and container-dispatch MCP service calls to attach to the calling session's turn trace and session identifier, so that server-side reads, mutations, and container launches appear in the caller's waterfall without creating synthetic transport sessions.

- **AC-3.1** Given a programmatic HTTP caller invoking an upstream MCP service directly or via a pass-through gateway (`?codemode=off`) with W3C `traceparent` and `baggage` in `params._meta` and HTTP headers, when the service handles the request, then the service span shares the caller's `trace_id`, parents under the caller's tool span, carries the caller's `session.id` from allowlisted `baggage` (or client-native `_meta` fallback), records `mcp.client.name`, and stamps `task.id` whenever the call targets a task.
- **AC-3.2** Given an MCP request arriving without propagated session baggage (such as via a gateway Code Mode wrapper that strips outer `_meta`), when the service exports its span, then the call executes without error, `session.id` remains unset on the server span, and `aops.session.source` is `"none"`.
- **AC-3.3** Given a hook-traced client session on any surface invoking MCP tools directly or through a gateway Code Mode proxy (`portal_codemode_execute`), when the agent calls the tool, then neither the agent nor client `PreToolUse` hooks pass or inject `session_id` tool arguments; session grouping, subagent lineage, full Code Mode payloads (`input.value`/`output.value`), and structured `task.id` on task-bound sessions (`AOPS_TASK_ID`) are recorded on the client hook tracer's `TOOL` span in `academicOps`.
- **AC-3.4** Given a programmatic HTTP MCP caller communicating with an upstream MCP server at `/mcp`, when it sends a tool call, then it uses stateless MCP `2026-07-28` (`MCP-Protocol-Version: 2026-07-28`, `Mcp-Method`, `Mcp-Name`, and `params._meta` client descriptors) without stateful `initialize` or `mcp-session-id` handshakes, propagating W3C `traceparent` and allowlisted `baggage` (`session.id`, `agent.id`, `prompt.id`) in `params._meta` and HTTP headers (and `?codemode=off` on HTTPS portal endpoints).

### US-4 Observe live and exited worker containers across dispatch routes

As the user, I want to observe a worker container both while it runs and after it exits, whether launched through the container-dispatch service or an interactive host launcher, so that I can inspect container liveness, real-time output streams, active tool execution, and post-exit diagnostic logs.

- **AC-4.1** Given a running worker container, when the user inspects container state, tails container output, attaches to an interactive terminal session, or queries `academicOps` spans by `task.id` or `session.id`, then container liveness, unbuffered output events, and live turn, model, and tool spans are visible in real time.
- **AC-4.2** Given a worker container that exits cleanly or with an error, when container teardown finishes, then the container's session logs and transcripts are persisted under `<sessions_root>/logs/<date>/<task.id>/` and the container-dispatch span records `polecat.exit_code`, `task.id`, `worker.session_id`, and `parent.session_id`.

### US-5 Keep the trace store free of duplicate emitters and test noise

As the user, I want each surface traced by a single emitter and automated test runs isolated from the production trace store, so that session waterfalls, token totals, and project lists contain only real operational telemetry.

- **AC-5.1** Given any active client or worker session, when spans are exported to the trace store, then one canonical emitter per surface exports the session's turn, model, and tool spans with zero duplicate or redacted spans from secondary exporters.
- **AC-5.2** Given an automated test suite run, when tests execute tracer, hook, or service code, then zero test spans or temporary projects reach the production trace store.

### US-6 See where tokens went from the trace store's own cost views

As the user, I want every model call on every surface priced by the trace store from the spans themselves, so that I can see spend by session, task, agent, model, host, and surface in the trace store's own cost views, with no agent processing and no bespoke scripts.

- **AC-6.1** Given a model call on any surface, when its spans reach `academicOps`, then exactly one `LLM` span represents that call, carrying the provider's own model identifier in `llm.model_name`, `llm.provider`, `llm.token_count.prompt`, `llm.token_count.completion`, `llm.token_count.total`, and `llm.token_count.prompt_details.cache_read` and `cache_write`, so the trace store prices it from its model price table.
- **AC-6.2** Given a turn, session, or project total in the trace store, when the user reads it, then each model call's tokens are counted once: only `LLM` spans carry `llm.token_count.*`, and no `CHAIN`, `AGENT`, or `TOOL` span carries an aggregate.
- **AC-6.3** Given a token count the provider did not report, when the `LLM` span is exported, then it carries `llm.token_count.type = "estimated"`, so the user can separate measured spend from estimated spend.
- **AC-6.4** Given priced `LLM` spans, when the user filters or groups by `session.id`, `task.id`, `agent.name`, `host.name`, `aops.surface`, or `llm.model_name` in the trace store, then the cost views return that slice's spend directly.

## Design

### Hop-by-Hop Correlation Contract Across Surfaces (US-1, US-3, US-4)

Observability signals are persisted across four surfaces: the **Task Graph** (task records and frontmatter), the **Trace Store** (OpenTelemetry spans in project `academicOps`), the **Container Runtime** (Docker labels and live streams), and the **Session Log Archive** (harvested container logs on disk). Every hop in the driving user story is joined by explicit correlation keys on each surface:

| Starting ID | Target entity | Task Graph key | Trace Store key (`academicOps` project) | Container Runtime / Session Log Archive key |
| :- | :- | :- | :- | :- |
| **`task.id`** | **Composing session & workflow templates** | `reified_by_session_id`, `reified_by_trace_id`, `workflow_templates`, `origin.session_id`, `origin.message_id` | Composition turn and task-mutation spans with `task.id = <task.id>` carry `session.id`, `trace_id`, and `aops.workflow.templates` (JSON array of resolved template IDs) | -- |
| **`task.id`** | **Worker session & container execution** | `session_id`, `parent_session_id`, `container`, `branch`, `pr_url` | Dispatcher and worker spans with `task.id = <task.id>` carry worker `session.id`, `parent.session_id`, and `polecat.exit_code` | Container labels `polecat.task_id`, `polecat.session_id`, `polecat.parent_session_id`, `polecat.project`; logs at `<sessions_root>/logs/<date>/<task.id>/` |
| **`task.id`** | **Supervisor verdict & mistake recovery** | `verdict_id`, `verdict`, `verdict_session_id`; on replacement tasks `revises_verdict_id`, `revises_task_id` | Verdict spans with `task.id = <task.id>` carry `verdict.id`, `hearsay.report_id`, `verdict`, `verdict.reason`, supervisor `session.id`, `worker.session_id`, and `worker.span_id`; retry spans carry `revises.verdict_id` | -- |
| **`session.id`** | **Session turns, model calls, tools & hooks** | -- | All spans with `session.id = <session.id>` (grouped in the Sessions view, one `trace_id` per turn) | Harvested log/transcript files keyed by `<session.id>` under `<sessions_root>/logs/<date>/<task.id>/` |
| **`session.id`** | **Tasks composed, claimed, or mutated** | Tasks where `reified_by_session_id`, `session_id`, `origin.session_id`, or `verdict_session_id` equals `<session.id>` | Client and MCP service spans in `session.id = <session.id>` where `task.id IS NOT NULL` | Container label `polecat.session_id = <session.id>` paired with `polecat.task_id` |
| **`session.id`** | **Spawned workers, subagents & peer sessions** | Tasks where `parent_session_id = <session.id>` | Subagents: shared `session.id` plus `agent.id`, `subagent.id`, and `parent.span_id` (spawning tool call `span_id`). agy subagents derive parent link from incoming message `sender=` and carry `parent.session_id`, while parent `invoke_subagent` carries `subagent.child_session_id`. Background subagents in Claude Code emit an `AGENT` run span from launch to `SubagentStop` under the parent's `Agent` tool span. Hand-back turns carry `subagent.id` and `handback.subagent_id`. Worker containers: parent dispatch span carries `worker.session_id`; worker spans carry `parent.session_id = <session.id>`. Peer sessions: sender message `TOOL` span and receiver turn `CHAIN` root span share `aops.team`, `aops.message.id`, `aops.message.hash`, and `peer.session_id` | Container label `polecat.parent_session_id = <session.id>` |
| **`session.id`** | **Verdicts rendered by or on the session** | Tasks where `verdict_session_id = <session.id>` or `session_id = <session.id>` | Verdict spans where `session.id = <session.id>` (as supervisor) or `worker.session_id = <session.id>` (as judged worker or peer) | -- |
| **`verdict.id`** | **Supervisor session & turn trace** | Task record with `verdict_id = <verdict.id>` carries `verdict_session_id` | Verdict span with `verdict.id = <verdict.id>` (or `hearsay.report_id = <report id>`) carries supervisor `session.id`, `trace_id`, and `parent_id` (turn root span) | -- |
| **`verdict.id`** | **Judged worker session & report text** | Task record with `verdict_id = <verdict.id>` carries worker `session_id` and `## Report` | Verdict span carries `worker.session_id`, `worker.agent_id`, `worker.span_id`, `task.id`, and the judged report argument in `input.value` | Logs for `task.id` in `<sessions_root>/logs/<date>/<task.id>/` |
| **`verdict.id`** | **Mistake-recovery retry or replacement task** | Follow-up task where `revises_verdict_id = <verdict.id>` and `revises_task_id = <task.id>` | Subsequent feedback message, dispatch, or task-creation span where `revises.verdict_id = <verdict.id>` | Replacement worker container labelled with the new task's `polecat.task_id` |

### Span Attribution and Telemetry Invariants (US-1, US-2, US-3, US-4, US-5)

In addition to the hop correlation keys above, spans in `academicOps` satisfy the following attribution and completeness invariants:

| Attribute / Invariant | Requirement and Rationale |
| :- | :- |
| **Single project (`openinference.project.name = "academicOps"`)** | Every emitter sets `openinference.project.name` and `project.name` to `"academicOps"` (US-2). Partitioning traces across per-directory, per-worktree, or per-service projects breaks cross-surface waterfalls and single-project queries. |
| **Emitter, surface, host, and repository (`service.name`, `aops.surface`, `host.name`, `aops.repo`, `project.dir`, `cwd`)** | Every stored span exposes non-null `service.name` (identifying the emitting component), `aops.surface` (identifying the execution surface class: client session, CI runner, or MCP service), and `host.name` (hostname, container ID, or CI runner ID) directly in queryable span attributes (US-2, US-4). Repository-bound spans also carry `aops.repo` (canonical repository slug with aliases normalized), `project.dir` (checkout root), and `cwd`. When running in CI, spans attach `github.repository`, `github.workflow`, `github.job`, `github.run_id`, `github.run_attempt`, `github.run_url`, `github.sha`, `github.ref`, and `github.event_name`. |
| **Session groupability and turn hierarchy (`session.id`, `service.instance.id`, `agent.name`, `agent.id`, `subagent.id`)** | Every span belonging to a session carries the same 36-char dashed UUID in `session.id` and `service.instance.id`, plus `agent.id` (session UUID for trunk, invocation ID for subagents), `agent.type` (when reported), and `agent.name` (role slug) only when reported by the client payload, explicit `--agent` CLI process arguments on Linux `agy`, or agent environment variables (`CLAUDE_AGENT_NAME`, `AGY_AGENT_NAME`, `AOPS_AGENT_NAME`) (US-1, US-2). `subagent.id` is attached only on actual subagent spans or hand-back turns, never on root/main-thread spans. When unnamed, `agent.name` is omitted entirely across all spans and resources; tracers apply no directory heuristics, settings file scans, or fallback defaults. Each turn creates one trace with a `CHAIN` root span named with a short event-style identifier (`claude-code-turn` on Claude Code, `agy-turn` on agy -- never prompt text), and all model (`LLM`), tool (`TOOL`), subagent (`AGENT`), hook-decision, verdict, and rule-evaluation spans in that turn share `trace_id` and parent under the turn tree (`otel.scope.name` = `claude-code-tracer` on Claude Code, `agy-tracer` on agy). Task-bound spans carry `task.id` (without `tag.task_id` duplication). Keeping one trace per turn bounds waterfall size while `session.id` reassembles the whole session. |
| **Complete turn, model, tool, and skill payloads (`input.value`, `output.value`, `llm.*`, `tool.*`, `prompt.*`)** | Completed turn root spans on both surfaces carry non-empty secret-scrubbed `input.value` + `input.mime_type` and `output.value` + `output.mime_type` (the final assistant reply) whether triggered by direct input, channel message, peer message, or background notification (US-2), using OpenInference attributes once per span (never `lmnr.*`, `hook.raw_payload`, or `gen_ai.prompt`/`gen_ai.completion`). Turn roots and `UserPromptSubmit` debug spans carry `prompt.origin` (`"user"`, `"handback"`, `"channel"`, or `"system"`), `prompt.id`, `permission.mode`, `session.title`, and `channel.source` when present in the payload. Child `LLM` spans preserve `openinference.span.kind = "LLM"` without attribute-limit eviction and carry `llm.model_name`, `llm.provider`, `llm.token_count.prompt`, `llm.token_count.completion`, `llm.token_count.total`, `llm.input_messages` (including expanded skill instructions when a skill is loaded in the turn), and `llm.output_messages`. Tool spans carry secret-scrubbed `input.value`, `output.value`, `tool.name`, and `tool.call_id`. |
| **Hook decisions and verdict spans (`aops.hook.*`, `hearsay.*`)** | Runtime hooks that inject context, arm or disarm a gate, or block/warn on an action emit a child span under the active turn carrying `aops.hook.event`, `aops.hook.gate`, `aops.hook.decision` (`"allow"`, `"block"`, `"warn"`, `"inject"`, `"arm"`, or `"disarm"`), and the injected or refusal text in `output.value` (US-2). Supervisor report evaluations across subagent returns, peer messages, and container task-record handbacks emit a verdict span carrying the correlation keys in the hop table above so every acceptance, amendment, or rejection (`PASS`, `AMENDED`, `REVISE`, `FAIL`) is auditable from the trace store and task record alike (US-1). |
| **MCP service correlation (W3C `traceparent` & `baggage`)** | Programmatic HTTP callers propagate W3C `traceparent` and allowlisted `baggage` (`session.id`, `agent.id`, `prompt.id`) in `params._meta` (SEP-414 primary carrier) and HTTP headers over stateless MCP `2026-07-28` (US-3). Upstream services parent their spans under the caller's span, promote allowlisted `session.id` from `baggage` (or client-native `_meta` fallback), never declare or require `session_id` tool arguments, and leave `session.id` unset when unpropagated (Code Mode calls rely on the client hook tracer's `TOOL` spans for session grouping). |
| **Worker container streaming and log archive (`polecat.*`, `<sessions_root>/logs/<date>/<task.id>/`)** | Worker containers stream unbuffered output events during execution for live inspection alongside live trace spans, and persist their internal CLI logs and session transcripts to `<sessions_root>/logs/<date>/<task.id>/` before container removal so diagnostic records survive container cleanup (US-4). |
| **Debug hook spans (`aops-debug.*`)** | Debug hook spans emitted via `emit_debug_hook_span` (`lib/hooks/claude_code_tracer.py`) across all Claude Code and `agy` hook events carry the full secret-scrubbed hook payload in `input.value` and identifying metadata, threading into the active turn trace without duplicating into `hook.raw_payload`. The standalone `aops-debug` plugin is retired; `emit_debug_hook_span` preserves compatibility for debug tracing (US-2). |
| **Single canonical emitter and test isolation** | Each surface is instrumented by one canonical emitter exporting complete, secret-scrubbed spans, with duplicate or redacted secondary exporters disabled once turn, `LLM`, subagent, and hook-parenting completeness hold (US-5). Automated test runs emit zero spans to the production trace store. |

### Client Hook Emission Contract

Client hook emitters preserve trace integrity and turn boundaries across the session lifecycle:

1. **Direct Payload Emission**: Hook emitters populate span attributes directly from their event payloads. Prompts, tool inputs and responses, assistant messages, and execution lifecycle timestamps originate from hook invocations. Emitters do not parse transcripts to reconstruct turns or message content, with one narrow exception: each model call's token counts (`prompt`, `completion`, and cache counts) and model name are resolved from the session transcript and attached to the hook-derived `LLM` span prior to turn completion.
2. **Turn State Lifecycle**: Turn state spans the active turn from prompt submission until turn completion. Each completed turn closes all open tool and model spans, emits the turn root span, and resets active turn state.
3. **Lifecycle Phase Emission**:
   - **Prompt Submission**: Opens the turn trace, records the prompt in the turn root span's input, and opens the initial model call.
   - **Tool Invocation**: Records the model call that issued the tool, joins token counts and model name from the session transcript, emits the `LLM` span, and stages the tool call.
   - **Tool Completion**: Emits the `TOOL` span under the active turn root or parent subagent span, and stages the subsequent model call receiving the tool result.
   - **Turn Completion**: Records the final model output from the completion event payload, joins token counts and model name from the transcript, emits the final `LLM` span, emits the completed `CHAIN` turn root span with non-empty output, and cleans up active turn state.
   - **Mid-Turn Events**: Permissions, notifications, and context events emit child spans under the active turn root directly from event attributes.
   - **Session Teardown**: Emits any remaining unclosed turn or model spans and terminates session state.
4. **Subagent Linking and Session Grouping**:
   - **agy Subagent Correlation**: agy child subagents receive no propagated OpenTelemetry environment variables (`traceparent`, `AOPS_SESSION_ID`) or transcript headers. Child subagents extract their immediate parent session from the `sender=<parent_session_id>` field in their initial turn-starting `SYSTEM_MESSAGE` (ignoring slash-suffixed background task notifications and known child subagents). All spans emitted by the child (and any nested grand-subagents) resolve `session.id` to the root session's `phoenix_session_id`, attach the immediate parent in `parent.session_id`, and preserve the subagent's own session ID in `agent.id` and `subagent.id`. On the parent side, `invoke_subagent` tool spans attach `subagent.child_session_id` and record the spawning tool call's `span_id` and `trace_id` so the child's initial turn links via `parent.span_id`.
   - **Claude Code Subagent Correlation**: Out-of-process and nested Claude Code subagents walk parent transcripts and tracer sidecars (`~/.claude/tracer/<parent_id>.json`) when environment variables are absent, inheriting the root `phoenix_session_id` as `session.id`, linking `parent.session_id` and `parent.span_id` to the spawning `Agent`/`Task` tool call, and stripping any `/<task_suffix>` from `session.id` into `agent.id` and `agent.task_id`.
   - **Background Subagent Run Span**: In Claude Code, background subagents (`status: "async_launched"`) track their execution across turns: when `SubagentStop` fires, an `AGENT` span spanning from launch to completion is emitted under the parent's `Agent` tool span.
   - **Hand-Back and Background Task Turn Attribution**: When a subagent finishes and delivers a hand-back message to the parent (`<agent-message>`, `<subagent-handback>`, or agy `SYSTEM_MESSAGE` with `sender=<subagent_id>`), the receiving turn's spans set `subagent.id` and `handback.subagent_id` while preserving the parent's `session.id`. When a background task delivers a completion notification (`sender=<session_id>/task-<N>`), the receiving turn preserves `session.id = <session_id>` and records `agent.task_id = task-<N>`.

### Model Call Coverage and Residual Boundaries (US-5, US-6)

The hook-based tracer achieves full operational model-call parity against native OpenTelemetry for observable execution while explicitly bounding client-internal operations:

1. **Covered Classes**:
   - **Main-Thread Model Requests**: Every model call that produces a tool execution or final assistant response in an active turn emits an `LLM` span joined with exact token counts (`input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`) and model name from the transcript.
   - **Multi-Modal and Block Prompts**: User prompt entries carrying structured lists of content blocks (e.g. text blocks, images, attachments) are properly recognized as turn boundaries without mistaking them for tool result lists.
   - **Resumed Sessions & Diverged Turn Counts**: Turn boundary detection keys off prior transcript prompt count (`current_human_count`) rather than monotonically incremented session turn numbers, ensuring correct token attribution even when turns diverge or sessions resume.

2. **Residual Boundaries (Client-Internal Operations)**:
   - **Internal Intent & Classifier Calls** (`agent_classifier`, `auto_mode`, `hook_prompt`): Fast internal model calls invoked directly by the Claude Code binary for intent classification, permission evaluations, and prompt hook conditions. No hook fires and no transcript entries exist; these cannot be intercepted without binary modifications.
   - **Internal Summaries** (`agent_summary`, `away_summary`): Internal post-subagent or session-resumption summaries generated by the CLI for terminal display. No hook events or transcript records exist.
   - **Tool-Internal Invocations** (`web_search_tool`, `web_fetch_apply`): Query formulation and content filtering internal to built-in search and fetch tools. These are represented at the orchestration layer by the `WebSearch` / `WebFetch` `RETRIEVER` span with full input and output documents.
   - **Compaction** (`compact`): In-turn context compaction model calls triggered during an active turn are represented at the turn level by the `Compact` `CHAIN` span carrying the `compact_summary` from `PostCompact`. Manual `/compact` invocations executed between turns outside an active turn root emit no spans and remain an unobserved client-internal residual under the Client Hook Emission Contract.
   - **Detached Subagent Traces** (`agent.custom`, `agent.builtin.general-purpose`): Background subagents operating asynchronously outside the active parent turn are represented at the orchestration layer by the parent's `Agent` span and `SubagentStop` lifecycle rather than unparented 1-span traces with null parent IDs. Subagent assistant messages reside in isolated subagent transcripts; arbitrary file parsing is excluded under the Client Hook Emission Contract.

### Debug Hook Span Contract (`aops-debug.*`)

Debug hook spans emitted via `emit_debug_hook_span` (`lib/hooks/claude_code_tracer.py`) for hook events on Claude Code and `agy` carry full untruncated (secret-redacted) payload text in `input.value` alongside identifying metadata, threaded into the turn trace. The payload is not duplicated into `hook.raw_payload`.

> [!NOTE]
> **Current state**: The standalone `aops-debug` plugin is retired under the consolidated 3-plugin seam; `lib/hooks/claude_code_tracer.py` retains `emit_debug_hook_span` with `hook.plugin: "aops-debug"` and `aops-debug.<event>` naming for trace schema stability, preserving full secret-redacted `input.value` without `hook.raw_payload` duplication.

#### Span Fields and Attributes

| Attribute | Type | Presence | Description |
| :- | :- | :- | :- |
| `name` | string | Always | Formatted as `aops-debug.<event>` (e.g. `aops-debug.PreToolUse`, `aops-debug.SessionStart`). |
| `openinference.span.kind` | string | Always | Set to `"CHAIN"`. |
| `hook.plugin` | string | Always | Set to `"aops-debug"`. |
| `hook.client` | string | Always | Client name (`"claude"` or `"agy"`). |
| `hook.event` | string | Always | Canonical hook event name (e.g. `"PreToolUse"`, `"Stop"`, `"SessionStart"`). |
| `hook.event_name` | string | Always | Wire event name reported in payload or normalized event name. |
| `session.id` | string | Always | Owning session UUID. |
| `input.value` | string | Always | Full secret-redacted hook payload serialized as JSON. |
| `input.mime_type` | string | Always | Set to `"application/json"`. |
| `description` | string | Always | Concise action summary or description extracted from `toolSummary`, `toolAction`, `description`, `Description`, or fallback `<client> <event> hook`. |
| `tool.name` | string | Tool events | Tool name/type (e.g. `"Bash"`, `"invoke_subagent"`). |
| `tool.type` | string | Tool events | Tool name/type alias matching `tool.name`. |
| `tool.call_id` | string | Tool events with ID | Client tool use/call identifier (`tool_use_id` or `toolCallId`). |
| `tool.summary` | string | Tool events with summary | Extracted tool summary matching `description`. |

#### Excluded Duplicate Attributes

- `hook.raw_payload`: eliminated to prevent duplicating the payload JSON already present in `input.value`.

#### Verification Mapping

| Criterion | Requirement | Verification Check |
| :- | :- | :- |
| **AC-1** Payload in `input.value` without duplication | Spans carry full secret-redacted payload in `input.value` and do not duplicate into `hook.raw_payload`. | `tests/test_claude_code_tracer_session_events.py` and `tests/test_hook_span_cleanup.py` assert full secret-redacted payload in `input.value` and absence of `hook.raw_payload` across hook/session events. |
| **AC-2** Identifying Metadata Retention | Every hook call yields one span whose attributes identify event, description, tool type, and session. | Parametrized tests assert `hook.plugin`, `hook.client`, `hook.event`, `session.id`, `description`, `tool.name`, and `tool.type` across all events. |
| **AC-3** Governing Spec | Spec states contract, field inventory, and justification. | Documented in `specs/observability/observability.md`. |
| **AC-4** Delivery Verification | Clean PR into `dev` with passing suite and linters. | Full pytest suite and `make lint` green. |
