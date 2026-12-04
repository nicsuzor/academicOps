---
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [workflow, dispatch, worker, fast-path]
---

## What this step does

Sends existing work to a polecat worker container. Polecats live in totally disposable containers (loading the image's baked read-only plugin build with worker-scoped credentials and zero access to interactive-container `scratch` folders); nothing persists on exit except what is saved to GitHub or the PKB.

## Requirements

1. The task carries standalone instructions prepared per the composed workflow just before dispatch, referencing zero interactive-container `scratch` or local-only paths.
2. Start the worker against the existing task; no child tasks are minted.
3. Claim and release follow the framework's release boundary, with no separate claim or release ceremony inside the worker.
4. Report the dispatch outcome.
