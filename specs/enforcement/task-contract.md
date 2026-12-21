---
id: enforcement-task-contract
title: The Work-Unit Contract
type: spec
status: ready
tags: [enforcement, framework-architecture, verification]
---

# The Work-Unit Contract

Operative from `claim_task` to `release_task`, this contract governs one claimed unit of work across every execution surface (interactive session, subagent, or isolated polecat container).

## Core contract

- **Single source of truth:** the PKB task graph is the sole authoritative completion record. A prose "done" that never transitions task state is invalid; enforcement binds to the claim act regardless of session class.
- **Unified deliverable:** any repo-scoped task (including composite tasks with children) returns **independent-verification evidence and an output URL** written to the shared task record -- one deliverable per claimed task, not per-child PR sprays.
- **Task body as live checklist:** a task body holds no history or meta-commentary; items are ticked in place only on direct primary evidence of each item, leaving unfinished items unticked with their stated limit.
- **Primary enforcement point (`release_task`):** releasing `done` requires verification evidence bound to artifact state meeting the [evidence contract](evidence-contract.md). Legal terminal states include `done`, `partial` ([partial-work spec](../polecat/spec-partial-work-tight-loop-delivery.md)), `failed`, and `cancelled`; `partial` is reserved strictly for unfinished worker acceptance items, never waiting on user-side post-release actions.
- **Task-server predicate floor:** server-side validation checks required completion-claim fields for presence on tasks created after the check shipped; the contract is only as strong as that floor. Silent abandonment is caught post-hoc by task-graph reconciliation.

## Execution surface boundary: `/pull` vs `polecat`

- **Premise and composition precede claim:** [`/q`](../../plugins/crew/skills/q/SKILL.md) situates repo-scoped tasks under governing component or initiative parents, and [`/reify`](../../plugins/crew/skills/reify/SKILL.md) composes the workflow onto a single combined task body before dispatch. Dispatch surfaces trust the task contract rather than re-judging its premise.
- **Claim at launch:** dispatches whose loss would matter beyond the session record a launch-time claim (who, session, surface, timestamp) before the worker starts so dead-on-arrival launches are distinguishable from unclaimed tasks. Read-only lookups and probes are exempt.
- **Interactive / `/pull` workers:** sessions with the `crew` plugin installed claim via `claim_task`, execute the composed workflow, and run [`/dump`](../../plugins/crew/skills/dump/SKILL.md) at exit to update the task body with a `premise-check` report and call `release_task`. PR-producing workers open a draft PR, record branch and `pr_url`, and release `done` (never `review`) once local checks pass; independent review marks the PR ready.
- **Isolated `polecat` containers:** tasks requiring repo code edits, sweeping greps, or test suites run in isolated polecat containers with no plugins and no PKB access. A polecat worker receives the reified instructions as its prompt, runs neither `claim_task` nor `/pull`/`/dump`, and hands back via its final output message, which the polecat service writes to the task record on container reap.
- **Task creation & parent rollup:** one session claims one outer task (plus same-session subtasks only when required to finish); out-of-session follow-ups route through the custodian under the governing parent linked via `needs`. Composite parents with substantive criteria move to `ready` for explicit sign-off once all children reach `done`.

## Task graph lifecycle and scoping

- **Status flow:** main flow is `inbox` -> `ready` -> `queued` -> `in_progress` -> (`review` | `partial` | `done`); side states are `paused`, `someday`, `cancelled`, and `failed`. Legacy states (`draft`, `active`, `closed`, `merge_ready`, `blocked`) are not used.
- **Computed blocking:** `inbox` is the default for new tasks; graduation to `ready` is computed once decomposed to a leaf with hard `depends_on` resolved. Blocking is computed (`is_blocked`), never stored; external waits are modelled as `depends_on` edges.
- **One session, one job:** a task describes one bounded job an agent finishes in one session, never ongoing responsibility to keep state correct. Longer-term targets are split into session-sized tasks.
- **Child only when same-session:** create a child task only when it must finish inside the same session to satisfy the parent. Follow-on work revealed by a task's output (such as a fix found by a review) is not a child of the discovering task; route task creation through the graph-custodian role.
- **Meaning of `done`:** `done` means each element required by the task's single-session workflow scope is satisfied -- never waiting on merge tracking (unless the task itself tracks landing), post-release installation, or user deployment. Completed groundwork awaiting a human decision uses `review` assigned to the user; tasks whose sole deliverable is an approved permanent knowledge document may be deleted once approved so search stays clean.
