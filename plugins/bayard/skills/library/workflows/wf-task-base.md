---
title: Task base
type: template
description: "Worker: the base every task carries -- goal, acceptance, where the output goes, and the report. Use alone for any task no narrower base fits."
tags: [base, task]
---

## What this step does

Sets the minimum every task needs. Add nothing to a task that its ask or composed workflow does not require: review, sign-off, approval, or delivery steps run only when the composed workflow includes them, and output goes where the composed workflow and task specify.

## Task shape

- **Goal**: one sentence naming the end state.
- **Acceptance**: observable outcomes the worker itself delivers, one line each; never line numbers, mechanisms, or acts after hand-back (review, CI, merge, deployment, someone reading it).
- **Output**: where the composed workflow and task specify (for example: the answer itself, in the final report; commits on the working branch; a file at a shared location the task names). Never only in the container's own scratch space.
- **Report**: the final message states what was done and, for each acceptance item, the evidence (output, path, commit) or why it is unmet.

## Rules

- One task by default. Split only for a second repository or a wait on something outside the session.
- Read what you change in full before changing it.
- Needs no privileged access: no pushing, opening or merging pull requests, publishing, deploying, or sending anything to anyone. If the work cannot finish without such a step, stop there and say so in the report.
- A refusal at the container boundary is a stop, never a workaround.
- Abstract upwards: frame the task at the general class the ask belongs to, raised as high as it goes without reaching unintended cases or sessions; when fixing a fault or changing a rule, fix at that level (what should have prevented it) rather than patching the instance.

## When to include

Every task.
