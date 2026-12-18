---
id: wf-dispatch
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

## What this step does

Sends a prepared task to an isolated disposable polecat container via the polecat MCP (`polecat://guides/dispatch` for launch policy, credentials, and tool contract).

## Requirements

1. Verify the task already carries standalone instructions prepared per the composed workflow with durable GitHub or PKB outputs (no local-only or interactive `scratch` paths).
2. Stamp `origin_agent` with the owning coordinator handle when the deployment routes completions through the unhandled-completion feed (preserving any existing handle).
3. Launch the worker container asynchronously against the existing task per `polecat://guides/dispatch`; mint no child tasks.
4. Report the dispatch outcome and end the turn immediately without blocking or polling.

## When to include

When the composed workflow routes a prepared task to an isolated disposable worker container.
