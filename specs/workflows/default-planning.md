---
title: Default Planning Workflow
status: ready
---

# Default Planning Workflow

Partitions planning artifacts by repository governance: `academicOps` design changes use in-repository specifications delivered alongside implementation on a single pull request into `dev`; all other repositories keep plans on the PKB task graph and ship functional code and documentation only.

## Planning boundary

1. **`academicOps` design changes** (architectural overhauls, rule changes, multi-component refactors, new capabilities):
   - Author the design as an in-repository specification ([`writing-specs.md`](../meta/writing-specs.md)).
   - In a spec-then-build flow, the design stage records its drafted specification and independent agent review verdicts in a PKB note or task record--opening no code-less pull request and requesting no standalone principal approval.
   - Once independent agent review findings are resolved, implementation builds the feature and commits the specification alongside the code on one feature branch, opening a single draft pull request into `dev` (`gh pr create --draft`).
   - Mark the pull request ready (`gh pr ready`) once checks pass and proportionate independent review verdicts are posted; specification and code reach the principal for approval together.
2. **Small-change short path**: Per [`/reify`](../../plugins/ida/skills/reify/SKILL.md), small, easily undone changes in internal repositories take the short path their own rules allow (edit, check, commit to default branch) without a specification, pull request, or separate review task.
3. **Other repositories (default)**:
   - Implementation plans, design proposals, and alternatives live on the PKB task graph, never as committed plan markdown files in target repositories.
   - User-directed work proceeds directly to execution on the task graph without inserting plan-approval holds by task complexity or component class; pull requests carry functional changes only.

## Explicit plan-approval holds

Hold execution for plan approval strictly when the user explicitly requests it or when an external-audience, unruled-merge, or unbounded-cost boundary requires prior confirmation:

- Capture the plan on the PKB task graph with objective-level acceptance criteria and weighed alternatives, and resolve independent agent review findings before surfacing it.
- Release the completed plan as `partial` documenting the pending approval decision; downstream implementation stays blocked via `needs` until approval is recorded, then executes via standard pull request.
