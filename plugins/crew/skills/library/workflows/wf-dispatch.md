---
id: wf-dispatch
title: Dispatch
type: template
description: "Crew: dispatch a prepared task to run in a worker container under the composed workflow, with no child tasks."
tags: [wf-template, workflow, dispatch, worker, fast-path]
---

## Requirements

1. Confirm the task carries standalone instructions with durable GitHub or PKB outputs (no local-only paths).
2. Dispatch asynchronously via the dispatch server (multi-stage chain or single-task run per `polecat://guides/dispatch`); mint no extra child tasks.
3. End the turn immediately with zero polling loops or blocking waits.
4. On subsequent check-ins, catch up via the PKB feed and task list for settled `task.done`, `task.remanded`, and `review` items.

## When to include

When the composed workflow routes a prepared task to an isolated disposable worker container.
