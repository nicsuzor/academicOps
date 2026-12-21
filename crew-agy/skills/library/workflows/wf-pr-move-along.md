---
id: wf-pr-move-along
alias: [wf-pr-clear, aops-wf-pr-merge-prep, wf-consolidated-pr]
description: "Crew: take one open pull request to merged (needs GitHub access), or to a fully prepared merge decision for Ida to route, under the repository's merge rules."
tags:
  - wf-template
  - pr
  - lifecycle
title: Move a PR along
type: template
---

## What this step does

Advances one open pull request.

## Steps

1. **Base**: target the repository's integration branch. Where the repository's rules allow and related branches belong together, consolidate them onto one feature branch and close the absorbed pull requests with a link.
2. **Ready**: checks green on the latest commit, required reviews done, every open comment answered by a commit or a reasoned reply. Mark a finished draft ready.
3. **Land or record the merge decision**: update onto the base and re-run checks. Where a standing merge ruling for the repository or quoted user approval of this pull request covers it, merge. Otherwise (unruled merge, Exception 2 in `exercise-authority`): leave the pull request ready to merge, write the decision in the task body with what it changes, what to watch and a recommendation, leave the task unassigned for Ida to route, and stop.

## Must not

Merge with failing or pending required checks, unresolved change requests, or without a standing merge ruling or quoted user approval for the pull request.

## When to include

Moving one pull request toward merge.
