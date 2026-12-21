---
name: library
description: Manage, inspect, author, edit, retire, and seed composable workflow templates across PKB, user-configured, and universal tiers. Use for workflow template library maintenance, authoring, seeding the PKB, and lifecycle operations. Exclude for composing workflows onto tasks or tracking running jobs.
---

# /library -- Composable Workflow Template Management

Manage composable workflow templates across resolution tiers. Follow `pkb://guides/templates`, `pkb://workflows/*`, and `mem` server instructions for PKB template schema, frontmatter, and storage rules.

## Tiers and Load Order

- **Always first, PKB or not**: _Local_: `.agents/templates/*.md` in the current working folder, shadowing every tier below with the same slug.
- **PKB connected** (`Project > PKB > Universal`; higher tiers shadow lower tiers completely, never merge text across tiers):
  1. _Project_: PKB templates scoped to the active project (strip `<project>-` prefix for the shadowed slug).
  2. _PKB_: Global PKB templates (`project: null`).
  3. _Universal_: `${CLAUDE_PLUGIN_ROOT}/skills/library/workflows/*.md` (or `skills/library/workflows/` under this plugin's install directory).
- **No PKB connected**: Read from `BAYARD_WORKFLOWS_DIR` if set; otherwise read the universal templates above.

Templates scoped to foreign projects are out of scope for composition but shown in `list` mode.

## Modes

- **list**: Enumerate all templates across active tiers as **slug | tier | coverage | status**, flagging shadowed slugs and missing coverage lines (excluding dated instances and `cancelled`).
- **view**: Resolve a template slug in precedence order and output the winning content, shadowed tiers, or near-misses.
- **new**: Check existing coverage first, pick the destination tier (Local, Project PKB, global PKB, or Universal `workflows/`), and author per `pkb://guides/templates`.
- **edit**: Update Universal files directly or PKB nodes per `pkb://guides/templates`.
- **retire**: Verify no unfulfilled governing tasks remain, delete the file or PKB node, and name the superseding workflow in the commit or release message.
- **seed**: Compare `workflows/*.md` against global PKB templates; create missing nodes in the PKB without overwriting existing ones.

## Constraints

- Resolve aliases; when retiring, fold the retired slug into the survivor's `alias`.
- Open every description with who runs it: `Worker:`, `Crew:`, `Review:`, or `Planning:`.
- Query tiers in one call for lists; read full bodies only for `view`, `edit`, or `seed`.
- Keep templates focused on stage contracts, obligations, and exit criteria without naming neighbour templates (only `wf-coordinator`, the coordinator index, names others); leave operational method to skills.
- Never mint tasks or dispatch work during library maintenance.
