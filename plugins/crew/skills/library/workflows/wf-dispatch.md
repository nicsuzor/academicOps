---
id: wf-dispatch
title: Dispatch
type: workflow
alias: [wf-dispatch-queue]
description: "Crew: send prepared queued tasks to disposable worker containers, end the turn, and catch up from the feed on the next turn."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

Sends prepared tasks to disposable worker containers and leaves them to run (one way to hand off delegated work). Task selection and feed catch-up follow the task tracker's instructions and task-graph guide; container readiness, credentials, and launch mechanics follow the worker dispatcher's guide.

1. **Choose** (when moving queued work): review ready queued tasks in ranked order per the task-graph guide, each with `dispatch` or `hold` and a one-clause reason. Dispatch every ready task within delegated authority without asking; hold only for an unapproved reserved action, recorded per the delegated-authority rule (`exercise-authority`).
2. **Verify and launch**: confirm each queued task's readiness and launch that task as prepared per the worker dispatcher's guide. Report each as started, or its error verbatim.
3. **End the turn.** Dependent task chains advance automatically; resume from the feed on the next turn.
4. **Catch up** on the next turn from the task tracker's feed and task list per its instructions and task-graph guide.

## When to include

Any job a worker container runs.
