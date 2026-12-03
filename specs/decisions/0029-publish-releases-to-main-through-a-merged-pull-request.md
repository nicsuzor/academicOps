---
status: proposed
date: 2026-12-03
decision-makers: ["framework-owner"]
---

# Publish Releases to `main` Through a Merged Pull Request

## Context and Problem Statement

Each surface takes the framework's plugins from one place: command-line hosts with marketplace auto-update, and crew and polecat containers built from them, from academicOps `main` at session start; Antigravity from the GitHub Release tarballs; Claude app sessions (coordinators, threads, scheduled runs) from the claude.ai organisation's synced copy of the marketplace on `main`.

That synced copy lags. A fresh app coordinator on 2026-12-03 started with plugins 1.16.0, published to `main` on 2026-11-30, while `main` had since received 1.16.1 candidates, 1.17.0 and five 1.17.1 candidates, every one by direct push from `scripts/publish-dist-to-main.sh`. The owner's organisation help page says, in one place, that a sync runs on a merged pull request or a direct push, and in its "once enabled" paragraph that automatic sync "runs when a pull request that includes a plugin version bump is merged to the repository's default branch. Direct pushes to the default branch don't trigger a sync" ([Manage plugins for your organization](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)). The history fits the second reading with one manual sync after 1.16.0; it also fits automatic sync being switched off, which only the owner can see. Either way, a rule shipped in a release does not reach app sessions until someone presses Update, so app sessions can run without rules every other surface has, for an unbounded time.

How should a release reach `main` so that app sessions receive it without a manual step, without making them the test bed for unreleased candidates?

## Considered Options

1. **Change nothing.** The owner presses Update in organisation settings after each release.
2. **Alert when the synced version lags.** No API reports the synced version; the only reading is an app session's own start-up line.
3. **Point claude.ai at a stable-only branch.** Needs a second published branch and the owner to repoint the marketplace; the push to it would still be direct.
4. **Use release-please's pull request.** That pull request merges into `dev`, not `main`, and carries source, not the built marketplace.
5. **Publish full releases through a merged pull request.** For a full release, the publish script commits the build to a `publish/v<version>` branch, opens a pull request into `main` and merges it at once, so the merge is the event claude.ai syncs on. Candidates keep the direct push and do not sync.

## Decision Outcome

Chosen option 5, because it removes the manual step for every full release with the smallest change to the existing pipeline, and keeps candidates, which are tested in a container before release, off app sessions. Option 1 hands a recurring step to the owner and fails silently, as it did. Option 2 has nothing to read. Option 3 adds a branch and still needs the push to sync. Option 4 is a different pull request on a different branch.

- Class: a mechanism, the delivery channel for every rule to one surface. Audience: every session that installs from `main`, app sessions included; delivered by the release run; leakage none, provided direct pushes do not sync (below).
- A version with a pre-release part or build metadata keeps the direct push; only a plain `X.Y.Z` goes through the pull request.
- The script uses the token the release workflow already gives it (`GITHUB_TOKEN`, the identity allowed to write `main`) to open and merge the pull request, squashed under a `[skip ci]` title. A `GITHUB_TOKEN` merge starts no further workflow, so `build-extension.yml` does not re-run.
- Candidates stay off app sessions only if direct pushes do not sync, the help page's second reading; the first candidate after the first full release under this record settles which reading holds.
- It refuses to publish a version lower, in semantic-versioning order (a release ranks above its own candidates), than the one `main` already carries, and fails if the pull request cannot be opened or merged; there is no fallback to a direct push.
- `auto-retarget-pr.yml` leaves `publish/` branches alone.
- `specs/build-and-install.md` §2 states the full-release path.

Preconditions, checked on the first full release: the repository lets Actions open and merge pull requests into `main`; nothing on `main` requires a review the automation cannot give; claude.ai's "Sync automatically" is on for the marketplace.

### Consequences

- Good, because app sessions get each full release on the release run itself, with no step for a person.
- Good, because a failed publish shows on the release run.
- Bad, because a rule merged into `beta` reaches app sessions only at the next full release.
- Bad, because the three preconditions cannot be read from here; the first full release will fail red if one does not hold.
- Bad, because a candidate on `main` numbered ahead of the next full release would make that release refuse to publish; candidates are numbered from the next patch, so this needs a deliberate jump.
- It is failing if an app session's start-up line shows a plugin version older than the newest full release a day after that release, or shows a candidate version.

## Next review

After the first full release published this way: compare the version an app session loads at start with the release, and after the next candidate check that app sessions did not take it, which settles whether direct pushes sync; keep or revert.

## History

- 2026-12-03: proposed after a fresh app coordinator's start-up lacked rules merged that day and its plugins were behind `main` by release 1.17.0 and several candidates (academicOps#3857; alignment review REVISE, REVISE, PASS; full review on the pull request). Not measured.
