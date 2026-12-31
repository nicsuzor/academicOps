---
name: phoenix
description: Query Arize Phoenix telemetry efficiently -- read built-in token and cost totals via GraphQL/SQL without whole-span fetches, generate condensed <slug>.outline.md session outlines from lean column projections, profile tool and upstream MCP calls, search across sessions, and inspect targeted spans, datasets, annotations, or prompts. Use when investigating session activity, decisions, bottlenecks, or token spend. Exclude for live container driving or interactive terminal attachment; never falls back to local .jsonl logs.
---

# Phoenix Telemetry & Session Outlines

Query Arize Phoenix telemetry, audit built-in token spend and tool usage on the server, and generate readable, scannable session outlines from lean column projections without loading whole-span payload archives into context.

## 1. Core Query Discipline

- **Authenticated trace-store perimeter**: Query the configured Phoenix trace store through an authorized Phoenix client or interface (such as the Phoenix MCP tools in a code-mode sandbox). Surface errors verbatim; never fall back to local `.jsonl` files (source integrity -- local logs are incomplete and uncorrelated rather than the canonical trace store), invent default URLs, or guess project names.
- **Two sandbox surfaces, one call shape**: Use whichever is attached; both take `describeSqlSchema`, `executeSql` (`sql`), and `executeGraphqlQuery` (`query`, `variables`).
  - _Behind a code-mode MCP portal_: use the portal's code-execution tool, passing a **JavaScript** async function in its `code` parameter to call the proxied Phoenix `executeSql`, `executeGraphqlQuery`, and `describeSqlSchema` tools (with the same `{ sql }`, `{ query, variables }`, and `{}` argument shapes).
  - _Phoenix MCP attached directly with its code mode enabled_: `phoenix_execute` runs **Python** calling `await call_tool('executeSql', {'sql': sql})` and the same names.
  - If a name is rejected, look it up with the portal's tool-search tool before retrying, passing a JavaScript async function in its `code` parameter that filters specific tool names and returns `{name, params}` rather than dumping the full tool list or broad prefixes.
- **Read the result shape**: `executeSql` returns an `error` object rather than raising, so check for `error` before reading `rows`. Each result echoes its rewritten SQL under `applied` (~2.5 KB); drop it before returning rows.
- **Ask for small returns**: Cut long text fields to short excerpts in the query rather than cutting rows, and fetch one row's full text in a follow-up call only when the task needs it (Targeted drill-down, below). Keep each return under `< 8 KB` (clearing ~10 KB client spill thresholds as well as ~24,000-char portal truncation), since every returned byte costs context. Run sequential chunk loops inside one call under ~60s wall time, and return aggregates or assembled text rather than raw pages.
- **Dialect and schema awareness**: Run `describeSqlSchema()` before writing custom SQL so queries match the active SQL dialect (SQLite vs PostgreSQL) and allowlisted schema (`spans.trace_id` and `spans.project_name` do not exist -- join `project_sessions -> projects -> traces -> spans`).
- **SQL bounds, materialization & pagination**:
  - Keep every SQL statement strictly <= 2,048 UTF-8 bytes and never select raw `s.attributes` or `s.events` blobs in list, cost, or outline queries.
  - Bound cross-session scans on indexed `s.start_time`. Before applying `LIKE` or `LOWER` to `s.attributes`, narrow indexed `s.start_time` + `s.span_kind` (and `parent_id`/`name` filters) inside a `WITH ... AS MATERIALIZED (...)` CTE so SQLite does not parse JSON blobs across every span in the window.
  - Run heavy cross-session SQL scans sequentially rather than concurrently to avoid SQLite contention timeouts.
  - When keyset-paging with SQL `LIMIT N` on `s.id > <cursor_id>`, stop when `len(rows) < N` (not on `!row_count_is_partial`, which reflects only the server's 500-row cap).
- **Anchor and report exact query windows**: Compute explicit ISO-8601 UTC start/end timestamps once and reuse those exact bounds across follow-up queries rather than recomputing relative clocks; state the exact UTC window, filters, and columns each call actually ran in results and error reports.
- **Bounded retry and halt on timeouts**: When a trace-store SQL, GraphQL, or sandbox query times out, try at most one sequentially narrowed retry (smaller time window or leaner query shape). If a query and its one narrowed retry both time out, halt immediately and report every attempted query, its exact error code and message verbatim, and what remains unobtained.

## 2. Routing to Declarative Resources

Load only the resource needed for the task from `resources/`:

- **Schema, dialect, identifiers & subagent correlation**: read `resources/span-store.md` before writing custom SQL (`session.id`, slug, `trace_id`, `task.id`, allowed SQLite functions, dual-emitter deduplication).
- **Project or single-session built-in cost**: read `resources/session-costs.graphql` (`GetProjectCosts`, `GetSessionCosts` -- one operation per call, zero span fetches).
- **Session model spend & tool/MCP latency profile**: read `resources/session-audit.sql` (deduplicates dual-emitted model spans and aggregates tool/MCP calls, latencies, errors, and payload bytes).
- **Session outline steps**: read `resources/session-outline.sql` (keyset-pageable, column-projected chronological steps omitting raw tool output JSON, plus slug/`trace_id` resolution).
- **Task spend rollups & top sessions by USD**: read `resources/cost-by-task.sql` (uses built-in `span_costs`).
- **Multi-day spend by surface & model**: read `resources/spend-by-harness-model.sql` (server-side chunked sums with `llm.message.id` deduplication, plus zero-JSON daily `span_costs` rollups).
- **Cross-session prompt, error, tool-argument, subagent & single-span lookups**: read `resources/cross-session-search.sql` (`MATERIALIZED` user-prompt and tool-argument searches, error search, windowed sweeps, subagent discovery, and Query 3 single-span payload drill-down).

## 3. Generating & Persisting `<slug>.outline.md`

Generate a single condensed outline `<slug>.outline.md` using the layout below (no full-payload transcript variant) and write local files with native file tools.

**Assemble the skeleton in the sandbox.** In one sandbox call, run `GetSessionCosts`, `session-audit.sql`, and the `session-outline.sql` paging loop. Build every deterministic part of the layout in code: header, overview tables, tool bullets, and word-trimmed excerpts. Return only that Markdown skeleton, in turn-range chunks of a few KB each, so model judgement is spent on what code cannot do: turn titles and collapsing dual-emitter duplicates.

1. **Top-level heading & session header**: `# Session Outline: <slug>`, followed by session ID, project, UTC start/end timestamps, wall duration, turn/model/tool/error counts, token breakdown (`input`, `cache_read`, `cache_write`, `output`), USD cost (`session-costs.graphql` or `session-audit.sql`), subagent labels, and Phoenix redirect (`/redirects/sessions/<session_id>`) when known.
2. **`## Overview` executive summary tables**:
   - `### Turns`: turn number linked to `#t<n>`, concise ~5-8 word title, start UTC, duration, model/tool counts, output tokens, and turn cost.
   - `### Cost & Tool Profile`: per-model calls, tokens, and cost, plus per-tool / upstream MCP call count, total/max latency, and error count from `session-audit.sql`.
   - `### Errors`: included when errors > 0, listing step link `#t<n>-<m>`, failing span/tool name, and status message.
3. **Chronological turn sections (`<a id="t<n>"></a>`, `## Turn <n> · <title>`)**:
   - Turn metadata line (UTC timestamp, duration, model/tool counts, turn cost, `[session]` and `[span]` `/redirects/spans/<root_span_id>` links when UI URL is known) and substantive prompt blockquote (stripping `<system-reminder>`, `<skill>`, and `<ADDITIONAL_METADATA>` wrappers).
   - Ordered model prose steps (`<a id="t<n>-<m>"></a>`, `### <n>.<m>`) showing model, measured duration (omit if `NULL`), cost, tokens, and assistant reasoning from `reasoning_excerpt` / `output_excerpt`.
   - Omit raw tool-call JSON and prose-free tool-only headings, collapse duplicate hook/native pairs, and trim excerpts that were cut (excerpt shorter than its `*_len`) back to the last complete word.
   - Interleaved single-line tool/subagent bullets (`* <a id="t<n>-<m>"></a><n>.<m>`) with action summary, tool/service, duration, error status, and single-line target/args, plus `### Turn <n> reply` blockquote when final reply differs from the last model step.

### Durable Persistence & Targeted Drill-Down

- **Durable persistence**: Save `<slug>.outline.md` to the target durable destination (e.g., a note in the configured knowledge base `out-<slug>` passing `out-<slug>` as both `id` and `slug` with `~/...` host paths sanitized, or a committed repository path), never leaving outlines only in ephemeral temporary or scratch directories.
- **Targeted drill-down**: When answering a decision question requires untruncated payload text at step `#t<n>-<m>`, execute Query 3 in `resources/cross-session-search.sql` for that `span_id` only and cite `#t<n>-<m>`.
