# Specs Index

Overview of the repository and its five plugins: [`README.md`](../README.md). Contributor and agent rules: [`AGENTS.md`](../AGENTS.md) and [`.agents/CORE.md`](../.agents/CORE.md).

## Architecture

- [VISION.md](VISION.md) -- what the framework is for, what it comprises, and the design principles every change is judged against.
- [FRAMEWORK-CHANGE.md](FRAMEWORK-CHANGE.md) -- process for carrying repository and enforcement changes from ask to reviewed merge, adding components, and live-agent tuning.
- [build-and-install.md](build-and-install.md) -- branch topology (`main` distribution, `dev` source, pre-release lines), PR protection, automated release publishing, and stray-PR retargeting.
- [observability/observability.md](observability/observability.md) -- cross-surface OTel correlation, span invariants, stateless MCP caller tracing, and telemetry failure surfacing.
- [meta/doc-taxonomy.md](meta/doc-taxonomy.md) -- order of authority (user's words -> specs -> PKB design notes; instructions and code are leads), the four document kinds, and where workflows (PKB store seeded from `plugins/crew/skills/library/workflows/`), specs, and docs live.
- [decisions/0001-proven-hearsay-checks-on-handbacks.md](decisions/0001-proven-hearsay-checks-on-handbacks.md) -- MADR replacing the client-side hook engine with thin adapters that check user-facing replies against an external service.
- [decisions/0002-telegram-group-channel.md](decisions/0002-telegram-group-channel.md) -- MADR for adding a dedicated minimal Telegram-group channel plugin for MCP event push.
- [decisions/0003-claude-code-native-otel-correlated-tracing.md](decisions/0003-claude-code-native-otel-correlated-tracing.md) -- MADR enabling collector-routed, full-text correlated Claude Code native OTel tracing.
- [decisions/0004-divert-main-prs-and-honour-dispatched-base.md](decisions/0004-divert-main-prs-and-honour-dispatched-base.md) -- MADR keeping `dev` as the source branch and `main` as distribution only.
- [decisions/0005-biodynamic-minimal-instructions.md](decisions/0005-biodynamic-minimal-instructions.md) -- MADR keeping startup instructions and always-loaded rules concise without hard byte limits.
- [decisions/0006-telegram-claim-check-ask-resolution.md](decisions/0006-telegram-claim-check-ask-resolution.md) -- MADR resolving `send_rich_message` claim-check `ask` from `reply_to`, explicit `ask`, or thread/chat history with a fail-closed proactive route.
- [decisions/0007-template-only-workflow-composition.md](decisions/0007-template-only-workflow-composition.md) -- MADR keeping constructed workflows strictly assembled from workflow template files via `bayard` and fixing lookup, publish, dispatch-config, and telemetry defects.
- [decisions/0008-reserved-decisions-reach-the-user-once.md](decisions/0008-reserved-decisions-reach-the-user-once.md) -- MADR giving reserved decisions one route to the user (the agent that speaks with them) and one recording procedure in `exercise-authority`.
- [decisions/0009-reverse-reify-and-reviewed-task-plans.md](decisions/0009-reverse-reify-and-reviewed-task-plans.md) -- MADR adding Reverse Reify for mid-flight asks, actionable single-session consolidation with stop-at-fork bounds, and independent in-session plan review before creating tasks on GitHub or in the PKB.
- [decisions/0010-unified-reply-and-handover-checking.md](decisions/0010-unified-reply-and-handover-checking.md) -- MADR (accepted for built scope; `edit_message` held) aligning `plugins/ida-telegram`'s `send_rich_message` to the `claims`-only contract, removing `0006`'s `ask`/`proactive`/`inbound_prompts` machinery, and failing visibly when `HEARSAY_URL` is unset (built); `edit_message` checking remains held and checker-down behaviour stays an open question reserved for the owner (superseding `0006`).
- [decisions/0011-receivers-send-back-unfaithful-briefs.md](decisions/0011-receivers-send-back-unfaithful-briefs.md) -- MADR: a receiving agent sends back a brief unfaithful to its ask or conflicting with the axioms, never one that covers only part of the ask (`do-one-thing`); includes the accepted and built amendment for Claude build-time injection into `crew-claude/agents/*.md` and `autoMode` tier cleanup, plus the accepted and built 2026-12-25 amendment verifying runtime prompt loading, prepending the receiver check at the top of the agent body, and aligning `p5` scoring to `do-one-thing.md:10`.
- [decisions/0012-remove-ida-pkb-search-tool-grants.md](decisions/0012-remove-ida-pkb-search-tool-grants.md) -- MADR: remove stale search, locate, discovery, listing, and prompt-retrieval grants (`pkb_search`, `pkb_locate`, and per the 2026-12-24 amendment `pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, `pkb_hydrate`) from `plugins/ida/agents/ida.md`, retaining named-record reads, `pkb_status`, and `hearsay_verify_claims` on Claude Code and OpenClaw while leaving `agy` instruction-governed (built), plus the accepted and built 2026-12-25 amendment narrowing `Agent` to the 6-agent session-wide allowlist of authorized plugin delegation targets (including `crew:worker`), awaiting post-build live verification and Step 10 review.
- [decisions/0013-parallel-topic-grouped-delegation-fan-out.md](decisions/0013-parallel-topic-grouped-delegation-fan-out.md) -- MADR: extend Ida's twin delegation guidance in `plugins/ida/agents/ida.md` so independent asks fan out in parallel to topic-grouped subagents while keeping tightly related or dependent work together (built).
- [decisions/0014-equivalent-tools-are-not-workarounds.md](decisions/0014-equivalent-tools-are-not-workarounds.md) -- MADR (accepted; built, pending Step 10 post-build review): state the job and safeguards rather than requiring one tool wherever equivalent authorized tools are available (#3972), preserving prohibitions on substitute scripts, guard bypasses, credential swaps, and silent local/cached fallbacks, and keeping universal axiom edits reserved to the owner.
- [decisions/0015-reference-instructions-by-function.md](decisions/0015-reference-instructions-by-function.md) -- MADR (accepted; built, Step 10 PASS): Option 2 (`rule` class) applying a reference-by-function modularization standard across `plugins/crew/manifest/auto-mode.json` and in-scope non-axiom instructions while leaving all 26 universal axioms under `plugins/crew/rules/` unchanged (4 owner candidates recorded), keeping concrete names only under 3 visible keep-exceptions, and preserving ADR 0014's boundary.
- [decisions/0016-composition-uses-the-brief-only-to-select-workflows.md](decisions/0016-composition-uses-the-brief-only-to-select-workflows.md) -- MADR (accepted; built): the composer uses a brief only to select workflows and composes every required step and no other; only placement (task intake, objective decomposition) creates tasks, and each is composed onto after placement and before dispatch; coordinators compose recurring jobs once and relay unchanged (reconciled with ADR 0017 locked-goal pass-through inside Ida sessions).
- [decisions/0017-two-ida-receipt-checking-chain.md](decisions/0017-two-ida-receipt-checking-chain.md) -- MADR (accepted; built, pending Step 10 review): single mode-free two-Ida receipt-checking chain for interactive `ida`-plugin sessions (replacing the retired dual-mode plan): face Ida asserts intent with the user's verbatim words attached, sub-Ida checks congruence and locks goal/criteria before delegating, sub-Ida checks incoming worker messages and returns a Summary and Argument, face Ida checks both on receipt and passes the summary on verbatim or sends it back (including accurate-but-poor summaries), the two Idas carry the claim-checking instructions (with no authority to write exclusions into other agents' instructions, per the 2026-12-25 owner clarification) and subagents route through sub-Ida, Telegram aligns with `telegram-ida` handling auth/format/fold only, and `nicsuzor/hearsay` defers plugin-governed sessions before or with the pre-release; Step 6 `PASS` approved Core plus Coordinating Readings 1 and 2 (PR #3962 comment `8058706753`).

## Agents

- [agents/prompt-hydration.md](agents/prompt-hydration.md) -- synchronous `hydrate` hook-to-MCP contract for top-level `ida` user prompts.
- [agents/startup-core-routing.md](agents/startup-core-routing.md) -- workspace startup files and plugin-scoped `SessionStart` `CORE.md` injection contract.
- [agents/mcp-server-instructions.md](agents/mcp-server-instructions.md) -- owned MCP server instruction/resource namespaces, tight-coupling and fail-fast YAML rules, and unsupported harness features.
- [agents/hook-enforcement-surface.md](agents/hook-enforcement-surface.md) -- hook event mapping, dispositions, and verified client boundaries for Claude Code and Antigravity (`agy`).
- [agents/agy-headless.md](agents/agy-headless.md) -- headless `agy` worker profile, sandboxing, and build-time tool translation rules.

## Enforcement

- [enforcement/evidence-contract.md](enforcement/evidence-contract.md) -- cross-surface evidence contract, closed-record judicial review, and claim checks at user-facing boundaries.
- [enforcement/task-contract.md](enforcement/task-contract.md) -- work-unit contract: PKB tasks and GitHub-issue work, reconciliation as the boundary check, and isolated worker-container vs interactive task-claim boundary.
- [enforcement/auto-mode-classifier.md](enforcement/auto-mode-classifier.md) -- Claude Code auto-mode classifier mechanics, shared denial budget, and settings-scope deployment.
- [enforcement/axioms-ownership.md](enforcement/axioms-ownership.md) -- single canonical source (`plugins/crew/rules/`), delivery surfaces, and fail-fast build/sync rules for universal axioms.

## Polecat

- [polecat/polecat-system.md](polecat/polecat-system.md) -- disposable worker containers, baked read-only plugin build, `dispatch`/`debug` boundary, and image staleness contract.
- [polecat/spec-partial-work-tight-loop-delivery.md](polecat/spec-partial-work-tight-loop-delivery.md) -- the five-clause `partial` discriminator and draft-PR tight-loop delivery contract.

## Telegram

- [telegram/mini-app-dashboard-integration.md](telegram/mini-app-dashboard-integration.md) -- operator bridge contract over `/api/app/*`: auth perimeter, monotonic SSE stream, 300s fail-closed permission gate, and session steering.
- [telegram/shared-telegram-channel.md](telegram/shared-telegram-channel.md) -- unified Telegram transport: single-consumer polling, Rich Messages, HTML Widgets, voice mirroring, confirmed async `ask_user` delivery, and timeout invariants.
- [telegram/threaded-conversations.md](telegram/threaded-conversations.md) -- four-step forum-topic routing, restart persistence, General `#1` protection, and `threads.json`-backed `list_threads`.
- [telegram/telegram-group-channel.md](telegram/telegram-group-channel.md) -- lightweight shared-group Telegram channel plugin for pushing MCP server events into local sessions.
