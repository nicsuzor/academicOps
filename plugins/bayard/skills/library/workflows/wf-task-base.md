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
- **Output**: where the composed workflow and task specify in GitHub or the PKB (such as the task report, a PKB note, or a pushed GitHub branch / PR where authorized). Interactive `scratch` folders belong strictly to interactive containers and are inaccessible to disposable polecats, where nothing persists outside GitHub or the PKB.
- **Report**: the final message states what was done and, for each acceptance item, the evidence (output, path, commit) or why it is unmet.

## Rules

- One task by default. Parent a child under a session-scoped task only when that parent cannot finish without it in the same session; never create tasks yourself; name cross-repo, delayed, or follow-on work in the report for the crew to place through the graph-custodian role under the governing parent linked to the result.
- Read what you change in full before changing it.
- Needs no privileged access beyond what the composed workflow and task grant: no pushing, opening or merging pull requests, publishing, deploying, or sending anything unless the composed workflow authorizes it. If the work cannot finish without an unauthorized step, stop there and say so in the report.
- A refusal at the container boundary is a stop, never a workaround.
- Abstract upwards. When the work makes or changes a rule, instruction, tool or fix, place it at the widest class it governs that reaches no case or session it is not meant for. When fixing a fault, fix what should have prevented it, not only the instance.

## When to include

Every task.
