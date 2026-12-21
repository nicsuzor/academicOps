---
id: wf-pr-sweep
alias: [wf-pr-attention-sweep, aops-triage-open-issues, wf-issue-triage]
description: "Crew: triage the open pull requests and issues in one or more repositories (needs GitHub access), queue the next step for each, and record merge decisions for Ida to route on unruled merges."
tags:
  - wf-template
  - pr
  - issues
  - sweep
  - triage
title: PR and issue sweep
type: template
---

## What this step does

Sorts open pull requests and issues by what each needs next. It decides; it does not do the next step itself.

## Pull requests

1. List open pull requests, leaving out work-in-progress drafts and automated release pull requests.
2. Classify each against the repository's merge rules: needs review, needs its feedback addressed, ready to land under a ruling, or ready for an unruled-merge decision.
3. For each that needs agent work, find its open task by pull request or branch, or have `/q` place one.
4. For each unruled merge (Exception 2 in `exercise-authority`): write the decision on its task (unassigned, for Ida to route) with what it changes, what to watch, and a recommended action with a one-sentence reason. Never assign it to the user or hand them something to read.

## Issues

- Resolved or obsolete, checked against the current code: close it with a one-line reason naming what was checked.
- A live bug or request: find or place its task with `/q`.
- Ambiguous or blocked: leave it open with a comment saying what it waits on. Never close on a guess.

## Must not

Merge, push fixes or rebase.

## Output contract

A disposition for every pull request and issue listed, with the task id of each queued next step, and each recorded merge decision.

## When to include

Periodic or on-demand triage of a repository's open pull requests or issues.
