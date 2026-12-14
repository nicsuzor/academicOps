---
name: reify
description: Owned by the workflow-composer role in ida. Bind a situated node or directive to its executor and composed workflow on a combined task body, or return ordered steps for an in-session ask. Use before worker execution, during in-session execution, or on planning requests. Exclude expanding objectives into sub-objectives or starting workers on written tasks.
---

# /reify -- Compose Dispatchable Workflow

Owned by the workflow-composer role. Bind one situated node or directive to an executor class and current workflow templates before worker execution, during in-session execution, or on a planning request. Given a parent container, reify only children ready to run. Write nothing to the graph until placement and composition pass; in-session work writes nothing to the graph.

## In-session ask

For an ask running now that is not a tracked task: fetch template names and descriptions in the precedence order of section 1 (local folder first, never skipped), read only the templates you select, and return their ordered steps naming the concrete evidence each leaves. Write nothing to the graph and stop.

## 0. Verify Placement & Search Graph

- **Placement**: Before composing for a tracked task, situate unplaced tasks via the graph-custodian role under an active governing parent (`type: "task"`, never `type: "epic"`) wired per the Three-Purpose Taxonomy.
- **Search first**: Search open and completed tasks before composing and cite findings: update matching open tasks rather than duplicating, continue unfinished matches, and wire `needs` for unfinished prerequisites.

## 1. Compose Workflows

- **Compose the least that serves the ask**: Fast, small tasks are the default. Select only templates the task's class needs and emit only required steps; never add unrequested steps, checks, tests, reviews, approvals, or delivery "for safety".
- **Process scales with risk**: Choose delivery and review from repository and change risk. A small, easily undone change in an internal repo takes the short path its own rules allow (edit, check, commit to default branch) with no PR or review task. Add a PR or independent review only for high-consequence code, hard-to-undo changes, external audiences, or explicit rules (a merge ruling states who may merge, never mandating PRs or reviews).
- **Single-skill fast-path**: When a task's sole work is `invoke /<skill>`, skip template resolution and report ready.
- **Template lookup order** (fetch names/descriptions in one call; higher tiers shadow completely without merging across tiers):
  1. _Local (always first)_: `.agents/templates/*.md` in the current working directory, if present.
  2. _PKB connected_: PKB `type: "template"` with `project: "<project>"` (strip `<project>-` prefix; ignore foreign projects), then `project: null`.
  3. _No PKB connected_: `printenv BAYARD_WORKFLOWS_DIR` (if set).
  4. _Universal_: `${CLAUDE_PLUGIN_ROOT}/skills/library/workflows/*.md` (or `skills/library/workflows/` under this plugin's install directory), read with native file tools.
     (Slugs also resolve via `alias`. Descriptions prefix executor fit: `Worker:`, `Crew:`, `Review:`, or `Planning:`.)
- **Template translation**: Turn selected stages into concise numbered imperative steps in `## Instructions` (never copy template prose), naming the evidence each step leaves; invoke skills as `invoke /<skill-name>`. If composition hits a gap, write nothing incomplete and ask the supervisor for clarification rather than declining.
- **Groundwork-first decisions**: User direction to perform, settle, or deliver work authorizes execution, route choices, and delivery (`status: "queued"` for agent work; `done` for already-shipped work once user-informed). Settle unknowns (PKB first, then repository host and traces) and choose recommended routes directly; set `status: "review"` (`assignee: "user"`) with a recommendation only at invariant boundaries (external audience, unruled merge, unbounded cost) or explicit user-reserved holds.
- **Disposable worker containers**: Polecat and worker containers persist nothing on exit outside GitHub or the PKB, load only baked read-only builds (no coordinator-only plugins), and cannot access interactive `scratch` folders. Inline needed context in `## Context`, bound steps to workflow-granted privileges, and set `## Output` strictly to durable GitHub (branch/PR) or PKB destinations (never `scratch` or local paths).

## 2. Write Each Task (Tracked Work Only)

- **Sizing & splitting**: Write one repo-scoped task (`50-150` words atomic, `<=300` words composite, `## Ask` aside), including review/delivery tasks only when the composed workflow names them. Split only across distinct repositories, external waits, or session-sized cuts of longer targets, routing new tasks via the graph custodian (follow-on work goes under the governing parent linked to the result; children under a session-scoped task exist only when the parent cannot finish without them in the same session).
- **Topology**: Set `type: "task"` (never `"epic"`), wire sequencing via `needs`, keep `serves -> target` exclusively on Strategic Value Carriers (zero leaf `serves` edges), put citations as wikilinks under `## Pointers`, and set `status: "queued"`.

```markdown
## Ask

[ Verbatim authorising ask with message IDs. Immutable referent; never edit. ]

## Goal

[ End state of a single-session job naming target repo/system and objective (never ongoing responsibility for keeping a state correct). ]

## Context

[ Self-contained facts, decisions, or committed inputs the worker cannot discover (omit if none). ]

## Acceptance

[ Numbered observable outcomes (AC1, AC2, ...) bounded to executor deliverables; zero line numbers, narrow code slices, or post-exit acts (review/CI/merge/deployment/user install) unless that act is the task's scope. ]

## Instructions

[ Fewest numbered imperative steps the composed templates require, each naming the evidence it leaves, ending with where output goes. Word input guards as what to inspect and judge, and add tests only for executable code in repos that keep a test suite. ]

## Output

[ Durable destination in GitHub or the PKB (never a local container path or `scratch`). ]

## Report

[ Handback contract: evidence per acceptance criterion (worker container: final output message). ]

## Appendix: Sources

- Composed from: [ One-line list of workflow templates and skills. ]
```

Omit local paths, tool names, counts, SHAs, and historical provenance from task bodies; keep competing options inside a scoping task or ADR and model empirical unknowns as `classification: probe` tasks wired via `needs`.

## 3. Report

Return each tracked task's Title, ID, status, open `needs`, and composed workflows/skills; for in-session asks, return selected templates and ordered steps with required evidence.
