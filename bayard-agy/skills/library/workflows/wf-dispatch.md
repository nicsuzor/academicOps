---
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [workflow, dispatch, worker, fast-path]
---

## What this step does

Sends existing work to a worker container. The worker has no plugins and no PKB access; the prepared task is its whole prompt, and its final message is written back to the task by the dispatch service.

## Requirements

1. The task carries standalone instructions prepared per the composed workflow just before dispatch, so it is complete without PKB access.
2. When the deployment routes completions through the unhandled-completion feed, ensure `origin_agent` is stamped on the task with the owning coordinator handle before launch (preserving any handle already set by the caller).
3. Start the worker against the existing task; no child tasks are minted.
4. Claim and release follow the framework's release boundary, with no separate claim or release ceremony inside the worker.
5. Report the dispatch outcome.
