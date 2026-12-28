# Contributing

For people developing academicOps itself. Installing it for your own work starts
at [`README.md`](README.md).

## Setup

```bash
git clone git@github.com:nicsuzor/academicOps.git && cd academicOps
uv sync
make build         # assemble every plugin for both clients
uv run pre-commit install
```

## Before you change anything

Read [`.agents/CORE.md`](.agents/CORE.md) for the layout, plugin boundaries, and
rules that bind agents and people working in this repository, and
[`specs/FRAMEWORK-CHANGE.md`](specs/FRAMEWORK-CHANGE.md) for the framework
change, review, and live-tuning guide.

## Checks

```bash
make test             # uv run pytest tests/ (unit tests only; fast)
make test-integration # uv run pytest -m integration tests/ (runs integration tests)
make test-all         # uv run pytest -m "" tests/ (runs all tests)
make lint             # ruff check, reference check, basedpyright, gitleaks
make format           # ruff format + dprint fmt
make build            # must assemble every plugin for both clients without error
```

Run `make format` before committing. Pre-commit runs `dprint fmt` over markdown,
JSON, and TOML files; and `uv run ruff format` / `uv run ruff check --fix` for Python files.

## Pull requests

Open against `dev`, the source branch (`main` is distribution only, written by the release pipeline), or against the dispatched base branch when one is set. Structure the body as a reviewer-decision aid -- the sections are pre-filled from [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md).

Answer every review comment before merge. Required checks, branches, and how releases are cut are in [`specs/build-and-install.md`](specs/build-and-install.md). `CHANGELOG.md` is generated, never
hand-edited.
