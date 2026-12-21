---
id: wf-dispatch
title: Dispatch
type: template
alias: [wf-dispatch-queue]
description: "Crew: send prepared tasks to disposable worker containers, including queued work the user approves, then catch up from the feed without polling."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

## What this step does

Sends prepared tasks to disposable polecat workers through the `ops` portal and leaves them to run. Launch policy, credentials and the tool contract are in `polecat://guides/dispatch`.

## Steps

1. **Choose** (only when the user asks to move queued work): list `queued` tasks with acceptance items and no open `depends_on`, in ranked order, each with `dispatch`, `hold` or `ask` and a one-clause reason. Dispatch only what the user approves; a relay quoting the user's approval of named tasks covers those tasks only.
2. **Check** each task states its goal, acceptance and a GitHub or PKB output, never a local path.
3. **Launch**: `polecat_dispatch_chain` for multi-stage work, `polecat_run_worker` for one task. Report each as started, or its error verbatim.
4. **End the turn.** Never poll; the reactor advances chains.
5. **Catch up** on the next turn from `feed` (your last `since_seq`) and `list_tasks` (`review`, `released_since`), as `pkb://guides/task-graph` describes.

## When to include

Any job a worker container runs.
