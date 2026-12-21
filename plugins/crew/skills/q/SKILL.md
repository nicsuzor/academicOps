---
name: q
description: Capture natural-language asks and situate them on the task graph as repo-scoped tasks under governing parents, wiring value-chain links on parents and consolidating similar work. Exclude workflow composition (use /reify), starting workers, or expanding objectives into sub-objectives.
allowed-tools: [Skill, mcp__pkb__*, mcp__work__*, mcp__ops__*, mcp__home__*]
---

# /q -- Strategic Intake & Graph Placement

Situate asks on the task graph: parented, connected, and valued. Answer in-turn questions directly without queueing tasks. Defer PKB schema, field, edge, and conversion mechanics to `pkb://guides/task-graph`, `pkb://guides/capture`, and PKB server instructions.

## Search and Consolidate

- **Search first**: Search open and completed tasks (`include_done: true`) with the verbatim ask and source IDs before minting anything.
- **Consolidate or reopen**: Extend an open matching task instead of duplicating. Reopen a closed task only for the same deliverable (replacing `## Acceptance` with one current list); otherwise mint a linked successor under the governing parent. Mark already-shipped deliverables `done` once the user is informed.
- **Mint under governing parents**: Place one single-session task under its enduring component or initiative parent (one task per repo, sequenced via `needs`, with `serves` only on the shared parent; separate delivery task via `needs` when channel reporting is required). Skip tasks adding no concrete deliverable or decision.
- **Status and chains**: Run groundwork first: `queued` for ready agent work, `ready`/`inbox` for held items, and `review` (`assignee: "user"`) only with a reasoned recommendation at an unapproved boundary or user hold. Dispatch multi-stage chains (`human-decision`, `direct-mutation`, or `code-pr` only when a composed workflow warrants a PR and review chain) asynchronously and catch up via the PKB feed and task list with zero polling.

## Authority and Headless Intake

- Flag commitments violating affordable loss as a priority ask. Keep competing options inside one scoping task or ADR, and model empirical unknowns as `probe` blockers.
- For email or mobile capture, read full threads, attachments, and reachable links first (note unreachable sources; never mint tasks to read one). Discard `noise`, fold `reference` into existing notes/tasks, turn `opportunity` into a single `review` decision record with options and a recommendation, queue `action`/drafts, and leave uncertain items untouched.

## Task Body Contract (Intake Only)

Write verb-led titles and `## Ask` (exact user words with message IDs), `## Goal` (single-session end state), `## Acceptance` (worker deliverables before `done`, judgment-worded guards), and `## Output` (durable GitHub or PKB destination, never `scratch`). Never write `## Instructions` or `## Appendix: Sources`; leave workflow composition to `bayard`. Report each task's ID, title, and governing parent.
