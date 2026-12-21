---
name: q
description: Capture natural-language asks and situate them on the task graph as repo-scoped tasks under governing parents, wiring value-chain links on parents and consolidating similar work. Exclude workflow composition (use /reify), starting workers, or expanding objectives into sub-objectives.
allowed-tools: [Skill, mcp__pkb__*, mcp__work__*, mcp__ops__*, mcp__home__*]
---

# /q -- Strategic Intake & Graph Placement

Situate personal and domain asks on the task graph: parented, connected, and valued. Answer in-turn questions directly without queueing tasks. Defer PKB CRUD, field, edge, status, and conversion mechanics to `pkb://instructions`, `pkb://guides/task-graph`, and `pkb://guides/capture`.

- **Personal/domain PKB boundary**: The PKB holds only the user's personal and domain work, notes, and plans. For software-development repositories, never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry): track tasks, bugs, roadmaps, and deferred ideas in GitHub Issues (and PR threads/reviews), durable architectural decisions in `docs/decisions/` (MADR), living contracts in `specs/`, cross-harness rules in concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`), and ephemeral plans/scratchpads in native harness local/session state (never `~/.claude/projects/*/memory/`).

## Search and Consolidate

- **Search first**: Search open and completed tasks with the verbatim ask and source IDs before minting anything.
- **Consolidate or reopen**: Extend an open matching task instead of duplicating. Reopen a closed task only for the same deliverable (replacing `## Acceptance` with one current list); otherwise mint a linked successor under the governing parent. Mark already-shipped deliverables `done` once the user is informed.
- **Mint under governing parents**: Place one single-session personal/domain task under its enduring component or initiative parent (one task per repo for personal/domain work, sequenced by dependency, with value-chain links only on the shared parent; add a dependent delivery task when channel reporting is required). Skip tasks adding no concrete deliverable or decision. Leave task status routing to `pkb://guides/task-graph` and `polecat://guides/dispatch`; never assign a task to the user or word it as needing them (`exercise-authority`).

## Authority and Headless Intake

- Record commitments violating affordable loss as a decision record with a recommendation. Keep competing options inside one scoping task or ADR, and model empirical unknowns as `probe` blockers.
- For email or mobile capture, read full threads, attachments, and reachable links first (note unreachable sources; never mint tasks to read one). Discard `noise`, fold `reference` into existing notes/tasks, turn `opportunity` (mail serving a goal the user has recorded, never an outside deadline or request alone) into a single decision record with options and a recommendation, capture `action`/drafts, and leave uncertain items untouched.

## Task Body Contract (Intake Only)

Write verb-led titles and intake sections per `pkb://guides/task-graph` (`## Goal`, `## Context` only for undiscoverable inputs or quoted approvals, `## Acceptance` with worker deliverables and judgment-worded guards, and `## Output` per `polecat://guides/dispatch`). Never write `## Instructions` or `## Appendix: Sources`; leave workflow composition to `bayard`. Report each task's ID, title, and governing parent.
