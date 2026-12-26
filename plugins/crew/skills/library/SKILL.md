---
name: library
description: Owned by bayard (the sole workflow-organiser agent, keeping workflow definitions under one owner). Manage, inspect, author, edit, and retire modular workflow definitions in the configured workflow store. Exclude composing workflows onto tasks (use the workflow-composition skill) or tracking running jobs.
---

# /library -- Modular Workflow Management

`bayard` (the sole workflow-organiser agent) owns `/library`, managing modular workflows (`type: workflow`) in the single configured workflow store. Store all workflow definitions in that store rather than in project-local directories; project build or contribution instructions belong in project documentation (such as `BUILD.md` or `CONTRIBUTING.md`).

## Single Source & Namespaces

Use the single configured workflow store without assuming any specific storage backend. Filter queries strictly by metadata `type: workflow`.

The `universal` workflows ship with this skill as seed files in `workflows/`, the canonical text a deployment loads into its store; agents read only the store. To change a universal workflow, edit its seed file and bring the store record into line in the same change. `personal` workflows exist only in the store.

Organize workflows into two namespaces:

- **`universal`**: Domain-independent workflows any academic or researcher could use.
- **`personal`**: Workflows specific to the user's own projects, routines, and operations.

## Modes and Constraints

- **list**: List workflows (`type: workflow`) as `id | namespace | coverage | status`, excluding dated instances and `cancelled`.
- **view**: Resolve a workflow by `id` or `alias` and return its body.
- **new / edit / retire**: Place each workflow in `universal` or `personal` (descriptions open with `Worker:`, `Crew:`, `Review:`, or `Planning:`). Inside a workflow, describe the function to be filled rather than referring to specific workflow files, slugs, or upstream workflows that limit where a module may be included. Leave operational method to skills. On `retire`, confirm no open task needs it, repoint every link to its id at the replacement workflow (if replaced), keep retired record ids out of `alias` (`alias` holds alternative lookup names, never retired record ids), and delete the workflow (updating or removing its seed file under `workflows/` when retiring a universal workflow).
