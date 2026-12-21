---
id: wf-finish
title: Task completion
type: template
default: true
description: "Worker: how a task ends -- output where the composed workflow and task specify, acceptance ticked with evidence, one release status."
tags: [wf-template, finish, lifecycle, default]
---

1. Tick each acceptance item only with its evidence; leave unmet items unticked with the reason.
2. End with one status (via release mechanism or container final report):
   - `done`: all in-scope items met (never wait for review, CI, merge, or use).
   - `partial`: in-scope work remains or needs access/approval the worker lacks; name it in `reason`.
   - `failed`: criteria cannot be met; state the cause.

## When to include

Every task (default).
