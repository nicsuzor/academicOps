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
- **Output**: where the composed workflow and task specify in GitHub or the PKB (such as the task report, a PKB note, or a pushed GitHub branch / PR where authorized). Interactive `scratch` folders belong strictly to interactive containers and are inaccessible to disposable polecats, where nothing persists outside GitHub or the PKB.
- **Report**: the final message states what was done and, for each acceptance item, the evidence (output, path, commit) or why it is unmet.

## Rules

- One task by default. Split only for a second repository or a wait on something outside the session.
- Read what you change in full before changing it.
- Needs no privileged access beyond what the composed workflow and task grant: no pushing, opening or merging pull requests, publishing, deploying, or sending anything unless the composed workflow authorizes it. If the work cannot finish without an unauthorized step, stop there and say so in the report.
- A refusal at the container boundary is a stop, never a workaround.

## When to include

Every task.
