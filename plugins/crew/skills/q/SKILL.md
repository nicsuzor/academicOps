---
name: q
description: Capture natural-language asks and situate them on the PKB task graph or repository GitHub Issues under governing parents, reversing mid-flight asks, consolidating same-session steps, and reviewing the task plan before minting. Exclude workflow composition (use /reify), starting workers, or expanding objectives into sub-objectives (use /decompose).
---

# /q -- Strategic Intake & Graph Placement

Situate asks on the right tracker: parented, connected, consolidated, and reviewed before creation. Answer in-turn questions directly without queueing tasks. Defer PKB CRUD, field, edge, status, and conversion mechanics to `pkb://instructions`, `pkb://guides/task-graph`, and `pkb://guides/capture`.

## Route, Search, and Consolidate

- **Tracker boundary**: Route personal and academic tasks to the PKB (`parent`, `depends_on`/`needs`, parent-only `serves`), and software-repository tasks, bugs, and parked backlogs to the owning repository's GitHub Issues using native GraphQL `addSubIssue` and `addBlockedBy` edges. Stage cross-cutting or pre-approval deliberations in a private repository before minting scrubbed public-repository issues (`data-boundaries`).
- **Search first**: Search open and completed tasks or issues with the verbatim ask and source IDs before minting anything. Extend an open match instead of duplicating; reopen a closed item only for the same deliverable (replacing `## Acceptance` with one current list), otherwise mint a linked successor under the governing parent.
- **Consolidate to single-session units**: Fold steps one executor finishes in one session on one surface (same repository, branch, and privilege boundary) into `- [ ]` subtasks inside one task or issue. Split only across distinct repositories, privilege or host boundaries, author versus independent reviewer, empirical `probe` blockers, or multi-session scope. Skip tasks adding no concrete deliverable or decision. Leave status routing to `pkb://guides/task-graph` and `polecat://guides/dispatch`; never assign a task to the user or word it as needing them (`exercise-authority`).

## Reverse Reify and Stop-at-Fork

- **Mid-flight asks**: When an ask enters after initial work already happened (such as reviewing or shipping an existing draft), never mint an unanchored leaf task. Locate or reconstruct the governing parent, audit the parent backbone workflow's upstream stage invariants against existing durable artifacts, and insert open prerequisites for any unmet upstream invariants before the requested stage. Cite already-completed work as committed pointers; never mint retroactive closed stubs.
- **Dependent-branch stop-at-fork**: Stop task expansion on the dependent branch at unresolved decision forks, external waits, or reserved-action gates (`exercise-authority`), while independent non-dependent work continues. Never create tasks or acceptance items that only wait on replies, access, or approval, never create "present reviewed plan for decision" placeholders, and never pre-mint post-fork implementation tasks before the decision settles. Record any reserved decision on the task preparing or hitting the gate (or on the governing parent when stopped before any child runs) as `exercise-authority` directs. Review tasks promise only emitting their verdict; the dispatcher routes any `REVISE` follow-on tasks.

## Authority and Headless Intake

- Record commitments violating affordable loss as a decision record with a recommendation. Keep competing options inside one scoping task or ADR, and model empirical unknowns as `probe` blockers.
- For email or mobile capture, read full threads, attachments, and reachable links first (note unreachable sources; never mint tasks to read one). Discard `noise`, fold `reference` into existing notes/tasks, turn `opportunity` (mail serving a goal the user has recorded, never an outside deadline or request alone) into a single decision record with options and a recommendation, capture `action`/drafts, and leave uncertain items untouched.

## Task Body Contract and Pre-Mint Review

Write verb-led titles and intake sections per `pkb://guides/task-graph` (`## Goal`, `## Context` only for undiscoverable inputs, committed upstream pointers, or quoted approvals, `## Acceptance` with executor deliverables and judgment-worded guards, and `## Output` per `polecat://guides/dispatch`). Never write `## Instructions` or `## Appendix: Sources`; obtain any needed workflow steps from `bayard` first (passing durable upstream artifact pointers and any unmet stage flags, never asking `bayard` to inspect subject files).

**Pre-mint review (one per tracker-write batch)**: Before calling task or issue creation tools, obtain one independent in-session review of the assembled task plan (never as a tracked task itself, preventing recursion). Scale depth to plan size and check: (a) right tracker and privacy boundary, (b) governing parent and any missed Reverse Reify upstream stages (zero retroactive closed stubs), (c) same-session, same-surface steps folded into checklists, and (d) every task immediately actionable or cleanly blocked by an actionable agent task, with zero waiting or post-fork placeholders. Revise until the review passes, then create the tasks or issues and report each ID or URL, title, and governing parent.
