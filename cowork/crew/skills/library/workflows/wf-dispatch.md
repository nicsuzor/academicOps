---
id: wf-dispatch
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

## What this step does

Sends a prepared task or multi-stage chain to an isolated disposable polecat container via the `ops` portal (`polecat_dispatch_chain` or `polecat_run_worker`; see `polecat://guides/dispatch` for launch policy, credentials, and tool contract).

## Requirements

1. Verify the task already carries standalone instructions prepared per the composed workflow with durable GitHub or PKB outputs (no local-only or interactive `scratch` paths).
2. Dispatch asynchronously via the `ops` portal using `polecat_dispatch_chain` (for multi-stage `code-pr`, `human-decision`, or `direct-mutation` workflows enrolled in the SSE Role Reactor) or `polecat_run_worker` (for single-task runs per `polecat://guides/dispatch`); mint no extra child tasks.
3. Touch-and-release: report the dispatch outcome and end the turn immediately with zero polling loops or blocking waits.
4. On subsequent turns or check-ins, perform just-in-time coordinator catch-up via `pkb_feed` / `pkb feed` (advancing `since_seq` or filtering by `project` / `task_id`) and `pkb_list_tasks` / `list_tasks` (`released_since` / `review`) to collect settled `task.done`, `task.remanded`, and `review` items (MCP portals expose `pkb_*`-prefixed names; direct local mounts expose unprefixed names).

## When to include

When the composed workflow routes a prepared task to an isolated disposable worker container.
