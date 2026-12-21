---
name: reify
description: Owned by bayard. Assemble workflow templates into ordered steps for in-session asks or tracked task bodies. Non-Bayard sessions delegate to bayard on the fast tier rather than running /reify directly. Exclude task placement or expanding objectives (use /q or /decompose), or starting workers.
---

# /reify -- Compose Dispatchable Workflow

`bayard` owns `/reify`; non-Bayard sessions delegate workflow composition to `bayard` on the `fast` tier rather than executing `/reify` directly. For in-session asks, return the composed steps under the rules below without writing to the graph; given a parent container, write only ready children.

## Composition Rules

- **Templates only, read before citing**: Fetch template metadata once in tier precedence (`crew:library`: target-repo `.agents/templates/*.md` > project PKB > global PKB > universal `workflows/*.md`; higher tiers shadow completely, resolving `alias`). Read every selected template in full before citing it; halt if templates are unreachable. Never draw rules or steps from ordinary PKB notes, prior tasks, or repo READMEs.
- **Orient first, compose the least**: Include `wf-orient` first only when the subject has agreed decisions or strategy the work could contradict. Ignore caller-injected extra templates, notes, checks, tests, reviews, or approvals not warranted by the ask.
- **Scale process to risk**: Small reversible internal changes take the short path repository rules allow (edit, check, commit).
  - Add PR or independent review stages only for high-consequence, hard-to-undo, external-audience, or explicitly rule-required changes.
  - A review or verification requirement in the user's words, in `## Ask`, or in a parent's acceptance is an explicit rule requiring an independent review step; for a rendered deliverable, that step is a visual review of the live render using `crew:verify`, done by someone other than the builder.
- **Sizing and translation (both tracked and in-session)**: Translate selected templates into concise numbered imperative steps (pre-report task body `50-150` words atomic, `<=300` words composite, `## Ask` aside; `## Instructions` or in-session steps `<=150` words; never copy template prose), each naming the evidence it leaves (`invoke /<skill-name>` for skills). In composed steps, omit local paths, tool names, counts, SHAs, and historical provenance (without stripping required repo paths or inputs from `## Context`).
- **Disposable worker containers**: Inline needed context, keep steps within workflow-granted privileges, and direct outputs strictly to durable GitHub or PKB destinations (never `scratch` or local paths).
- **Authority and gaps**: Route ready agent work `queued`, reserving `review` (`assignee: "user"`) with a recommendation strictly for unapproved invariant boundaries or explicit user holds. When the caller or `## Ask` quotes explicit user approval for a specific named action, carry that quote verbatim into `## Context` or steps without adding an approval gate (covering that named action only, never wider or later actions). If composition hits an unresolved gap, write nothing incomplete and return the question to the caller.

## Tracked Task Body Contract

Emit one repo-scoped `type: "task"` (`status: "queued"`, `needs` sequencing, `## Pointers` wikilinks, zero leaf `serves` edges; split only across repositories, external waits, or session-sized cuts), keeping competing options in a scoping task or ADR and empirical unknowns as `classification: probe` blockers:

- `## Ask`: exact authorizing user words with message IDs (append later quotes; restate in `## Goal`).
- `## Goal`: single-session end state naming target repo/system (never ongoing state maintenance).
- `## Context`: self-contained inputs the worker cannot discover (omit if none).
- `## Acceptance`: numbered executor-deliverable outcomes (`AC1`, ...); a child task keeps any parent acceptance it implements without weakening it (e.g., never allowing fixtures where the parent requires live data); no line numbers, code slices, or post-exit acts unless in scope.
- `## Instructions`: fewest numbered imperative steps from selected templates, evidence per step, input guards worded as judgment criteria, tests only for executable code in repos with test suites.
- `## Output`: durable GitHub or PKB destination (never local paths or `scratch`).
- `## Report`: evidence required per acceptance item (container final message).
- `## Appendix: Sources`: one line listing only the read templates and skills (`- Composed from: ...`).

## Report

Return each tracked task's title, ID, status, open `needs`, and composed templates/skills; for in-session asks, return selected templates and ordered steps with required evidence.
