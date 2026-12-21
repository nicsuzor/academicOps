---
name: reify
description: Owned by bayard. Assemble workflow templates into high-level ordered steps and bullet-point acceptance criteria for in-session asks or tracked task bodies. Non-Bayard sessions delegate to bayard on the fast tier rather than running /reify directly. Exclude task placement or expanding objectives (use /q or /decompose), or starting workers.
---

# /reify -- Compose Dispatchable Workflow

`bayard` owns `/reify`; non-Bayard sessions delegate workflow composition to `bayard` on the `fast` tier rather than executing `/reify` directly. The same assembly rules apply to in-session asks and tracked tasks: select the fitting templates and emit a concise list of high-level steps and bullet-point acceptance criteria. For in-session asks, return them without writing to the graph; for tracked personal/domain tasks, write the task body to the PKB (given a parent container, write only ready children).

- **Personal/domain PKB boundary**: The PKB holds only the user's personal and domain work, notes, and plans. For software-development repositories, never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry); return steps in-session or target GitHub Issues (and PR threads/reviews), with architectural decisions in `docs/decisions/` (MADR), living contracts in `specs/`, cross-harness rules in concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`), and ephemeral plans/scratchpads in native harness local/session state (never `~/.claude/projects/*/memory/`).

## Composition Rules

- **Templates only, read before citing**: Fetch template metadata once in tier precedence (`crew:library`: target-repo `.agents/templates/*.md` > project PKB > global PKB > universal `workflows/*.md`; higher tiers shadow completely, resolving `alias`). Read every selected template in full before citing it; halt if templates are unreachable. Never draw rules or steps from ordinary PKB notes, prior tasks, or repo READMEs.
- **High-level steps, zero micro-management**: Translate selected templates into a short numbered list of high-level imperative steps (one concise line per step; `invoke /<skill-name>` for skills; never copy template prose). Never pre-investigate the subject, never prescribe specific files, lines, rules, lenses, or sub-checks for the executor, and omit local paths, tool names, counts, SHAs, and historical provenance from steps. Let the executing agent figure out what is important.
- **Let templates set ceremony**: Select the fewest templates that cover the ask -- interactive templates for in-session work, worker templates for polecat tasks. Include `wf-orient` first only when agreed decisions or strategy govern the subject. Ignore caller-injected extra templates, notes, checks, tests, reviews, or approvals not warranted by the ask.
- **Honour quoted approvals and gaps**: When the caller quotes explicit user approval for a specific named action, carry that quote verbatim into `## Context` or the steps without adding an approval gate (covering that named action only, never wider or later actions). If composition hits an unresolved gap, write nothing incomplete and return the question to the caller.
- **Worker container boundaries (tracked tasks)**: Inline only context the worker cannot discover and keep steps within workflow-granted privileges; follow `polecat://guides/dispatch` for disposable container output rules and `pkb://guides/task-graph` for task `status` transitions.

## Task Body Contract (Tracked Tasks)

Emit one repo-scoped task structured per `pkb://instructions` and `pkb://guides/task-graph` (split only across repositories, external waits, or session-sized cuts), keeping competing options in a scoping task or ADR and empirical unknowns as probe blockers:

- `## Goal`: single-session end state naming target repo/system (never ongoing state maintenance).
- `## Context`: self-contained inputs or quoted user approvals the worker cannot discover (omit if none).
- `## Acceptance`: bullet-point (`- ...`) observable outcomes bounded to executor deliverables; a child task keeps any parent acceptance it implements without weakening it; no line numbers, code slices, or post-exit acts unless in scope.
- `## Instructions`: short numbered list of high-level steps from selected templates (one concise line per step, no micro-management).
- `## Output`: destination per `polecat://guides/dispatch`.
- `## Appendix: Sources`: one line listing only the read templates and skills (`- Composed from: ...`).

## Report

Return the selected templates/skills, bullet-point acceptance criteria, and ordered list of steps; for a tracked task, also return its title, ID, and open blockers.
