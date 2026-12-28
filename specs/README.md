# Specs Index

Overview of the repository and its six plugins: [`README.md`](../README.md). Contributor and agent rules: [`AGENTS.md`](../AGENTS.md) and [`.agents/CORE.md`](../.agents/CORE.md).

## Architecture

- [VISION.md](VISION.md) -- what the framework is for, what it comprises, and the design principles every change is judged against.
- [FRAMEWORK-CHANGE.md](FRAMEWORK-CHANGE.md) -- process for carrying repository and enforcement changes from ask to reviewed merge, adding components, and live-agent tuning.
- [build-and-install.md](build-and-install.md) -- branch topology (`main` distribution, `dev` source, pre-release lines), PR protection, automated release publishing, and stray-PR retargeting.
- [observability/observability.md](observability/observability.md) -- cross-surface OTel correlation, span invariants, stateless MCP caller tracing, and telemetry failure surfacing.
- [meta/doc-taxonomy.md](meta/doc-taxonomy.md) -- what goes in which document, when to add one, and which source wins.

## Decisions

Choices between real alternatives whose reasons someone may need again. When to write one: [documentation guide](meta/doc-taxonomy.md#before-adding-a-document).

- [decisions/0007-template-only-workflow-composition.md](decisions/0007-template-only-workflow-composition.md) -- workflows are assembled only from template files.
- [decisions/0009-reverse-reify-and-reviewed-task-plans.md](decisions/0009-reverse-reify-and-reviewed-task-plans.md) -- how tasks are placed, cut, and reviewed before they are created.
- [decisions/0011-receivers-send-back-unfaithful-briefs.md](decisions/0011-receivers-send-back-unfaithful-briefs.md) -- agents check a brief before acting on it, and why the build puts that check first.
- [decisions/0012-remove-ida-pkb-search-tool-grants.md](decisions/0012-remove-ida-pkb-search-tool-grants.md) -- which tools Ida gets, and why.
- [decisions/0015-reference-instructions-by-function.md](decisions/0015-reference-instructions-by-function.md) -- the standard for writing instructions.
- [decisions/0016-composition-uses-the-brief-only-to-select-workflows.md](decisions/0016-composition-uses-the-brief-only-to-select-workflows.md) -- tasks are created first, then given their steps.
- [decisions/0017-two-ida-receipt-checking-chain.md](decisions/0017-two-ida-receipt-checking-chain.md) -- why every message to the user passes two Idas.
- [decisions/0027-ida-hooks-outbound-claim-check.md](decisions/0027-ida-hooks-outbound-claim-check.md) -- why outbound claim checks are a separate plugin.

## Agents

- [agents/prompt-hydration.md](agents/prompt-hydration.md) -- synchronous `hydrate` hook-to-MCP contract for user prompts in interactive sessions.
- [agents/startup-core-routing.md](agents/startup-core-routing.md) -- workspace startup files and plugin-scoped `SessionStart` `CORE.md` injection contract.
- [agents/mcp-server-instructions.md](agents/mcp-server-instructions.md) -- owned MCP server instruction/resource namespaces, tight-coupling and fail-fast YAML rules, and unsupported harness features.
- [agents/hook-enforcement-surface.md](agents/hook-enforcement-surface.md) -- hook event mapping, dispositions, and verified client boundaries for Claude Code and Antigravity (`agy`).
- [agents/agy-headless.md](agents/agy-headless.md) -- headless `agy` worker profile, sandboxing, and build-time tool translation rules.

## Enforcement

- [enforcement/evidence-contract.md](enforcement/evidence-contract.md) -- what counts as established between agents, and where claims are checked on each surface.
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
