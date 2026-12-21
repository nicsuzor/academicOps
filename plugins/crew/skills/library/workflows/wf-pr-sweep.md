---
id: wf-pr-sweep
title: PR sweep
type: template
description: "Crew: triage every open pull request in one or more repositories (needs GitHub access), queue the next step for each, and report a disposition for all of them."
tags: [wf-template, pr, sweep, triage]
---

Triage only: decide each PR's next step without merging, pushing fixes, or rebasing inline.

1. **List**: open PRs in target repositories, excluding WIP drafts and automated release PRs.
2. **Classify** against `.agents/rules/` and binding rule records: needs review, needs feedback addressed, ready awaiting approval, or authorized and ready to land.
3. **Queue**: match open PR tasks by PR or branch, or create the next step under the governing parent (never under the discovering or finished task). Record PRs awaiting approval with review summary and recommendation.
4. **Report** a disposition and queued task ID for every listed PR.

## Must not

Merge, push fixes, rebase inline, or merge a release PR without release approval.

## When to include

Periodic or on-demand triage of open pull requests.
