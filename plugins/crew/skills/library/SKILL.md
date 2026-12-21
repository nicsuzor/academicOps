---
name: library
description: Owned by bayard. Manage, inspect, author, edit, retire, and seed composable workflow templates across target-repo, PKB, and universal tiers. Exclude composing workflows onto tasks (use /reify) or tracking running jobs.
---

# /library -- Composable Workflow Template Management

`bayard` owns `/library`, managing composable workflow templates across resolution tiers and deferring PKB schema, frontmatter, and storage rules to `pkb://guides/templates` and the PKB server instructions.

## Tiers and Load Order

Higher tiers shadow lower tiers completely; never merge text across tiers.

1. **Target repo (always first)**: `.agents/templates/*.md` in the target repository (not solely the current working directory).
2. **Project PKB**: PKB templates (`type: work` with `genre: template`; `type: template` normalized alias) scoped to the active project (strip `<project>-` prefix for the shadowed slug).
3. **Global PKB**: PKB templates with `project: null`.
4. **Universal**: `skills/library/workflows/*.md` under this plugin's install directory (or `BAYARD_WORKFLOWS_DIR` when set without a PKB).

Query PKB templates with `genre: "template"` / `type: "template"`, never `type: "workflow"`. List foreign-project templates in `list` mode only; exclude them from composition.

## Modes and Constraints

- **list**: Output `slug | tier | coverage | status` from one batched lookup, flagging shadowed slugs and missing coverage (skipping dated instances and `cancelled`).
- **view**: Resolve a slug (including `alias`) in tier order and return the winner, shadowed tiers, or near-misses; read full bodies only for `view`, `edit`, or `seed`.
- **new / edit / retire / seed**: Pick the broadest (lowest-precedence) tier covering the class (descriptions open with `Worker:`, `Crew:`, `Review:`, or `Planning:`). Author/edit per `pkb://guides/templates`, never name neighbour templates (only `wf-coordinator`, the coordinator index, names others), and leave method to skills. On `retire`, confirm no governing tasks remain, delete the template, and fold its slug into the survivor's `alias`. On `seed`, create missing universal templates in global PKB without overwriting existing ones. Never mint tasks or dispatch work.
