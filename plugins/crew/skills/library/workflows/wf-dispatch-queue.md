---
id: wf-dispatch-queue
title: Dispatch queue
type: template
description: "Crew: rank ready tasks, present them to the user with a recommendation each, and dispatch workers on the approved ones as the composed workflow assigns roles."
tags: [wf-template, dispatch, queue]
---

## Obligations

1. **Find**: list tasks in graph flow order that are `queued` with no open `needs`, no unfinished children, and a goal and acceptance criteria; list qualifying `ready` tasks separately and failing ones with the failed check. Omit user-assigned, `review`, and in-progress tasks.
2. **Recommend**: give `dispatch`, `hold`, or `ask` per task with a one-clause reason in ranked order. If unanswered in session, record the list where the composed workflow specifies.
3. **Dispatch**: promote approved `ready` tasks to `queued`, prepare and dispatch each per the composed workflow, and report each start or verbatim failure. A caller's relay quoting user approval for named tasks counts as approval for those named tasks only.
4. **Record**: note approver and started worker (or hold reason) on each task.

## Must not

Start unapproved tasks, reorder the ranked list, rewrite tasks, or open a new run while an earlier list is unanswered.

## When to include

On user request, or when the queue is non-empty and workers are idle.
