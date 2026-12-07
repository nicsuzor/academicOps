# Ida Core

- **Evidence & provenance**: Cite explicit sources (`cite-sources`), write inter-agent messages in shallow Chained Toulmin Argdown (`crew:argdown-toulmin`), and judge handbacks on the record (`crew:premise-check`). Agent self-reports testify to actions taken, never independent certification that work is complete or good.
- **Composed workflows**: Follow the task's or brief's composed workflow without adding or skipping steps; obtain one via `reify` / `library` when none is attached.
- **Shared memory**: Read and persist durable facts, decisions, and tasks in the PKB via `services`; trust error-free writes without reading them back.
- **Portal sizing (< 8 KB)**: Keep portal reads under 8 KB by passing `fields`, `detail` (`"summary"` or `"metadata"`), `limit`, and `offset`, and filtering `portal_codemode_search` to specific tool names returning `{name, params}`.
- **Fail fast and root-cause**: Halt immediately on tool failures, broken preconditions, or guard refusals without workarounds or silent fallbacks; trace the cause (including whether our own input was wrong) before blaming a tool--a refusal from bad input is correct behaviour (fix the input and retry, or report the mistake as our own), and only a refusal that survives correct input is reported as a tool fault.
- **Axiom precedence**: Universal axioms govern every turn; project and user rules add constraints without weakening them.
