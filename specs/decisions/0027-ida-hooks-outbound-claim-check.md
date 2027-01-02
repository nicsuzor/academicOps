---
status: accepted
date: 2026-12-31
decision-makers: framework maintainers
supersedes:
  - 0010-unified-reply-and-handover-checking.md
---

# Consolidated Universal `plugins/ida` Plugin and Root-Only Hook Enforcement

## Context and Problem Statement

Framework capabilities previously fractured across four universal plugins (`plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools`) plus two Claude-only Telegram channel plugins (`plugins/ida-telegram`, `plugins/telegram-group-channel`):

1. **Fragmented installation and config**: Operators had to install and configure four plugins and split hook settings across `crew` (`pkb_mcp_url`, `cf_access_client_id`, `cf_access_client_secret`, `genai_engine_trace_endpoint`, `genai_engine_trace_protocol`) and `ida-hooks` (`hearsay_url`), while `plugins/ida` carried zero hooks and `plugins/crew/CORE.md` injected mandatory `/reify` orchestration even into lightweight non-Ida sessions.
2. **Missing auth headers and duplicate adjudication**: `_call_adjudicate` in `ida-hooks` sent no Cloudflare Access headers when calling a gateway-protected `HEARSAY_URL`, and `stop_handler` re-ran `POST ${HEARSAY_URL}/adjudicate` on root console replies even when the current turn had already completed a clean 4-lens `verify_claims` check (`logic`, `hearsay`, `axioms`, `summary`) with no subsequent tool call.
3. **Subagent and client hook boundaries**: Root-only turn hooks (`hydrate` and outbound `Stop`) must never fire on subagent conversations or tool continuations, outbound `PreToolUse` runs session-wide strictly on known prose-bearing user-facing send tools (gating outbound channel send tools whether called by the root session or a subagent without affecting non-send subagents), zero hooks ship to unverified hook runtimes (OpenClaw), and passive OTel tracers (`claude_code_tracer.py`, `agy_tracer.py`) continue capturing every lifecycle event.

The governing class is delivering all universal framework capabilities -- rules, skills, trimmed startup core, additive Serious persona, prompt hydration, tracing, and outbound claim-check hooks -- through one universal plugin whose turn hooks (`hydrate`, `Stop`) stay strictly root-only, whose outbound `PreToolUse` gates only known user-facing send tools, and whose settings carry zero fallbacks. The class stops at client-specific channel transports (`ida-telegram`, `telegram-group-channel`), which remain separate Claude-only plugins.

### Goal, Principles, and Classification

- **Goal**: Consolidate `plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools` into one universal `plugins/ida` plugin with merged `userConfig`, trimmed `CORE.md` (omitting mandatory `/reify` orchestration, which lives in `agents/ida.md`), root-only turn hooks (`hydrate` 1x/turn on root user prompts and root `Stop` outbound `POST ${HEARSAY_URL}/adjudicate`), session-wide outbound-send `PreToolUse` (`POST ${HEARSAY_URL}/adjudicate`), `SessionStart`, passive OTel tracers, Cloudflare Access header forwarding in `_call_adjudicate` (zero defaults/fallbacks), and a clean 4-lens `verify_claims` transcript fast-path in `stop_handler`.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- consolidates hook enforcement, prompt hydration, tracing, startup core injection, and outbound claim-check enforcement into `plugins/ida` (superseding [ADR 0010](0010-unified-reply-and-handover-checking.md) and reconciling [ADR 0017](0017-two-ida-receipt-checking-chain.md)). Zero universal axioms are modified.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**:
    - `SessionStart`: session boot (injects trimmed `CORE.md`, session metadata, credential isolation, and unset-config notices for `PKB_MCP_URL`, tracing, and `HEARSAY_URL`).
    - `UserPromptSubmit` / `PreInvocation`: root user prompts only (`hydrate`, 1x/turn; skips subagents and tool continuations).
    - `PreToolUse`: known prose-bearing user-facing outbound send tools (unwrapping `call_mcp_tool` on `agy`), calling `POST ${HEARSAY_URL}/adjudicate` when `HEARSAY_URL` is set (capped at 1 refusal per turn).
    - `Stop`: root sessions emitting user-facing prose (skipping subagents, active async handoff waits, turns with a succeeded gated outbound send tool, and turns whose transcript already records a clean 4-lens `verify_claims` with no subsequent tool call), calling `POST ${HEARSAY_URL}/adjudicate` when `HEARSAY_URL` is set (capped at 1 block per turn via `stop_hook_active` / `continuationActive`).
    - Passive lifecycle events: OTel tracing (`claude_code_tracer.py` and `agy_tracer.py`).
  - **Surface**: Unified `plugins/ida` (`manifest/hooks.claude.json`, `manifest/hooks.agy.json`, `hooks/handlers.py`, `hooks/agy_tracer.py`, `manifest/plugin.json` `userConfig`), shared `lib/hooks/dispatch.py` and `lib/hooks/claude_code_tracer.py`; zero hooks on OpenClaw (`manifest/hooks.openclaw.json` omitted); Claude-only `plugins/ida-telegram` remains free of in-process claim-checking.
  - **Scope**: Outbound user-facing prose only (external claim-checker adjudication; zero hook-side prose parsing or mutable agent-name matching; zero blocking of inter-agent or non-prose tools; zero `UserPromptSubmit` slot-locking state). Leaving `HEARSAY_URL` unset cleanly disables outbound adjudication while emitting a visible `SessionStart` notice.
  - **Lightest-first justification**: Cited evaluation failures in [ADR 0017](0017-two-ida-receipt-checking-chain.md) (unchecked relays, unresolved handles cited as clean) and `ida-telegram`'s retired 25s in-process timeout cliff justify runtime outbound adjudication; toggling via `HEARSAY_URL` inside the single `plugins/ida` plugin eliminates a fourth plugin while keeping outbound enforcement opt-in per environment with zero outage deadlocks.

## Considered Options

- **Option 1: Change nothing** -- Keeps four universal plugins (`crew`, `ida`, `ida-hooks`, `tools`), split `userConfig`, missing Cloudflare Access headers on `_call_adjudicate`, duplicate `Stop` adjudication after clean 4-lens MCP checks, and mandatory `/reify` orchestration in `CORE.md`.
- **Option 2: Clarify or cut existing text only** -- Cannot consolidate plugins, add `CF-Access-Client-*` headers, or add the `stop_handler` 4-lens transcript fast-path.
- **Option 3: Also collapse `ida-telegram` and `telegram-group-channel` into `plugins/ida`, or ship Claude-format hooks to OpenClaw** -- Wider scope, rejected because the Telegram plugins are Claude-only Bun/MCP transports with distinct runtime dependencies, and OpenClaw's `PreToolUse`/`Stop` blocking wire contract is unverified (shipping `hooks.openclaw.json` against the unified `handlers.py` would expose OpenClaw to untested blocking hooks).
- **Option 4: Consolidate `crew`, `ida`, `ida-hooks`, and `tools` into one universal `plugins/ida` plugin with root-only hooks, `CF-Access-*` headers, 4-lens `stop_handler` fast-path, merged `userConfig`, and zero OpenClaw hooks (chosen)**.

## Decision Outcome

Chosen option: **Option 4**.

1. **Single universal `plugins/ida` plugin (Claude-only Telegram plugins kept separate)**:
   - Consolidates `plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools` into `plugins/ida` (`build/marketplace.toml` declares three plugins: universal `ida`, plus Claude-only `ida-telegram` and `telegram-group-channel`).
   - Houses universal axioms (`plugins/ida/rules/{allow,environment,hard_deny,soft_deny,none}/*.md`), `agy`/OpenClaw user-reply rule (`plugins/ida/rules/talking-to-the-user.md`, excluded from `dist/ida-claude/rules/`), Claude Code output style (`plugins/ida/output-styles/talking-to-the-user.md`), trimmed `plugins/ida/CORE.md` (tool/failure hygiene only, omitting mandatory `/reify` orchestration which moves to `plugins/ida/agents/ida.md`), all 27 skills under `plugins/ida/skills/`, additive Serious persona `plugins/ida/agents/ida.md`, and unified hooks under `plugins/ida/hooks/`.
   - **Merged `userConfig` (`plugins/ida/manifest/plugin.json`, Claude client section)**: declares all six settings in one place with zero defaults or fallback variable names ([`.agents/rules/no-fallbacks.md`](../../.agents/rules/no-fallbacks.md)):
     - `pkb_mcp_url` (`PKB_MCP_URL`)
     - `cf_access_client_id` (`CF_ACCESS_CLIENT_ID`, sensitive)
     - `cf_access_client_secret` (`CF_ACCESS_CLIENT_SECRET`, sensitive)
     - `genai_engine_trace_endpoint` (`GENAI_ENGINE_TRACE_ENDPOINT`)
     - `genai_engine_trace_protocol` (`GENAI_ENGINE_TRACE_PROTOCOL`)
     - `hearsay_url` (`HEARSAY_URL`)

2. **Root-only hooks and passive tracing inside `plugins/ida/hooks/handlers.py`**:
   - **`SessionStart`**: injects trimmed `plugins/ida/CORE.md` (tool/failure hygiene only) on interactive Ida and unnamed interactive sessions (omitted for named non-Ida agents and polecat worker containers per [`specs/agents/startup-core-routing.md`](../agents/startup-core-routing.md)), session metadata, workspace `.agents/CORE.md` when present, credential isolation (`CLAUDE_ENV_FILE`-safe `GH_CONFIG_DIR` bot token setup), image-staleness warnings, and visible unset-config notices for `PKB_MCP_URL`, tracing endpoints, and `HEARSAY_URL` (`HEARSAY_URL` unset skips outbound adjudication cleanly without deadlocking).
   - **`hydrate` (`UserPromptSubmit` on Claude Code; `PreInvocation` on `agy`)**: fires `1x/turn` on root user prompts only, skipping subagents (`agent_id` / `_is_subagent_conversation`), `agy` tool continuations (`invocationNum > 0`), automated wakes, and non-user wrappers ([`specs/agents/prompt-hydration.md`](../agents/prompt-hydration.md)).
   - **Passive OTel tracers**: `lib/hooks/claude_code_tracer.py` (Claude Code) and `plugins/ida/hooks/agy_tracer.py` (`agy`) record turns, tool calls, subagents, and continuations passively across all registered events ([`specs/observability/observability.md`](../observability/observability.md)).
   - **Outbound `PreToolUse` (`130`s command timeout, `120`s HTTP timeout)**: unwraps `call_mcp_tool` on `agy`, matches known prose-bearing user-facing outbound send tools by final `__` segment (`send_rich_message`, `ask_user`, `edit_message`, `send_poll`, `send_group_message`, captioned media tools, `send_widget` caption only, and external chat/bot send tools), extracts visible prose, and calls `POST ${HEARSAY_URL}/adjudicate` when `HEARSAY_URL` is set (allowing on clean, refusing at most once per turn on gaps/objections, and allowing with an advisory notice on checker outage).
   - **Root-only `Stop` (`130`s command timeout, `120`s HTTP timeout)**: runs only on root sessions (skipping non-empty `agent_id` on Claude Code, `_is_subagent_conversation(ctx)` on `agy`, and non-`NO_TOOL_CALL` `terminationReason` on `agy`). Skips when `HEARSAY_URL` is unset, final text is empty, the turn ended on an async handoff with active background work, the turn already completed a succeeded gated outbound send tool, **or the clean 4-lens transcript fast-path matches** (below). Calls `POST ${HEARSAY_URL}/adjudicate` (allowing on clean, blocking once via `stop_hook_active` / `continuationActive` on gaps/objections, and allowing with an advisory notice on Claude or `{}` on `agy` on checker outage).
   - **Cloudflare Access headers in `_call_adjudicate`**: reads `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` strictly from the process environment (no defaults, no fallback names) and attaches `CF-Access-Client-Id` and `CF-Access-Client-Secret` headers to `POST ${HEARSAY_URL}/adjudicate` **only when both are non-empty** (matching `hydrate` and `otel_headers_helper.py`).
   - **4-lens transcript fast-path in `stop_handler`**: inspects the current turn's transcript before calling `/adjudicate`; if the current turn already records a clean (`clean === true`, `incomplete === false`, zero objections) `verify_claims` tool result covering all four lenses (`logic`, `hearsay`, `axioms`, `summary`) with **no subsequent tool call** after that `verify_claims` call in the turn, `stop_handler` skips `/adjudicate` and allows the turn to stop immediately without a duplicate adjudication round-trip.

3. **Shared dispatcher and Telegram transport invariants (retained)**:
   - `lib/hooks/dispatch.py` keeps `is_continuation` strictly for re-entry (`stop_hook_active` / `continuationActive`), gates `agy` `Stop` blocking on `terminationReason == "NO_TOOL_CALL"`, renders `agy` `Stop` `Kind.BLOCK` as `{"decision": "continue", "reason": ...}` (and `{}` otherwise), and isolates `agy` subagents via `_is_subagent_conversation(ctx)` ([`specs/agents/hook-enforcement-surface.md`](../agents/hook-enforcement-surface.md)).
   - `plugins/ida-telegram` carries no in-process claim-checking or `HEARSAY_URL` config; its outbound tools are gated by `plugins/ida`'s `PreToolUse` hook when `HEARSAY_URL` is set.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: All interactive Claude Code, Cowork, and `agy` sessions installing `plugins/ida` (with outbound adjudication active wherever `HEARSAY_URL` is set); OpenClaw sessions installing `plugins/ida` for rules, skills, and `agents/ida.md` without hooks; `plugins/ida-telegram` sessions on Claude Code.
- **Delivery**:
  - **Claude Code & Cowork**: Existing build mechanics (`build/build.py`, where `_stage_plugin` copies `lib/hooks/dispatch.py`, `lib/hooks/claude_code_tracer.py`, and `lib/hooks/otel_headers_helper.py` into the shared staging directory; `build/clients/claude.py`; `build/marketplace.py`; `read`) build `plugins/ida/manifest/hooks.claude.json`, `hooks/handlers.py`, `manifest/plugin.json` (`userConfig`), `CORE.md`, `output-styles/talking-to-the-user.md`, `agents/ida.md`, `skills/**`, `auto-mode.json`, and `rules/*.md` (excluding `talking-to-the-user.md`) into `dist/ida-claude` and `dist/cowork/ida` (consolidated Wave 2 file placement and `talking-to-the-user.md` exclusion are `inferred` until built and observed).
  - **Antigravity (`agy`)**: Existing build mechanics (`build/build.py`, `build/clients/agy.py`, and `generate_agy_dist` in `build/marketplace.py`, which copies `dist/ida-agy` to `dist/plugins/ida`; `read`) build `plugins/ida/manifest/hooks.agy.json`, `hooks/handlers.py`, `hooks/agy_tracer.py`, `CORE.md`, `agents/ida.md`, `skills/**` (with `ida:` prefixes stripped), and `rules/*.md` (including `talking-to-the-user.md`) into `dist/ida-agy` and `dist/plugins/ida` (consolidated Wave 2 file placement `inferred` until built and observed).
  - **OpenClaw**: `build/build.py` (`_render_manifests`) loads `manifest/hooks.<client>.json` strictly with no cross-client fallback, and `build/clients/openclaw.py` writes `hooks/hooks.json` only when `manifests.get("hooks")` is present (`read`). Because `plugins/ida` omits `manifest/hooks.openclaw.json`, `dist/ida-openclaw` and `dist/openclaw/ida` ship **zero `hooks/hooks.json`** (registering zero hooks on OpenClaw, while delivering `rules/*.md` including `talking-to-the-user.md`, all 27 `skills/`, and `agents/ida.md`; `inferred` until built and observed). OpenClaw sessions rely on MCP `verify_claims` and instructions rather than unverified Claude-format blocking hooks.
- **Leakage**:
  - Within sessions running `plugins/ida` with `HEARSAY_URL` set, `PreToolUse` merges session-wide across subagents (`read`: [`specs/agents/hook-enforcement-surface.md`](../agents/hook-enforcement-surface.md)), which is intentional so any root or subagent call to an outbound channel send tool is gated while non-send subagents are unaffected; generic final-segment suffixes (`reply`, `post_message`, `update_message`, `request_decision`) remain an accepted trade-off against hardcoding MCP server prefixes.
  - `hydrate` and `Stop` are strictly root-only (`agent_id` + `_is_subagent_conversation`, `observed` on Claude Code 2.1.352 and live `agy` transcripts).
  - OpenClaw receives zero hooks (no accidental `PreToolUse`/`Stop` leakage onto an unverified hook runtime).
  - Bare polecat workers load zero plugins; crew containers load `plugins/ida` hooks for tracing/staleness while `SessionStart` omits `CORE.md` per [`specs/agents/startup-core-routing.md`](../agents/startup-core-routing.md).
- **Placement**: Consolidating all universal rules, skills, trimmed `CORE.md`, additive `agents/ida.md`, merged `userConfig`, and root-only hooks into `plugins/ida` gives operators one install unit and one configuration surface across Claude Code and `agy`, with `HEARSAY_URL` cleanly controlling outbound adjudication, while keeping Claude-only Telegram transports separate and OpenClaw hook-free.

### Consequences

- Good: one universal `plugins/ida` plugin replaces four (`crew`, `ida`, `ida-hooks`, `tools`) with one `userConfig` block and zero default/fallback config variables.
- Good: gateway-protected `HEARSAY_URL` endpoints work seamlessly via `CF_ACCESS_CLIENT_ID` / `CF_ACCESS_CLIENT_SECRET`, and console turns that already completed a clean 4-lens `verify_claims` avoid duplicate `Stop` adjudication latency.
- Good: trimmed `CORE.md` stops injecting mandatory `/reify` orchestration into non-Ida base-layer sessions, while `agents/ida.md` retains full Serious-persona orchestration.
- Good: omitting `hooks.openclaw.json` prevents unverified blocking hooks from running on OpenClaw while preserving full rule/skill/persona delivery there.
- Bad: disabling outbound claim-check hooks on a host now means leaving `HEARSAY_URL` unset (or overriding it per surface) rather than toggling a separate `ida-hooks` plugin; OpenClaw sessions receive neither prompt hydration nor hook-layer tracing; and turns without a clean 4-lens `verify_claims` still pay one synchronous `/adjudicate` call (up to 120s) when `HEARSAY_URL` is set.
- **What would show this decision wrong**: subagents firing `hydrate` or `Stop`; `_call_adjudicate` sending partial/default Cloudflare headers or failing on protected gateways when both vars are set; `stop_handler` running duplicate `/adjudicate` after a clean 4-lens `verify_claims` with no later tool call (or falsely skipping `/adjudicate` when a tool call followed `verify_claims` or fewer than 4 lenses ran); `dist/ida-openclaw` shipping `hooks/hooks.json`; or `HEARSAY_URL` unset/outage deadlocking delivery.

## History

- **2026-12-28**: Initial decision introducing standalone `plugins/ida-hooks`, fixing `agy` `Stop` and subagent isolation in `lib/hooks/dispatch.py`, and removing in-process claim-checking from `plugins/ida-telegram` (superseding [ADR 0010](0010-unified-reply-and-handover-checking.md)).
- **2026-12-31**: Collapsed `plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools` into one universal `plugins/ida` plugin (keeping Claude-only Telegram plugins separate) with root-only hooks (`hydrate`, passive tracers, `SessionStart` with trimmed `CORE.md`, and outbound `PreToolUse`/`Stop`), merged `userConfig` (six settings, zero fallbacks), `CF-Access-Client-Id`/`CF-Access-Client-Secret` forwarding in `_call_adjudicate`, clean 4-lens `verify_claims` transcript fast-path in `stop_handler`, and zero OpenClaw hooks (`hooks.openclaw.json` omitted).
