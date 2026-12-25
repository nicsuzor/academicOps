---
id: wf-reconcile
title: Graph reconciliation
type: workflow
alias: [wf-queue-sweep]
description: "Crew: bring the task graph back in line with reality, catch up, or check finished work against its acceptance criteria from the record alone (step 4 read-only when no changes are requested; needs knowledge-base, repository-host, and trace access) -- advance open asks, sync PRs and releases, clear agent work out of review, settle failed tasks and reset stale claims."
tags: [wf-template, reconcile]
---

Makes the graph true to the world strictly from the record alone (existing statuses, records, and verdicts); execution and substantive review belong to separate workflows. Scope: what changed since the last run, plus open asks and `review` tasks.

1. **Open asks**: check each against the knowledge base, pull requests, issues, releases and traces; release finished parts `done` and queue the next agent step. A closure the user made stands.
2. **Pull requests and releases**: match a PR to its task by the task id in its branch, title or body, or--when public-repo rules omit task ids--by the PR URL in task pointers/body or by repository plus title, summary, or commits. Merged or released means `done` at once. Closed unmerged: report it for routing. In this step, requeue a `done` task only on requested changes or failing checks; unmet acceptance criteria are step 4's.
3. **`review`**: keep it only for a prepared reserved action waiting on the user's decision or sign-off (including a prepared reply or form) under the delegated-authority rule; clear any user assignee, and move every other `review` task to `done`, `queued` (for agent work), `ready` (for the user's own hands-on errands), or `partial`.
4. **Evidence on its face**: check each completed unit of work -- both knowledge-base tasks and issue-tracked software work -- against its acceptance criteria for formal compliance from the record alone (never re-running or re-reviewing the work). A `done` knowledge-base task whose evidence does not meet its criteria goes back to `queued`; a software issue with unmet criteria routes a follow-on or fix issue via the task-intake skill (when the agent that briefed you says it coordinates the other crew agents itself, return it to that agent).
5. **Failed**: read the reason, then queue a fix, cancel what the failure made moot, or record a reserved action under the delegated-authority rule as a `review` decision.
6. **Stale**: `in_progress` with no live worker for about a day goes back to `queued`. Cancel only on evidence in the body (superseded, premise gone, user dropped it), never on age.
7. Write each task's body before its status, one task at a time; route any new follow-on or fix tasks (in the knowledge base or the owning repository's issue tracker) through the task-intake skill (when the agent that briefed you says it coordinates the other crew agents itself, return them to that agent), consolidated into actionable single-session tasks stopping dependent branches at unresolved forks and relying on the task-intake skill's single independent in-session task-plan review before creation.

## Output contract

One report: the window covered, then task ids for every status change, surfaced decision and cancellation.

## When to include

Catching up after an absence, before a briefing, on demand, or whenever finished work is checked against its acceptance criteria (step 4 alone, read-only, when the user asks for no changes).
