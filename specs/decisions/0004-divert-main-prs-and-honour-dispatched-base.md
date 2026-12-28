# Keep `dev` as the Source Branch and `main` as Distribution Only

## Context and Problem Statement

`nicsuzor/academicOps` has two branch roles. `dev` is the source branch and where `release-please.yml` runs. `main` is the GitHub default branch and holds built plugin directories, written only by the release pipeline (`scripts/publish-dist-to-main.sh`). Bare `gh pr create` and the web UI target the default branch, so stray PRs land on `main`. Which branch is the source, and how do changes reach it without the maintainer approving each one?

- **Goal**: the maintainer approves tried releases, not each change, and built files cause no merge conflicts.
- **Principles served ([VISION.md](../VISION.md))**: `Simple wins`, `Nothing certifies itself` (each change still gets its independent review).

## Decision

`dev` is the source branch; `main` is distribution only. Changes collect on an open `release/vX.Y.Z` branch, or the dispatched base when one is set. Agents merge them there after checks and review. Betas are built from the release branch, and once they have been deployed for a while it is squash merged to `dev` on the maintainer's approval ([steps](../build-and-install.md#how-work-reaches-dev)). `.github/workflows/auto-retarget-pr.yml` retargets non-release PRs opened against `main` to `dev` and closes a `dev` -> `main` PR; `release-please*` PRs are left alone. Lint, Pytest and Type Check run on pushes to `dev`.

## Considered Options

- **Collapse onto `main` as a single trunk.** Rejected by the maintainer: it was not authorised and is reverted.
- **`dev` source, `main` distribution (chosen).** Keeps built output out of the working branch, at the cost of the retarget workflow.
- **Install from GitHub Releases, with no built branch.** Rejected: Antigravity installs only from a GitHub repository or a local folder.
- **Source on the default branch, built files on another branch.** Possible since both clients install from a named branch, but not adopted: the layout is unchanged.
- **Each change to `dev` on the maintainer's approval.** Rejected by the maintainer: "i don't want to be approving little PRs all the time."

## Consequences

- Good: the maintainer approves releases, not changes.
- Good: source and built output stay separate; installs come from `main` and the GitHub Release archives.
- Bad: a beta reaches everyone who installs from `main` before the maintainer approves the release, and an urgent stable fix has to wait for or displace the open beta.
- Bad: no ruleset protects `release/**`, so checks and review before a merge there rest on instructions.
- Bad: `auto-retarget-pr.yml` must keep running on `main`, and `main` still carries old `plugins/ida/*` source files until they are removed.
- What would show it wrong: small pull requests still wait on the maintainer, or the release merge meets conflicts.

## Delivery

- **Audience**: anyone changing this repository.
- **Paths**: `.agents/CORE.md`, loaded at session start (read); `CONTRIBUTING.md` and `specs/build-and-install.md`, opened on demand (read); `.github/copilot-instructions.md`, loaded by Copilot (inferred).
- **Leakage**: None. Nothing under `plugins/` changes.
- **Placement**: this repository's own files. A plugin rule would reach every repository, and other repositories have their own merge rules.

## History

- **2026-12-12 (PR #3910)**: first kept `main` as distribution and diverted PRs to `beta`.
- **2026-12-16**: a switch to a single `main` trunk was made and then reverted by the maintainer. This record states the settled position.
- **2026-12-28**: changes went to `dev` one pull request at a time; they now collect on a release branch, at the maintainer's direction.
