# Put workflows in their own plugin, bayard

## Context and Problem Statement

Procedure was spread through agent and skill instructions, so checking work meant re-judging it against prose. The user wants procedure in workflows, so a check becomes "was the proper process followed". Workflow assembly and the template library sat inside `crew`, shared with other jobs.

## Considered Options

- Keep `reify` and the template library in `crew` and add an agent.
- Move them into a plugin of their own, `bayard`, whose one agent alone assembles workflows.

## Decision Outcome

Chosen option: a plugin of its own, `bayard`, because one owner for workflows keeps procedure in one place, where each step names its evidence and a check reads done, skipped or done differently.

### Consequences

- Good, because in-session assembly is one list call, then reading only the templates picked, with nothing written to the graph.
- Good, because it works without a PKB: templates come from `BAYARD_WORKFLOWS_DIR`, else the plugin's own `workflows/`.
- Good, because `library` can seed universal templates into the PKB without overwriting the user's own.
- Bad, because `crew` now needs `bayard` installed: pauli and james hand work to it, and `dump` is a `bayard` template.
