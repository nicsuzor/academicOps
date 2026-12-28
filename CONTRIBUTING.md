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

Open against the open release branch (`release/vX.Y.Z`), or against the dispatched base branch when one is set. Only the release branch itself goes to `dev`, as one squash-merged pull request after its betas have run for a while (`main` is distribution only, written by the release pipeline). See [How work reaches `dev`](specs/build-and-install.md#how-work-reaches-dev).

- Required PR checks run via [`.github/workflows/pr-pipeline.yml`](.github/workflows/pr-pipeline.yml) (`Lint`, `Type Check`, `Pytest`) on `dev`, `main`, `v[0-9]*`, and `release/**`.
- The `dev` ruleset requires one approving code-owner review (with stale reviews dismissed on push and extra approval for unattributed changes) plus passing `Lint` and `Pytest`. Answer every review comment before merge.
- See [`specs/build-and-install.md`](specs/build-and-install.md) for branch topology, pre-release lines, automated release publishing, and stray-PR retargeting.

Releases are cut by release-please on `dev`: merging its release pull request tags the version, and the tag builds every plugin and uploads the `<plugin>-claude.tar.gz` and `<plugin>-agy.tar.gz` archives to the GitHub Release. The release pipeline publishes the built plugins to `main`; no other branch holds built output. `CHANGELOG.md` is generated, never
hand-edited.
