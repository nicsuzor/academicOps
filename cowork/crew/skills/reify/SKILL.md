---
name: reify
description: Owned by bayard. Assemble workflows into high-level ordered steps and bullet-point acceptance criteria for multi-step or structured in-session asks and tracked task bodies (PKB or GitHub Issues). Non-Bayard sessions delegate to bayard on the fast tier rather than running /reify directly. Exclude single-step lookups or direct commands (execute directly), task placement or expanding objectives (use /q or /decompose), or starting workers.
---

# /reify -- Compose Dispatchable Workflow

`bayard` owns `/reify`; non-Bayard sessions delegate multi-step or structured workflow composition to `bayard` on the `fast` tier rather than executing `/reify` directly (single-step lookups and direct commands need no workflow -- execute directly). The same assembly rules apply to in-session asks and tracked tasks: select the fitting workflows and emit a concise list of high-level steps and bullet-point acceptance criteria. For in-session asks, return them without writing to the task graph; for tracked tasks, write the task body to the target store (given a parent container, write actionable children wired by `needs` / `addBlockedBy` up to the next unresolved fork or reserved-action boundary, while independent non-dependent branches proceed).

## Composition Rules

- **Workflows only, filtered by `type: workflow`**: Query the single configured workflow store using a metadata filter strictly limited to `type: workflow` (resolving `alias` where needed). Read only matching candidate workflows in full before citing them; halt if the workflow store is unreachable. Never draw rules or steps from ordinary notes, prior tasks, or repository READMEs.
- **Mid-flight composition and upstream pointers (workflow-only)**: Stay strictly workflow-only (zero subject file reads, commands, or investigation). When the caller targets a downstream stage or flags unmet upstream stages, pair the parent backbone workflow with the leaf stage workflows so unmet upstream stages precede the requested stage up to the next unresolved fork (zero waiting tasks, post-fork placeholders, or retroactive closed stubs). Carry caller-supplied committed durable artifact pointers into `## Context` or `## Pointers`.
- **High-level steps, zero micro-management**: Translate selected workflows into a short numbered list of high-level imperative steps (one concise line per step; `invoke /<skill-name>` for skills; never copy workflow prose). Never pre-investigate the subject, never prescribe specific files, lines, rules, lenses, or sub-checks for the executor, and omit local paths, tool names, counts, SHAs, and historical provenance from `## Instructions`.
- **Let workflows set ceremony**: Select the fewest workflows that cover the ask, each only where its own "When to include" applies (a workflow included only when another calls for it stays out otherwise) -- interactive workflows for in-session work, worker workflows for autonomous tasks. Include an orientation step first only when agreed decisions or strategy govern the subject. Ignore caller-injected extra workflows, notes, checks, tests, reviews, or approvals not warranted by the ask. Review tasks promise only emitting their verdict (`PASS`, `REVISE`, or `FAIL`); the dispatcher routes any `REVISE` follow-on tasks.
- **Choose review isolation by stakes**: When the composed workflow includes an independent review, choose between the in-session review workflow (read-only contextless subagent, verbatim relay, fail-and-split if unmet) for routine, low-risk, or defeasible work, and the isolated-session review workflow (separate dependent review task in a fully isolated session) for high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work. Keep the review instructions identical across both.
- **Honour quoted approvals and gaps**: When the caller quotes explicit user approval for a specific named action, carry that quote verbatim into `## Context` or the steps without adding an approval gate (covering that named action only, never wider or later actions). If composition hits an unresolved gap, write nothing incomplete and return the question to the caller.
- **Disposable worker containers (tracked tasks)**: Inline only self-contained context the worker cannot discover, keep steps within workflow-granted privileges, and direct `## Output` strictly to durable remote destinations per `polecat://guides/dispatch` (never `scratch` or local paths). Do not manage or route task `status` fields; leave status transitions to the task/worker server.

## Task Body Contract (Tracked Tasks)

Emit one scoped task (`type: "task"` in the PKB per `pkb://instructions` and `pkb://guides/task-graph` with `needs` sequencing, `## Pointers`, and zero leaf `serves` edges; or a GitHub Issue with GraphQL `addSubIssue` / `addBlockedBy`, scrubbed per `data-boundaries` for public repositories). Fold same-session, same-surface steps into checklists; split only across distinct repositories, privilege or host boundaries, author versus independent reviewer / isolated-session review boundaries, empirical `probe` blockers, or multi-session scope. Keep competing options in a scoping task or ADR, and stop dependent branches at unresolved forks or reserved-action gates (`exercise-authority`):

- `## Ask`: verbatim authorizing user words with source ID (preserved untouched by composers and workers).
- `## Goal`: single-session end state naming target repo/system (never ongoing state maintenance).
- `## Context`: self-contained inputs, caller-supplied committed upstream pointers, or quoted user approvals the worker cannot discover (omit if none).
- `## Acceptance`: bullet-point (`- ...`) observable outcomes bounded to executor deliverables; a child task keeps any parent acceptance it implements without weakening it; no line numbers, code slices, or post-exit acts unless in scope.
- `## Instructions`: short numbered list of high-level steps from selected workflows (one concise line per step, no micro-management).
- `## Output`: durable remote destination (never local paths or `scratch`).
- `## Appendix: Sources`: one line listing only the read workflows and skills (`- Composed from: ...`).

## Pre-Mint Review (Direct Writes Only)

When `/reify` itself creates a multi-item batch (`>= 2` tasks or issues) or a mid-flight Reverse Reify tree (not when returning composed steps to `/q`, which owns the review for its write batch, and exempting a single atomic fresh-intake capture), obtain one independent in-session review of the assembled task plan before writing (never as a tracked task itself).

## Report

Return the selected workflows/skills, bullet-point acceptance criteria, and ordered list of steps; for a tracked task, also return its title, ID or URL, and open `needs` / `addBlockedBy`.
