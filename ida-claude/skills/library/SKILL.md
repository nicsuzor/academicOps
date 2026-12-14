---
name: library
description: Owned by the workflow-composer role in ida. Manage, inspect, author, edit, retire, and seed composable workflow templates across PKB, user-configured, and universal tiers. Use for workflow template library maintenance, authoring, seeding the PKB, and lifecycle operations. Exclude for assembling or composing workflows onto tasks or in-session briefs, or tracking running jobs.
---

# /library -- Composable Workflow Template Management

Owned by the workflow-composer role. Manage composable workflow templates (`type: template`) across resolution tiers so a workflow composer can select and bind them at run time.

## Tiers and Load Order

- **Always first, PKB or not**: _Local_: `.agents/templates/*.md` in the current working folder, if it exists. A local template shadows every template below with the same slug.
- **PKB connected** (`Project > PKB > Universal`; higher tiers shadow lower tiers completely, never merge text across tiers):
  1. _Project_: PKB templates with `project: "<project>"` (query `type: "template"`, `project: "<project>"`, including completed nodes; strip `<project>-` prefix for the shadowed slug).
  2. _PKB_: PKB templates with `project: null` (query `type: "template"`, including completed nodes, keep `project: null`).
  3. _Universal_: the `ida` plugin's own templates, `${CLAUDE_PLUGIN_ROOT}/skills/library/workflows/*.md` (where that variable is not filled in, `skills/library/workflows/` under the `ida` plugin's install directory), read with native file tools.
- **No PKB connected**: Run `printenv BAYARD_WORKFLOWS_DIR`. If it prints a directory, read templates from it; otherwise read the `ida` plugin's own templates (above).

Templates scoped to foreign projects are out of scope for composition but shown in `list` mode. Both PKB tiers resolve from the graph alone without requiring a repository checkout.

## Modes

- **list**: Enumerate all templates live across active tiers and emit **slug | tier | coverage | status**. Show project scope as `Project (<name>)`; extract coverage from frontmatter `description` (or first sentence of `## What this step does`); exclude dated instances (`-*-\d{8}-*`) and `status: cancelled`; flag shadowed slugs and missing coverage lines.
- **view**: Resolve a template slug in precedence order and output the winning content, shadowed tiers, or near-misses.
- **new**: Check existing coverage first, select destination tier (Local as `.agents/templates/*.md` in the working folder, Project PKB with `project: <project>`, PKB with `project: null`, or Universal under `workflows/`), and author per `craft` (the workflow-template standard).
- **edit**: Update templates in place per `craft` (the workflow-template standard). Edit Universal files directly; for PKB nodes, update only the markdown body below the closing `---` to avoid frontmatter duplication.
- **retire**: Verify no unfulfilled governing tasks remain on the PKB, delete the file or PKB node, and name the superseding workflow in the commit or release message.
- **seed**: Compare universal templates in `workflows/*.md` against existing PKB `type: "template"` (`project: null`) nodes; create in the PKB each universal template it lacks, and never overwrite an existing PKB template.

## Constraints

- A slug also resolves through a template's `alias` list; retiring a template folds its slug into the survivor's `alias`.
- Every description opens with who runs it: `Worker:` (suits a totally disposable worker container where interactive `scratch` is inaccessible and nothing persists outside GitHub or the PKB, requiring no extra privileges unless the workflow grants them), `Crew:` (needs crew-level privileges), `Review:` (review stages selected by the composed workflow), or `Planning:` (shapes decomposition).
- Query tiers dynamically using metadata/summary detail in one call for lists, and read full bodies only for `view`, `edit`, or `seed`; read universal templates with native file tools rather than shell loops.
- Keep templates focused on stage contracts, obligations, and exit criteria without naming neighbour templates; leave operational method to skills.
- Never mint tasks or dispatch work during library maintenance.
