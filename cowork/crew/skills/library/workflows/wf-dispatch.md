---
id: wf-dispatch
title: Dispatch
type: workflow
alias: [wf-dispatch-queue]
description: "Crew: send prepared queued tasks to disposable worker containers, then catch up from the feed without polling."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

Adapter binding worker-container delegation to disposable `polecat` worker containers and the PKB task queue (leaving them to run as one way to hand off delegated work). Task selection and feed catch-up follow `pkb://instructions` and `pkb://guides/task-graph` (the canonical guides owning the PKB task-queue API); container readiness, credentials, and launch mechanics follow `polecat://guides/dispatch` (the canonical guide owning container launch).

1. **Choose** (when moving queued work): review ready queued tasks in ranked order per `pkb://guides/task-graph` (the canonical task-queue guide), each with `dispatch` or `hold` and a one-clause reason. Dispatch every ready task within delegated authority without asking; hold only for an unapproved reserved action, recorded per the delegated-authority rule (`exercise-authority`).
2. **Verify and launch**: confirm task readiness and launch per `polecat://guides/dispatch` (the canonical container-launch guide); mint no extra child tasks. Report each as started, or its error verbatim.
3. **End the turn.** Never poll; dependent task chains advance automatically.
4. **Catch up** on the next turn from the PKB task feed and task list per `pkb://instructions` and `pkb://guides/task-graph` (the canonical guides owning the task-queue API).

## When to include

Any job a worker container runs.
