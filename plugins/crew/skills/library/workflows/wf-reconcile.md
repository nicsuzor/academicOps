---
description: "Crew: bring the task graph back in line with reality (needs PKB, GitHub and trace access) -- advance open asks, sync PRs and releases, clear agent work out of review, settle failed tasks and reset stale claims."
id: wf-reconcile
alias: [wf-queue-sweep]
tags:
  - wf-template
  - reconcile
title: Graph reconciliation
type: template
---

## What this step does

Makes the graph true to the world, from the record alone. Never re-runs or re-reviews work. Scope: what changed since the last run, plus open asks and `review` tasks.

## Steps

1. **Open asks**: check each against the PKB, pull requests, issues, releases and traces; release finished parts `done` and queue the next agent step. A closure the user made stands.
2. **Pull requests and releases**: match a PR to its task by the task id in its branch, title or body. Merged or released means `done` at once. Closed unmerged: report it for routing. Requeue a `done` task only on requested changes or failing checks.
3. **`review`**: keep it only for a prepared reserved-action decision (Exceptions 1-4 in `exercise-authority`, with a recommendation, unassigned, for Ida to route); clear any user assignee, and move every other `review` task to `done`, `queued` or `partial`.
4. **Evidence on its face**: a `done` whose evidence does not meet its criteria goes back to `queued`.
5. **Failed**: read the reason, then queue a fix, cancel what the failure made moot, or record a reserved choice (Exceptions 1-4) as an unassigned `review` decision with a recommendation for Ida to route.
6. **Stale**: `in_progress` with no live worker for about a day goes back to `queued`. Cancel only on evidence in the body (superseded, premise gone, user dropped it), never on age.
7. Write each task's body before its status, one task at a time; follow-on tasks go through `/q`.

## Output contract

One report: the window covered, then task ids for every status change, surfaced decision and cancellation.

## When to include

Catching up after an absence, before a briefing, or on demand.
