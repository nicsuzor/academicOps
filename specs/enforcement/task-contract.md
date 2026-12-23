---
id: enforcement-task-contract
title: The Work-Unit Contract
type: spec
status: ready
tags: [enforcement, framework-architecture, verification]
---

# The Work-Unit Contract

This contract governs one unit of work across every execution surface (interactive session, subagent, or isolated polecat container), whether tracked as a knowledge-base task (from `claim_task` to `release_task`) or as a GitHub issue in its owning software repository.

## Core contract

- **Authoritative completion record (tracker split):** personal and academic work -- and owner-directed whole-framework auditing, which is the owner's own knowledge-base work -- are tracked and completed in the personal knowledge base (PKB) task graph. Software work completes in its owning repository's GitHub issue; GitHub issues are the audit's output once the solution is determined. A prose "done" that never transitions the governing tracker record (PKB task state or GitHub issue/PR state) is invalid; enforcement binds to the claim act regardless of session class.
- **Unified deliverable:** any repo-scoped task (including composite tasks with children) returns **verification evidence per its composed workflow and an output URL** given in the release summary -- one deliverable per claimed task, not per-child PR sprays.
- **Task body as live checklist:** a task body holds no history or meta-commentary; items are ticked in place only on direct primary evidence of each item, leaving unfinished items unticked with their stated limit.
- **Boundary check (reconciliation):** work is asynchronous, and **reconciliation** (not `release_task`) is the boundary check. It checks acceptance criteria for formal compliance from the record alone (never re-running or re-reviewing the work). A crew coordinator runs [`wf-reconcile`](../../plugins/crew/skills/library/workflows/wf-reconcile.md) (with PKB, GitHub, and trace access) on demand, after an absence, or before a briefing, with **no recurring schedule implied** (a recurring schedule requires the owner's explicit request). For work recorded in a GitHub issue, reconciliation inspects the GitHub issue, linked PRs, commits, or releases (matched by URL, repository, title, summary, or commits when public-repo rules omit task IDs), and run/event or trace records against the issue's acceptance criteria, routing follow-on or fix issues via [`/q`](../../plugins/crew/skills/q/SKILL.md) (adding no new launch mechanism).
- **Terminal states and server predicate floor:** legal PKB terminal states include `done`, `partial` ([partial-work spec](../polecat/spec-partial-work-tight-loop-delivery.md)), `failed`, and `cancelled`; `partial` is reserved strictly for unfinished worker acceptance items, never waiting on user-side post-release actions. Server-side validation on `release_task` checks required completion-claim fields for presence on tasks created after the check shipped; formal compliance and silent abandonment are checked post-hoc by reconciliation.

## Execution surface boundary: `/pull` vs `polecat`

- **Premise and composition precede claim:** [`/q`](../../plugins/crew/skills/q/SKILL.md) places personal, academic, and owner-directed whole-framework audit work in the PKB and software work in the owning repository's GitHub Issues (once the solution is determined), situated under governing component or initiative parents. [`/reify`](../../plugins/crew/skills/reify/SKILL.md) composes the workflow onto a single combined body before dispatch. Dispatch surfaces trust the task contract rather than re-judging its premise.
- **Claim at launch:** dispatches whose loss would matter beyond the session record a launch-time claim (who, session, surface, timestamp) before the worker starts so dead-on-arrival launches are distinguishable from unclaimed tasks. Read-only lookups and probes are exempt.
- **Interactive / `/pull` workers:** sessions with the `crew` plugin installed claim PKB tasks via `claim_task` (or track software deliverables against the owning repository's GitHub issue), execute the composed workflow, and run [`/dump`](../../plugins/crew/skills/dump/SKILL.md) at exit to call `release_task` (for PKB tasks) with the evidence. PR-producing workers open a draft PR and release `done` (never `review`) once local checks pass; any subsequent review or merge stage follows the composed workflow.
- **Isolated `polecat` containers:** tasks requiring repo code edits, sweeping greps, or test suites run in isolated polecat containers with no PKB access (what the container carries is defined in [the polecat system spec](../polecat/polecat-system.md)). A polecat worker receives the reified instructions as its prompt, runs neither `claim_task` nor `/pull`/`/dump`, completes software deliverables against the owning repository's GitHub issue/PR, and hands back via its final output message, which stays in polecat's run and event store; nothing is appended to a PKB task body.
- **Task creation & parent rollup:** one session claims one outer task (plus same-session subtasks only when required to finish); out-of-session follow-ups route through `/q` under the governing parent (linked via `needs` in the PKB or native GitHub sub-issue/blocking edges for software repositories). Composite PKB parents with substantive criteria move to `ready` for explicit sign-off once all children reach `done`.
