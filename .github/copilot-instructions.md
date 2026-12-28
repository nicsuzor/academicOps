# academicOps -- Copilot instructions

Follow [`AGENTS.md`](../AGENTS.md) and [`.agents/CORE.md`](../.agents/CORE.md), which link to the rules. Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](../CONTRIBUTING.md). The layout and plugins are in [`README.md`](../README.md).

- Python 3.11 or later, with type hints and absolute imports. Pydantic for data models. Lines up to 100 characters.
- Tests go in `tests/` at the repository root, never inside `plugins/`.
- Justify any change to `.github/workflows/` in the pull request.
