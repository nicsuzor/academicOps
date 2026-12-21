---
title: Triage open GitHub issues
type: template
description: "Crew: work a repository's open-issue backlog in bounded batches -- close what is verifiably fixed, fix small live bugs, and annotate the rest. Not for a single named issue."
tags: [github, issues, triage, backlog, maintenance, batch]
---

# Triage open GitHub issues

Works down an issue backlog in bounded passes of about ten issues, one worker, one branch. Close, never delete; every close carries a one-line reason naming what was checked.

## Inputs

The repository and its integration branch; optionally a selector (label, age, or milestone). With none, take the oldest issues first.

## One pass

1. **Slice**: take the oldest N matching open issues, keeping same-subsystem issues together so parallel passes do not collide.
2. **Disposition each issue**:
   - _Resolved or obsolete_: verify against current code, then close with a one-line reason naming what was checked.
   - _Small live bug_: fix in this pass and close on the fix.
   - _Larger, ambiguous, or blocked_: leave open with a comment stating concretely what it waits on.
   - If a claim cannot be verified, annotate; never close on a guess.
3. **Land**: use one branch off the integration branch and keep the suite green at the end (a fix that would redden it is annotated instead). Merge per the repository's merge rules, or leave the pull request ready when human approval is required.
4. **Record**: note closed issues, annotated issues, what merged, and suite state where the next pass will look.

## Bounds

- Run at most two or three passes in parallel, sliced by subsystem.
- Verification is per issue, never per batch.
- Do not widen a slice mid-pass.
