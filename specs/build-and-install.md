---
title: Branch topology, merge protection, and release pipeline
status: ready
---

# Branch topology, merge protection, and release pipeline

Canonical description of branch roles, PR protection, automated release publishing, and stray-PR retargeting for this repository. For contributor setup and commands, see [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Branch roles

- **`main` (distribution-only default branch)**: holds built plugin outputs at repo root (`<plugin>-claude/`, `<plugin>-agy/`, and the marketplace manifest inside `.claude-plugin`) for client auto-updates. Kept as GitHub's default branch so client installers resolve built artifacts directly; never treat `origin/main` as plugin source or open normal feature PRs against it.
- **`dev` (source branch and stable release line)**: all plugin source work targets `dev` (or an explicitly dispatched task base branch). `.github/workflows/release-please.yml` runs on pushes to `dev` (or by manual dispatch).
- **Pre-release lines (`rc/v2` and `v[0-9]*` / `release/**`)**: pre-release plugins are built via manual `.github/workflows/publish-release.yml` dispatches. Follow the active task or maintainer directive on whether changes to a pre-release line use pull requests or direct pushes.

## PR CI and branch protection

- **CI workflow**: `.github/workflows/pr-pipeline.yml` runs `Lint`, `Type Check`, and `Pytest` on pull requests (`opened`, `synchronize`, `reopened`) targeting `dev`, `main`, `v[0-9]*`, and `release/**`.
- **`dev` ruleset requirements**: live branch protection requires one approving code-owner review (dismissing stale reviews on push and requiring extra approval for unattributed changes) plus passing `Lint` and `Pytest`. Repository policy also requires answering every review comment before merge. Note that `.github/rulesets/pr-review-and-merge.yml` in the tree can lag live GitHub ruleset settings; verify live ruleset status when troubleshooting merge blocks.
- **Permissions**: fork pull requests receive read-only `GITHUB_TOKEN` without runner secrets and cannot self-merge.

## Automated release path onto `main`

- **Single writer**: `scripts/publish-dist-to-main.sh` is the sole writer to `main`. No human or agent pushes directly to `main`.
- **Release flow**: merging a `release-please` PR into `dev` runs `.github/workflows/release-please.yml` (creating the `vX.Y.Z` tag and GitHub Release), which triggers `.github/workflows/publish-release.yml` to run tests, validate version coherence (`build.version`), upload `dist/*.tar.gz`, and invoke `scripts/publish-dist-to-main.sh` to commit `[skip ci]` built outputs plus `.github/workflows/auto-retarget-pr.yml` onto `main`.
- **`release-please` pitfalls**: never overwrite the body of an open `release-please` PR (breaks release-PR parsing). Pin versions via `release-please-config.json` (`release-as`), not by hand-editing `.release-please-manifest.json` (which shifts the baseline).

## Diverting stray `main` PRs

- `.github/workflows/auto-retarget-pr.yml` (see [decisions/0004-divert-main-prs-and-honour-dispatched-base.md](decisions/0004-divert-main-prs-and-honour-dispatched-base.md)) retargets same-repository, non-`release-please*` PRs opened against `main` to `dev` (closing `dev -> main` PRs because GitHub forbids `base == head`, and failing closed on fork PRs before secret access), complemented by scheduled metadata sweeps on `main`.
- Diverted PRs run `dev` CI on the next `synchronize` push or manual dispatch (because `pr-pipeline.yml` omits `edited`).
- `.github/rulesets/main-requires-review.yml` must not be applied blindly: verify its bypass actor app ID matches the workflow token running `scripts/publish-dist-to-main.sh` (mismatched app IDs block automated release publishing).
