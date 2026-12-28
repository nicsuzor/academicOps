# academicOps -- Copilot Coding Agent Instructions

## Project Overview

academicOps (aops) is a Python framework for managing academic workflows through
LLM-driven automation with structured enforcement, task management, and governance.

## Build & Test

```bash
# Install dependencies (Python 3.11+, managed by uv)
uv sync --dev

# Run tests (parallel by default, excludes slow tests)
uv run pytest

# Run specific test file
uv run pytest tests/test_hooks.py -v

# Lint and format (MUST pass before committing)
uv run ruff check --fix . && uv run ruff format .  # Python
uv run dprint fmt                                     # Markdown/JSON/TOML

# Type checking
uv run basedpyright
```

## Project Structure

```text
academicOps/
├── .agents/                 # Project-local rules and skills for working ON this repo
│   ├── rules/               # Repo-local integrity rules (axioms live in plugins/crew/rules/)
│   └── skills/              # Meta skills for this repo's own dev workflow
├── .github/
│   └── workflows/           # GitHub Actions (PR pipeline, lint, pytest, typecheck)
├── lib/                     # Shared source, injected into plugins at build time
│   ├── hooks/               # Shared hook runtime
│   └── py/                  # Shared Python helpers
├── build/                   # Build system (build.py, install.py, client adapters)
├── plugins/                 # Plugin sources: crew, ida, ida-telegram, telegram-group-channel, tools
│   └── crew/rules/          # Universal axioms (single source of truth)
├── tests/                   # Test suite, mirroring the source structure
└── specs/                   # Design specifications
```

## Coding Conventions

### Python

- **Python 3.11+** required.
- **Fail-fast**: No defaults, no fallbacks, no silent failures. Raise exceptions early.
- **Type hints**: Use throughout. Pydantic for data models.
- **Imports**: Use absolute imports from `plugins/<plugin>/hooks/`.
- **Line length**: 100 characters (ruff configured).
- **Tests**: Place in `tests/` at repo root, NOT inside `plugins/`. Mirror the source structure.

### Commit Messages

Use descriptive messages that say what changed and why.

### Key Principles (from `plugins/crew/rules/`)

- **`do-one-thing`**: Complete the assigned task without unasked features or scope creep (incidental cleanup of mistakes or stale clutter belongs to `standard-you-walk-by`).
- **`standard-you-walk-by`**: Fix incidental mistakes or stale information you notice (quick cleanup in the background immediately; you may dispatch a worker if complex).
- **`halt-on-failure`**: No custom workarounds, silent fallbacks, or `--no-verify`/`--force`/skip flags. If a tool fails and no equivalent authorized tool can do the job under the same authority, identity, and safeguards, halt and report (another adequate tool is not a workaround unless a stated reason limits the route; still report and fix or track broken tools to done).
- **`single-source-of-truth`**: Never create backup files (`.bak`, `_old`). Git is the backup system.
- **`honest-epistemics`**: Check actual state, never assume.
- **No single-use scripts.** Add a test only where `.agents/rules/tests-verify-behaviour.md` calls for one.

### What NOT to Do

- Do NOT modify files under `.agents/rules/` without following `.agents/rules/enforcement-changes.md`.
- Do NOT add tests inside `plugins/` -- tests go in the root `tests/` directory.
- Do NOT create backup or archive files -- git is the backup system.
- Do NOT disable pre-commit hooks or CI checks.
- Do NOT modify `.github/workflows/` without explicit justification.

## Pre-commit & CI Checks

This repo uses pre-commit hooks (`gitleaks`, `ruff`, `no-em-dashes`, `markdownlint-cli2`,
`dprint`, and orphan-markdown checks -- see `.pre-commit-config.yaml`). Run `make lint`
(`ruff check`, `scripts/check_refs.py`, `basedpyright`, `gitleaks`) and `make format`
before committing.

## PR Pipeline

Open PRs against the open `release/vX.Y.Z` branch (only that branch goes to `dev`; `main` is distribution only); they run `.github/workflows/pr-pipeline.yml` (Lint, Type Check, Pytest).
Write clear PR descriptions explaining what changed and why.
