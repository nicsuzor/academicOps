# Framework Agent Instructions

Repository overview and plugins: [README.md](README.md). Layout, plugin boundaries and contributor rules: [.agents/CORE.md](.agents/CORE.md). Specifications and decision records: [specs/README.md](specs/README.md).

Universal operational invariants:

- **Axioms**: Read the universal axioms in [plugins/crew/rules/](plugins/crew/rules/). They govern all work here, and project rules narrow but never weaken them. Never set a rule aside on your own judgment; if one looks wrong, follow [specs/FRAMEWORK-CHANGE.md](specs/FRAMEWORK-CHANGE.md) to correct it at its source.
- **Intake**: Verify required inputs, derivation from `## Ask`, and target artifacts on Turn 1; if missing, ask the supervisor to clarify or supply them directly without declining the task, and record deliverables as an acceptance checklist before work starts.
- **Inspection & Edits**: Read full target files before editing and use native file tools rather than shell scripts or heredocs.
- **Subagents**: Match subagent capability to task complexity, risk, and cost without coupling instructions to specific model variants.
- **Truth & Traceability**: Track software-repository tasks in the owning repository's issue tracker (using its native task-graph edges as the single canonical write path) and persist personal/academic work and durable knowledge state in the configured personal knowledge base; query session traces via the configured trace store rather than local log files.
