# Extract workflow composition and template library into bayard plugin

## Context and Problem Statement

Workflow composition (`reify`) and universal workflow templates (`workflow-library`) previously lived inside `plugins/crew` alongside the execution, review, and knowledge-base agents (`james`, `marsha`, `pauli`) and hooks. Coupling workflow assembly to `crew` meant any environment wanting workflow composition or universal templates had to carry all of `crew`, and blurred the boundary between planning/custody (`pauli`) and pure workflow assembly.

## Considered Options

- Keep `reify` and `workflow-library` inside `plugins/crew`
- Extract workflow composition and universal templates into a dedicated standalone plugin, `bayard`

## Decision Outcome

Chosen option: "Extract workflow composition and universal templates into a dedicated standalone plugin, `bayard`", because isolating workflow assembly and templates into a hookless, `CORE.md`-free plugin (`plugins/bayard`) keeps `crew` focused on execution, review, and PKB custody while allowing `bayard` to run both with a connected PKB and standalone (via `workflows_dir` or its built-in `workflows/`).

### Consequences

- Good, because `bayard` has one agent (`bayard`), two skills (`reify` and `library`), and the universal workflow templates (`workflows/`, including `wf-dump.md`), with no hooks or `CORE.md`.
- Good, because `bayard` resolves templates in one metadata call (`Project > PKB > Universal` when PKB is connected; `workflows_dir` then built-in `workflows/` when disconnected), adds no unrequested steps or reviews, and writes nothing to the graph for in-session asks.
- Good, because `library` gains a `seed` mode to populate missing universal templates into the PKB without overwriting existing ones, and `crew:dump` becomes a pointer to the universal `wf-dump` template.
- Bad, because existing references to `plugins/crew/skills/reify`, `plugins/crew/skills/workflow-library`, and `crew:workflow-library` across specs, CI workflows, and docs had to be updated to `bayard`.
