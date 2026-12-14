---
id: wf-dispatch
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

## What this step does

Sends a prepared task to an isolated disposable polecat container (baked read-only plugin build, worker-scoped credentials, zero interactive `scratch` access, persisting only to GitHub or the PKB).

## Requirements

1. Verify the task already carries standalone instructions prepared per the composed workflow with durable GitHub or PKB outputs (no local-only or interactive `scratch` paths).
2. When the deployment routes completions through the unhandled-completion feed, ensure `origin_agent` is stamped on the task with the owning coordinator handle before launch (preserving any handle already set by the caller).
3. Resolve any concrete model ID strictly at container launch from the deployment's configured launch policy.
4. Launch the worker container asynchronously against the existing task; mint no child tasks.
5. Leave claim and release to the framework's release boundary, with no extra worker ceremony.
6. Report the dispatch outcome and end the turn immediately without blocking or polling: an external container job cannot be awaited in-session (unlike child runs inside your own session).

## When to include

When the composed workflow routes a prepared task to an isolated disposable worker container.
