---
id: wf-pr-move-along
description: "Crew: take one open pull request to merged (needs GitHub access), or to a clearly recorded reason it cannot merge yet, under the repository's merge rules."
tags:
  - wf-template
  - pr
  - lifecycle
title: Move a PR along
type: template
---

## What this step does

Advances one open pull request under the composed workflow and repository rules.

## Obligations

1. **Base and consolidation**: Target the repository's configured integration base branch, retargeting PRs pointing elsewhere. Where repository rules permit and related branches belong together, consolidate them onto a shared feature branch targeting that integration base and close absorbed PRs.
2. **Merge authority**: read the repository's merge rules and the user's standing rulings. A merge no ruling covers needs the user's approval; when a calling agent relays the user's approval for that specific PR quoting the user's words, proceed with that merge without re-asking (that approval covers only the named PR, never wider or later merges). Never merge to a base with an outside audience without approval.
3. **Get it ready**: checks green on the latest commit, any review requirements set by the composed workflow and repository rules satisfied, and open feedback answered by a commit or a reasoned reply. Mark a finished draft ready.
4. **Land or hold**: where a ruling or the user's approval covers it, rebase or update onto the integration base, resolve conflicts, re-run required checks and post-rebase reviews, and merge. Otherwise leave it open with the blocking reason recorded on the PR and its task.

## Must not

Merge with failing or pending required checks, unresolved change requests, or missing required approval.

## Output contract

The PR merged, or left open with its blocking reason recorded.

## When to include

Moving one pull request toward merge.
