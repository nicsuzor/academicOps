# academicOps Repository Instructions

Repository overview and plugin architecture: [README.md](README.md). Workspace layout, plugin boundaries, and contributor rules: [.agents/CORE.md](.agents/CORE.md). Specifications and architectural decision records: [specs/README.md](specs/README.md).

## Working in this repository

- **Change workflow**: Take any change to an agent instruction, rule, hook, or mechanism through [specs/FRAMEWORK-CHANGE.md](specs/FRAMEWORK-CHANGE.md), keeping specifications and decision records in current-state form. Universal axioms under `plugins/ida/rules/` change only on explicit owner direction.
- **Source vs build output**: Edit tracked source files under `plugins/`, `lib/`, `build/`, `scripts/`, `specs/`, and `tests/`. Never hand-edit generated `dist/` output or a client's installed plugin directory (`~/.claude/plugins/`, `~/.gemini/config/plugins/`). Shared code used across plugins lives in `lib/` (injected at build time).
- **Branches**: `dev` (or the active release branch such as `v3` when directed) holds source; `main` holds only the automated release distribution.
- **Configuration hygiene**: Read each setting from one named environment variable with no built-in default values, aliases, or fallback variables ([.agents/rules/no-fallbacks.md](.agents/rules/no-fallbacks.md)), and never hardcode private endpoints, hostnames, credentials, or knowledge-base/task/session IDs in this public repository.
- **Checks before commit**: Run `make build`, `make test`, `make lint` (`ruff check`, `scripts/check_refs.py`, `basedpyright`, `gitleaks`), and `make format` (`ruff format`, `dprint fmt`). Use ASCII `--` rather than Unicode em-dashes in Markdown files, and add unit tests only where [.agents/rules/tests-verify-behaviour.md](.agents/rules/tests-verify-behaviour.md) requires them.
