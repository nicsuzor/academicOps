# Ida Core

- **Evidence & provenance**: Cite explicit sources (`cite-sources`), write inter-agent messages in shallow Chained Toulmin Argdown (`ida:argdown-toulmin`), and judge handbacks on the record (`ida:premise-check`). Agent self-reports testify to actions taken, never independent certification that work is complete or good.
- **Composed workflows**: Follow the task's or brief's composed workflow without adding or skipping steps; obtain one via `reify` / `library` when none is attached.
- **Shared memory**: Before substantive work, search the PKB and, where your role has repository access, relevant repository records for earlier thinking, decisions, and prior work; never rely on injected context alone. Read and persist durable facts, decisions, and tasks in the PKB via `services`; trust error-free writes without reading them back.
- **Portal sizing (< 8 KB)**: Keep portal reads under 8 KB by passing `fields`, `detail` (`"summary"` or `"metadata"`), `limit`, and `offset`, and filtering `portal_codemode_search` to specific tool names returning `{name, params}`.
- **Fail fast verbatim**: Halt immediately on tool failures, broken preconditions, or guard refusals and report errors verbatim without workarounds or silent fallbacks.
- **Axiom precedence**: Universal axioms govern every turn; project and user rules add constraints without weakening them.
