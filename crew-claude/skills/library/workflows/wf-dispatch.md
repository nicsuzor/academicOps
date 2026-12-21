---
id: wf-dispatch
title: Dispatch
type: template
alias: [wf-dispatch-queue]
description: "Crew: send prepared queued tasks to disposable worker containers, then catch up from the feed without polling."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

Sends prepared tasks to disposable polecat workers through the `ops` portal and leaves them to run. Launch policy, credentials and the tool contract are in `polecat://guides/dispatch`.

1. **Choose** (when moving queued work): list `queued` tasks with acceptance items and no open `depends_on`, in ranked order, each with `dispatch` or `hold` and a one-clause reason. Dispatch every ready task within delegated authority without asking. Hold only for an unapproved reserved action (Exceptions 1-4 in `exercise-authority`), recording the decision and recommendation on the task (unassigned) for Ida to route.
2. **Check** each task states its goal, acceptance and a GitHub or PKB output, never a local path.
3. **Launch**: `polecat_dispatch_chain` for multi-stage work; for one task, `polecat_run_worker` only when it needs nothing but its repo and the knowledge base, otherwise `polecat_run_crew` with `task_id` (bare workers load no plugins, so reviews, skills and other portals need crew); mint no extra child tasks. Report each as started, or its error verbatim.
4. **End the turn.** Never poll; the reactor advances chains.
5. **Catch up** on the next turn from `feed` (your last `since_seq`) and `list_tasks` (`review`, `released_since`), as `pkb://guides/task-graph` describes.

## When to include

Any job a worker container runs.
