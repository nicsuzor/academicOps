# Keep `dev` as the Source Branch and `main` as Distribution Only

## Context and Problem Statement

`nicsuzor/academicOps` has two branch roles. `dev` is where work is done and where `release-please.yml` runs. `main` is the GitHub default branch and holds built plugin directories, written only by the release pipeline (`scripts/publish-dist-to-main.sh`). Bare `gh pr create` and the web UI target the default branch, so stray PRs land on `main`. Which branch is the source?

## Decision

`dev` is the source branch; `main` is distribution only. Non-release PRs open against `dev`, or the dispatched base when one is set. `.github/workflows/auto-retarget-pr.yml` retargets non-release PRs opened against `main` to `dev` and closes a `dev` -> `main` PR; `release-please*` PRs are left alone. Lint, Pytest and Type Check run on pushes to `dev`. The stale `beta` branch is to be retired.

## Considered Options

- **Collapse onto `main` as a single trunk.** Rejected by the maintainer: it was not authorised and is reverted.
- **`dev` source, `main` distribution (chosen).** Keeps built output out of the working branch, at the cost of the retarget workflow.

## Consequences

- Good: source and built output stay separate; installs come from `main` and the GitHub Release archives.
- Bad: `auto-retarget-pr.yml` must keep running on `main`, and `main` still carries old `plugins/ida/*` source files until they are removed.

## History

- **2026-12-12 (PR #3910)**: first kept `main` as distribution and diverted PRs to `beta`.
- **2026-12-16**: a switch to a single `main` trunk was made and then reverted by the maintainer. This record states the settled position.
