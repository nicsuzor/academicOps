---
id: wf-pr-move-along
title: Move a PR along
type: template
description: "Crew: take one open pull request to merged (needs GitHub access), or to a clearly recorded reason it cannot merge yet, under the repository's rules."
tags: [wf-template, pr, lifecycle]
---

## Obligations

1. **Base and consolidation**: target the repository's configured integration base, retargeting stray PRs. Consolidate related branches where `.agents/rules/` permits and close absorbed PRs.
2. **Merge authority**: check `.agents/rules/` and binding rule records for merge authority; unruled merges or merges to an outside-audience base require explicit user approval.
3. **Readiness**: green checks on the latest commit, workflow/repo review requirements met, feedback answered by commit or reasoned reply, finished draft marked ready.
4. **Land or hold**: rebase/update onto the integration base, resolve conflicts, re-run required checks and post-rebase reviews, and merge when authorized; else leave open with blocking reason recorded on PR and task.

## Must not

Merge with failing or pending required checks, unresolved change requests, or missing required approval.

## Output contract

PR merged, or left open with its blocking reason recorded.

## When to include

Moving one pull request toward merge.
