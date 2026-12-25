---
id: wf-dispatch
title: Dispatch
type: workflow
alias: [wf-dispatch-queue]
description: "Crew: send prepared queued tasks to disposable worker containers, then catch up from the feed without polling."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

Sends prepared tasks to disposable polecat workers and leaves them to run: one way to hand off delegated work. Task selection and feed catch-up follow `pkb://instructions` and `pkb://guides/task-graph`; container readiness, credentials, and launch mechanics follow `polecat://guides/dispatch`.

1. **Choose** (when moving queued work): review ready queued tasks in ranked order (`pkb://guides/task-graph`), each with `dispatch` or `hold` and a one-clause reason. Dispatch every ready task within delegated authority without asking; hold only for an unapproved reserved action, recorded per `exercise-authority`.
2. **Verify and launch**: confirm task readiness and launch per `polecat://guides/dispatch`; mint no extra child tasks. Report each as started, or its error verbatim.
3. **End the turn.** Never poll; the reactor advances chains.
4. **Catch up** on the next turn from the PKB task feed and task list per `pkb://instructions` and `pkb://guides/task-graph`.

## When to include

Any job a worker container runs.
