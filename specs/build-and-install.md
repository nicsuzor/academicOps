---
title: Branch topology, merge protection, and release pipeline
status: ready
---

# Branch topology, merge protection, and release pipeline

Canonical description of branch roles, PR protection, automated release publishing, and stray-PR retargeting for this repository. For contributor setup and commands, see [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Branch roles

- **`main` (distribution-only default branch)**: holds built plugin outputs at repo root (`<plugin>-claude/`, `<plugin>-agy/`, and the marketplace manifest inside `.claude-plugin`) for client auto-updates. Kept as GitHub's default branch so client installers resolve built artifacts directly; never treat `origin/main` as plugin source or open normal feature PRs against it.
- **`dev` (source branch and stable release line)**: holds finished releases. Work reaches it through a release branch (see [How work reaches `dev`](#how-work-reaches-dev)). `.github/workflows/release-please.yml` runs on pushes to `dev` (or by manual dispatch).
- **`release/vX.Y.Z` (open release branch)**: cut from `dev`, collects every change for the next release, and is what betas are built from. One is open at a time.

## How work reaches `dev`

The maintainer approves releases, not each change.

1. **Open**: when `git ls-remote --heads origin 'release/*'` shows no branch for the next version, cut `release/vX.Y.Z` from `dev`, named for the next version.
2. **Collect**: open every change, small fixes included, as a pull request against the open release branch, or against the dispatched base branch when one is set. Agents merge it once `Lint`, `Type Check` and `Pytest` pass, the review in [`FRAMEWORK-CHANGE.md`](FRAMEWORK-CHANGE.md) has passed, and every comment is answered. Nothing merges into `dev` without the maintainer's approval.
3. **Beta**: run `.github/workflows/publish-release.yml` on the release branch with `tag` set to `vX.Y.Z-beta.N`. It creates the tag, publishes the pre-release, and updates `main`, so installed clients run the beta. Fix what the betas show on the release branch, and publish another.
4. **Release**: once the betas have run in real use for a while with no open fault, open one pull request from the release branch to `dev`. The maintainer approves it, and it is squash merged. Give it a conventional-commit title, and list the user-visible changes in its body between `BEGIN_COMMIT_OVERRIDE` and `END_COMMIT_OVERRIDE`, one conventional-commit message each with a blank line between them, so that `release-please` puts each in the changelog. End the last message with a `Release-As: X.Y.Z` footer naming the branch's version; otherwise `release-please` works the version out from the commit types and can pick a different one from the betas.
5. **Tag**: the merge makes `release-please` open or update its version pull request against `dev`. The maintainer approves that too, and merging it tags and publishes the stable version.
6. **Close**: before merging, merge or close every pull request still open against the release branch, because GitHub deletes the branch on merge and points what is left at `dev`. After merging, cut the next release branch from `dev` and reopen unfinished work against it, moved with `git rebase --onto` so that it brings only its own commits. Never reuse a merged release branch: after a squash merge its history no longer matches `dev`.

## Why built files have their own branch

Built files never sit on a branch people edit, so they cause no merge conflicts. Tested on 28 December 2026 with Claude Code 2.1.358 and Antigravity 1.6.4:

| Install from | Claude Code | Antigravity |
| - | - | - |
| Default branch of a GitHub repository | yes | yes, by plugin folder as below; the bare repository URL installs every client's build in turn, and the last one wins |
| Another named branch | yes: `claude plugin marketplace add nicsuzor/academicOps#<branch>`, or `ref` on a `git-subdir` plugin source | yes: `agy plugin install https://github.com/nicsuzor/academicOps/tree/<branch>/<plugin>-agy` |
| Zip at a URL | yes: `archive` plugin source | no: it accepts only `github.com` repositories |
| `.tar.gz` on a GitHub Release | no: `archive` reads zip only | no |

Antigravity cannot install from a release download, so the built files need a branch. That branch does not have to be the default one.

## PR CI and branch protection

- **CI workflow**: `.github/workflows/pr-pipeline.yml` runs `Lint`, `Type Check`, and `Pytest` on pull requests (`opened`, `synchronize`, `reopened`) targeting `dev`, `main`, `v[0-9]*`, and `release/**`.
- **`dev` ruleset requirements**: live branch protection requires one approving code-owner review (dismissing stale reviews on push and requiring extra approval for unattributed changes) plus passing `Lint` and `Pytest`. Repository policy also requires answering every review comment before merge. Note that `.github/rulesets/pr-review-and-merge.yml` in the tree can lag live GitHub ruleset settings; verify live ruleset status when troubleshooting merge blocks.
- **Permissions**: fork pull requests receive read-only `GITHUB_TOKEN` without runner secrets and cannot self-merge.

## Automated release path onto `main`

- **Single writer**: `scripts/publish-dist-to-main.sh` is the sole writer to `main`. No human or agent pushes directly to `main`.
- **Release flow**: merging a `release-please` PR into `dev` runs `.github/workflows/release-please.yml` (creating the `vX.Y.Z` tag and GitHub Release), which triggers `.github/workflows/publish-release.yml` to run tests, validate version coherence (`build.version`), upload `dist/*.tar.gz`, and invoke `scripts/publish-dist-to-main.sh` to commit `[skip ci]` built outputs plus `.github/workflows/auto-retarget-pr.yml` onto `main`.
- **`release-please` pitfalls**: never overwrite the body of an open `release-please` PR (breaks release-PR parsing). Pin versions via `release-please-config.json` (`release-as`), not by hand-editing `.release-please-manifest.json` (which shifts the baseline).

## Diverting stray `main` PRs

- `.github/workflows/auto-retarget-pr.yml` (see [decisions/0004-divert-main-prs-and-honour-dispatched-base.md](decisions/0004-divert-main-prs-and-honour-dispatched-base.md)) retargets same-repository, non-`release-please*` PRs opened against `main` to `dev` (closing `dev -> main` PRs because GitHub forbids `base == head`, and failing closed on fork PRs before secret access), complemented by scheduled metadata sweeps on `main`. Retarget a diverted PR from `dev` to the open release branch.
- Diverted PRs run `dev` CI on the next `synchronize` push or manual dispatch (because `pr-pipeline.yml` omits `edited`).
- `.github/rulesets/main-requires-review.yml` must not be applied blindly: verify its bypass actor app ID matches the workflow token running `scripts/publish-dist-to-main.sh` (mismatched app IDs block automated release publishing).
