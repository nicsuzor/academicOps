# Specs Index

## Architecture

- [VISION.md](VISION.md) -- what the framework is for and the design principles every change is judged against.
- [ARCHITECTURE.md](ARCHITECTURE.md) -- repository layout, plugin boundaries, hook set, build stages.
- [build-and-install.md](build-and-install.md) -- local install and release pipeline.
- [transcript-pipeline.md](transcript-pipeline.md) -- session-transcript ingestion, normalization, and output.
- [observability/observability.md](observability/observability.md) -- cross-surface OTel correlation, span invariants, stateless MCP caller tracing, and telemetry failure surfacing.
- [glossary.md](glossary.md) -- canonical glossary of defined technical terms that agents must never use loosely.
- [decisions/INDEX.md](decisions/INDEX.md) -- architectural decision records (MADRs).
- [meta/doc-taxonomy.md](meta/doc-taxonomy.md) -- the five document kinds and where each lives.
- [meta/writing-specs.md](meta/writing-specs.md) -- the spec template and the rules every spec follows.
- [meta/architectural-decision-records.md](meta/architectural-decision-records.md) -- MADR authoring standard and lifecycle.
- [meta/naming-and-decisions.md](meta/naming-and-decisions.md) -- task naming, filename standards, and graph-relationship decision representation.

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

- [polecat/polecat-system.md](polecat/polecat-system.md) -- disposable worker containers, baked read-only plugin build, `dispatch`/`debug` boundary, and image staleness contract.
- [polecat/spec-partial-work-tight-loop-delivery.md](polecat/spec-partial-work-tight-loop-delivery.md) -- the five-clause `partial` discriminator and draft-PR tight-loop delivery contract.

## Telegram

- [telegram/mini-app-dashboard-integration.md](telegram/mini-app-dashboard-integration.md) -- operator bridge contract over `/api/app/*`: auth perimeter, monotonic SSE stream, 300s fail-closed permission gate, and session steering.
- [telegram/shared-telegram-channel.md](telegram/shared-telegram-channel.md) -- unified Telegram transport: single-consumer polling, Rich Messages, HTML Widgets, voice mirroring, confirmed async `ask_user` delivery, and timeout invariants.
- [telegram/threaded-conversations.md](telegram/threaded-conversations.md) -- four-step forum-topic routing, restart persistence, General `#1` protection, and `threads.json`-backed `list_threads`.

## Tools

- [tools/diagram-pkb-graphs.md](tools/diagram-pkb-graphs.md) -- cross-repo contract (`mem`, `overwhelm-dashboard`, `tools:diagram`) for layered Excalidraw PKB maps: procedure, layout, kind/state encoding, weight-to-width scale, and badges.

## Workflows

- [workflows/workflow.md](workflows/workflow.md) -- the four-stage pipeline (capture, expand, reify, dispatch), Macro/Meso/Micro altitude split, template composability, and four-step enforcement loop.
- [workflows/default-planning.md](workflows/default-planning.md) -- cross-repo planning boundary: `academicOps` spec+code PRs into `dev`, small-change short path, and PKB task-graph plans elsewhere.
- [workflows/graph-valuation.md](workflows/graph-valuation.md) -- canonical valuation contract: three-purpose edges, single-injection `parent` inheritance, deadline classes, retirement on statement, and weekly attention budget.
- [workflows/pr-lifecycle.md](workflows/pr-lifecycle.md) -- `bundle/*` feature-branch consolidation, donor-PR closure, and pre- vs post-approval review contract.
- [workflows/reconcile.md](workflows/reconcile.md) -- architectural constraints for GitHub ↔ PKB task-graph reconciliation and the release-path reverse boundary.
- [workflows/research-decomposition.md](workflows/research-decomposition.md) -- research domain primitives, hard `ethics -> data-collection` gate, five research lenses, and Seedling vs Forest modes with MVC.
