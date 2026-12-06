# Specs Index

## Architecture

- [VISION.md](VISION.md) -- what the framework is for and the design principles every change is judged against.
- [ARCHITECTURE.md](ARCHITECTURE.md) -- repository layout, plugin boundaries, hook set, build stages.
- [build-and-install.md](build-and-install.md) -- local install and release pipeline.
- [transcript-pipeline.md](transcript-pipeline.md) -- session-transcript ingestion, normalization, and output.
- [observability/observability.md](observability/observability.md) -- cross-surface observability and correlation across the task graph, trace store, container runtime, and session log archive.
- [observability/decision-trace.md](observability/decision-trace.md) -- agent-assisted Phoenix querying, built-in token spend audits, and session outlines.
- [observability/telemetry-failure-surfacing.md](observability/telemetry-failure-surfacing.md) -- surfacing telemetry configuration failures, export refusals, and network errors across all emitters with session gating policy options.
- [meta/doc-taxonomy.md](meta/doc-taxonomy.md) -- the five document kinds and where each lives.
- [meta/writing-specs.md](meta/writing-specs.md) -- the spec template and the rules every spec follows.
- [meta/naming-and-decisions.md](meta/naming-and-decisions.md) -- task naming, filename standards, and graph-relationship decision representation.
- [glossary.md](glossary.md) -- canonical glossary of defined technical terms that agents must never use loosely.

## Agents

- [agents/ida-interaction-rules.md](agents/ida-interaction-rules.md) -- Face-Ida/Sub-Ida twin routing, closed-loop tracked delivery, and console/Telegram channel presentation boundaries.
- [agents/james.md](agents/james.md) -- the supervisor: `worker`-vs-`polecat` routing and observability seam.
- [agents/prompt-hydration.md](agents/prompt-hydration.md) -- synchronous `search_the_pkb` hook-to-MCP contract for top-level `ida` user prompts.
- [agents/startup-core-routing.md](agents/startup-core-routing.md) -- workspace startup files and plugin-scoped `SessionStart` `CORE.md` injection contract.

## Enforcement

- [ENFORCEMENT-MAP.md](ENFORCEMENT-MAP.md) -- each axiom and the mechanisms that enforce it, in plain dot points.
- [enforcement/enforcement.md](enforcement/enforcement.md) -- enforcement theory: regulatory pyramid, options pass, escalation rules, and enforcement-map format.
- [enforcement/evidence-contract.md](enforcement/evidence-contract.md) -- cross-surface evidence contract, closed-record judicial review, hearsay gate, and verdict recorder.
- [enforcement/task-contract.md](enforcement/task-contract.md) -- work-unit contract (`claim_task` → `release_task`), task-server predicate floor, and `polecat` vs `/pull` boundary.
- [enforcement/auto-mode-classifier.md](enforcement/auto-mode-classifier.md) -- Claude Code auto-mode classifier mechanics, shared denial budget, and settings-scope deployment.
- [enforcement/user-rules.md](enforcement/user-rules.md) -- user-scoped PKB `type: rule` sourcing and `Axioms > Project > User` precedence.

## Polecat

- [polecat/polecat-system.md](polecat/polecat-system.md) -- one isolated container + isolated clone per invocation, with no plugins and no PKB access.
- [polecat/tmux-interactive-driving.md](polecat/tmux-interactive-driving.md) -- driving a polecat container interactively via tmux.
- [polecat/spec-partial-work-tight-loop-delivery.md](polecat/spec-partial-work-tight-loop-delivery.md) -- the `partial` terminal state and partial-work doctrine.
- [polecat/spec-base-ref-resolution.md](polecat/spec-base-ref-resolution.md) -- how `resolve_isolated_workspace()` picks the commit a worker's isolated clone diverges from.
- [polecat/spec-image-staleness-detection.md](polecat/spec-image-staleness-detection.md) -- detecting and surfacing a stale baked plugin payload against a bind-mounted workspace.
- [polecat/spec-observability.md](polecat/spec-observability.md) -- real-time monitoring across MCP and host-launcher dispatch surfaces.
- [polecat/spec-silent-failure-detection.md](polecat/spec-silent-failure-detection.md) -- launch preflight, exit-time task guard, durable `run.json` harvest, and immediate orphan detection for polecat workers.

## Telegram

- [telegram/mini-app-dashboard-integration.md](telegram/mini-app-dashboard-integration.md) -- operator bridge contract over `/api/app/*`: auth perimeter, monotonic SSE stream, 300s fail-closed permission gate, and session steering.
- [telegram/shared-telegram-channel.md](telegram/shared-telegram-channel.md) -- unified Telegram transport: single-consumer polling, Rich Messages, HTML Widgets, voice mirroring, confirmed async `ask_user` delivery, and timeout invariants.
- [telegram/threaded-conversations.md](telegram/threaded-conversations.md) -- four-step forum-topic routing, restart persistence, General `#1` protection, and `threads.json`-backed `list_threads`.

## Tools

- [tools/diagram-pkb-graphs.md](tools/diagram-pkb-graphs.md) -- how an agent using `tools:diagram` draws a PKB graph selection as a layered Excalidraw map: procedure, layout, kind and state encoding, weight-to-width scale, gap badges.

## Workflows

- [workflows/workflow.md](workflows/workflow.md) -- the four-stage pipeline (capture, expand, reify, dispatch), Macro/Meso/Micro altitude split, template composability, and four-step enforcement loop.
- [workflows/default-planning.md](workflows/default-planning.md) -- cross-repo planning boundary: `academicOps` spec+code PRs into `dev`, small-change short path, and PKB task-graph plans elsewhere.
- [workflows/graph-valuation.md](workflows/graph-valuation.md) -- canonical valuation contract: three-purpose edges, single-injection `parent` inheritance, deadline classes, retirement on statement, and weekly attention budget.
- [workflows/pr-lifecycle.md](workflows/pr-lifecycle.md) -- `bundle/*` feature-branch consolidation, donor-PR closure, and pre- vs post-approval review contract.
- [workflows/reconcile.md](workflows/reconcile.md) -- architectural constraints for GitHub ↔ PKB task-graph reconciliation and the release-path reverse boundary.
- [workflows/research-decomposition.md](workflows/research-decomposition.md) -- research domain primitives, hard `ethics -> data-collection` gate, five research lenses, and Seedling vs Forest modes with MVC.

## Future

Unbuilt designs -- see each file for what would need to exist before it ships.

- [future/session-insights-prompt.md](future/session-insights-prompt.md) -- the session-insights extraction contract.
- [future/session-insights-metrics-schema.md](future/session-insights-metrics-schema.md) -- the session-insights pipeline metrics definition.
