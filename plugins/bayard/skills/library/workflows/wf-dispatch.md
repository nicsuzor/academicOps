---
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [workflow, dispatch, worker, fast-path]
---

## What this step does

Sends existing work to a polecat worker container. Polecats live in totally disposable containers (loading the image's baked read-only plugin build with worker-scoped credentials and zero access to interactive-container `scratch` folders); nothing persists on exit except what is saved to GitHub or the PKB.

## Requirements

1. The task carries standalone instructions prepared per the composed workflow just before dispatch, so it is complete without PKB access and references zero interactive-container `scratch` or local-only paths.
2. When the deployment routes completions through the unhandled-completion feed, ensure `origin_agent` is stamped on the task with the owning coordinator handle before launch (preserving any handle already set by the caller).
3. Start the worker against the existing task; no child tasks are minted.
4. Claim and release follow the framework's release boundary, with no separate claim or release ceremony inside the worker.
5. Report the dispatch outcome.
