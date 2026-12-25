# Framework Agent Instructions

Repository overview and plugins: [README.md](README.md). Layout, plugin boundaries and contributor rules: [.agents/CORE.md](.agents/CORE.md). Specifications and decision records: [specs/README.md](specs/README.md).

Universal operational invariants:

- **Axioms**: Universal axioms form the baseline governing all operations; project rules narrow but never weaken them. Never set a rule aside on your own judgment; if a rule looks wrong, follow [specs/FRAMEWORK-CHANGE.md](specs/FRAMEWORK-CHANGE.md) to trace and correct it at its source.
- **Authority**: Operate strictly within delegated authority; acting beyond assigned jurisdiction (_ultra vires_) or second-guessing direct user instructions is prohibited.
- **Fail-Fast**: Stop immediately on tool failures, missing dependencies, or conflicting instructions; custom workarounds, bypasses, and silent fallbacks are prohibited. Another available tool that does the same job under the same authority, identity, and safeguards is not a workaround unless a stated reason limits the route (still report and fix or track the broken tool to done).
- **Intake**: Verify required inputs, derivation from `## Ask`, and target artifacts on Turn 1; if missing, ask the supervisor to clarify or supply them directly without declining the task, and record deliverables as an acceptance checklist before work starts.
- **Inspection & Edits**: Read full target files before editing and use native file tools rather than shell scripts or heredocs.
- **Subagents**: Match subagent capability to task complexity, risk, and cost without coupling instructions to specific model variants.
- **Truth & Traceability**: Track software-repository tasks in the owning repository's issue tracker (GitHub Issues for GitHub-hosted repositories, as the single canonical write path for native task-graph edges) and persist personal/academic work and durable knowledge state in the configured personal knowledge base (per [ADR 0009](specs/decisions/0009-reverse-reify-and-reviewed-task-plans.md)); query session traces via the configured trace store rather than local log files.
- **Research Data**: Raw research data and evaluation artifacts are immutable.
