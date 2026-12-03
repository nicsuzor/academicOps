---
title: Task base
type: template
description: "Worker: the base every task carries -- goal, acceptance, where the output goes, and the report. Use alone for any task no narrower base fits."
tags: [base, task]
---

## What this step does

Sets the minimum every task needs. Add nothing to a task that its ask or composed workflow does not require: review, sign-off, approval, or delivery steps run only when the composed workflow includes them, and output goes where the composed workflow and task specify.

## Task shape

- **Goal**: one sentence naming the end of a job one agent finishes in one session (never responsibility for keeping a state correct; cut longer-term targets into session-sized tasks under a governing parent).
- **Acceptance**: observable outcomes the worker itself delivers, one line each; word any guard on inputs as what to judge, never line numbers, mechanisms, external state guarantees, or acts after hand-back (review, CI, merge, deployment, someone reading it).
- **Output**: where the composed workflow and task specify (for example: the answer itself, in the final report; commits on the working branch; a file at a shared location the task names). Never only in the container's own scratch space.
- **Report**: the final message states what was done and, for each acceptance item, the evidence (output, path, commit) or why it is unmet.

## Rules

- One task by default. Parent a child under a session-scoped task only when that parent cannot finish without it in the same session; never create tasks yourself; name cross-repo, delayed, or follow-on work in the report for the crew to place through the graph-custodian role under the governing parent linked to the result.
- Read what you change in full before changing it.
- Needs no privileged access: no pushing, opening or merging pull requests, publishing, deploying, or sending anything to anyone. If the work cannot finish without such a step, stop there and say so in the report.
- A refusal at the container boundary is a stop, never a workaround.

## When to include

Every task.
