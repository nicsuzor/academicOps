---
name: reify
description: Owned by bayard. Assemble workflows into high-level ordered steps and bullet-point acceptance criteria for in-session asks or tracked task bodies. Non-Bayard sessions delegate to bayard on the fast tier rather than running /reify directly. Exclude task placement or expanding objectives (use /q or /decompose), or starting workers.
---

# /reify -- Compose Dispatchable Workflow

`bayard` owns `/reify`; non-Bayard sessions delegate workflow composition to `bayard` on the `fast` tier rather than executing `/reify` directly. The same assembly rules apply to in-session asks and tracked tasks: select the fitting workflows and emit a concise list of high-level steps and bullet-point acceptance criteria. For in-session asks, return them without writing to the task graph; for tracked tasks, write the task body to the task store (given a parent container, write only ready children).

## Composition Rules

- **Workflows only, filtered by `type: workflow`**: Query the single configured workflow store using a metadata filter that specifically limits results to `type: workflow` (resolving `alias` where needed). Read every selected workflow in full before citing it; halt if the workflow store is unreachable. Never draw rules or steps from ordinary notes, prior tasks, or repository READMEs.
- **High-level steps, zero micro-management**: Translate selected workflows into a short numbered list of high-level imperative steps (one concise line per step; `invoke /<skill-name>` for skills; never copy workflow prose). Never pre-investigate the subject, never prescribe specific files, lines, rules, lenses, or sub-checks for the executor, and omit local paths, tool names, counts, SHAs, and historical provenance from steps. Let the executing agent figure out what is important.
- **Let workflows set ceremony**: Select the fewest workflows that cover the ask -- interactive workflows for in-session work, worker workflows for autonomous tasks. Include an orientation step first only when agreed decisions or strategy govern the subject. Ignore caller-injected extra workflows, notes, checks, tests, reviews, or approvals not warranted by the ask.
- **Choose review isolation by stakes**: When the composed workflow includes an independent review, choose between the in-session review workflow (read-only contextless subagent, verbatim relay, fail-and-split if unmet) for routine, low-risk, or defeasible work, and the isolated-session review workflow (separate dependent review task in a fully isolated session) for high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work. Keep the review instructions identical across both.
- **Honour quoted approvals and gaps**: When the caller quotes explicit user approval for a specific named action, carry that quote verbatim into `## Context` or the steps without adding an approval gate (covering that named action only, never wider or later actions). If composition hits an unresolved gap, write nothing incomplete and return the question to the caller.
- **Disposable worker containers (tracked tasks)**: Inline only self-contained context the worker cannot discover, keep steps within workflow-granted privileges, and direct `## Output` strictly to durable remote destinations (never `scratch` or local paths). Do not manage or route task `status` fields; leave status transitions to the task/worker server.

## Task Body Contract (Tracked Tasks)

Emit one scoped `type: "task"` (`needs` sequencing, `## Pointers` links, zero leaf `serves` edges; split only across distinct repositories, external waits, isolated-session review boundaries, or session-sized cuts), keeping competing options in a scoping task or ADR and empirical unknowns as `classification: probe` blockers:

- `## Goal`: single-session end state naming target repo/system (never ongoing state maintenance).
- `## Context`: self-contained inputs or quoted user approvals the worker cannot discover (omit if none).
- `## Acceptance`: bullet-point (`- ...`) observable outcomes bounded to executor deliverables; a child task keeps any parent acceptance it implements without weakening it; no line numbers, code slices, or post-exit acts unless in scope.
- `## Instructions`: short numbered list of high-level steps from selected workflows (one concise line per step, no micro-management).
- `## Output`: durable remote destination (never local paths or `scratch`).
- `## Appendix: Sources`: one line listing only the read workflows and skills (`- Composed from: ...`).

## Report

Return the selected workflows/skills, bullet-point acceptance criteria, and ordered list of steps; for a tracked task, also return its title, ID, and open `needs`.
