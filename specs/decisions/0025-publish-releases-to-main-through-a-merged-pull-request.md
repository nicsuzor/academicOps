---
status: proposed
date: 2026-12-04
decision-makers: ["framework-owner"]
---

# Publish Releases to `main` Through a Merged Pull Request

## Context and Problem Statement

Claude app sessions (coordinators, threads, scheduled runs) load the framework's plugins from the claude.ai organisation's synced copy of the marketplace on `main`. claude.ai syncs that copy automatically only when a pull request carrying a plugin version bump is merged into the branch it follows; a direct push does not sync it ([Manage plugins for your organization](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)). Every release, candidates included, reached `main` as a direct push from `scripts/publish-dist-to-main.sh`. So app sessions stayed on whatever version the owner last synced by hand, while releases and candidates went on landing on `main`: no rule change in a release reached an app session until someone pressed Update. Any instruction the framework ships, a rule for every agent included, was therefore undelivered to a whole surface for an unbounded time. How should a release reach `main` so that every surface that installs from `main` receives it without a manual step?

## Considered Options

1. **Change nothing.** The owner presses Update in organisation settings after each release.
2. **A scheduled or manual sync job.** No API triggers a claude.ai sync, so nothing can be scheduled.
3. **Publish through a merged pull request.** The publish script commits the build to a `publish/v<version>` branch, opens a pull request into `main`, and merges it at once, so the merge is the event claude.ai syncs on.

## Decision Outcome

Chosen option 3, because it makes delivery to app sessions part of every release, with no step for a person. Option 1 hands a recurring step to the owner and fails silently whenever it is missed, as it did. Option 2 has no mechanism to call.

- The merge uses the release automation's own token, the identity already allowed to write `main`, and is squashed with a `[skip ci]` title so it starts no further build.
- If the pull request cannot be opened or merged, the publish step fails and the release run goes red; there is no fallback to a direct push.
- `auto-retarget-pr.yml` leaves `publish/` branches alone.

### Consequences

- Good, because every surface that installs from `main` gets each release, candidates included, on the release run itself.
- Good, because a failure to publish is visible on the release run.
- Bad, because publishing now needs the repository to let its automation open and merge pull requests into `main`; if a setting forbids it, releases fail until it is changed.
- Bad, because claude.ai syncs only if its "Sync automatically" setting is on, which only the owner can see.
- It is failing if an app session's start-up shows a plugin version older than the newest release on `main` a day after that release.

## Next review

After the first release published this way: check the version an app session loads at start against the release, and keep or revert.

## History

- 2026-12-04: app sessions were still on 1.16.0 while `main` carried 1.17.0 and five 1.17.1 candidates, all published by direct push; a fresh app coordinator's start-up text lacked rules merged since. Publishing moved to a merged pull request (academicOps#PR). Not measured.
