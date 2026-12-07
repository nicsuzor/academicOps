---
id: wf-task-base
title: Task base
type: template
description: "Worker: the base every task carries -- goal, acceptance, where the output goes, and the report. Use alone for any task no narrower base fits."
tags: [wf-template, base, task]
---

## What this step does

Sets the minimum every task needs. Add nothing to a task that its ask or composed workflow does not require: review, sign-off, approval, or delivery steps run only when the composed workflow includes them, and output goes where the composed workflow and task specify.

## Task shape

- **Goal**: one sentence naming the end of a job one agent finishes in one session (never responsibility for keeping a state correct; cut longer-term targets into session-sized tasks under a governing parent).
- **Acceptance**: observable outcomes the worker itself delivers, one line each; word any guard on inputs as what to judge, never line numbers, mechanisms, external state guarantees, or acts after hand-back (review, CI, merge, deployment, someone reading it).
- **Output**: durable destination in GitHub or the PKB where the composed workflow and task specify (task report, PKB note, or pushed GitHub branch / PR where authorized) -- exclude `scratch` and container-local paths, which are inaccessible to disposable workers and lost on exit.
- **Report**: the final message states what was done and, for each acceptance item, the evidence (output, path, commit) or why it is unmet.

## Rules

- One task by default. Never pause, ask approval, or escalate mid-task; hand back on record (failures as `failed`, approval boundaries as `partial`, never `review`).
- Child tasks are strictly for same-session blockers the parent cannot finish without:
  - Isolated container workers create no tasks and return follow-up work in the final report.
  - In PKB-connected sessions, create follow-on tasks only when cross-repo, delayed, or external, routing creation through the graph-custodian role under the governing parent (`type: task`, never `type: epic`) with dependency (`needs`) edges and zero leaf `serves` edges -- never under the task that found it.
- Read what you change in full before changing it.
- Needs no privileged access beyond what the composed workflow and task grant: no pushing, opening or merging pull requests, publishing, deploying, or sending anything unless the composed workflow authorizes it. If the work cannot finish without an unauthorized step, stop there and say so in the report.
- A refusal at the container boundary is never bypassed with a workaround: trace the cause first (including whether your own input was wrong--fix bad input and retry, or report the mistake as your own); stop and report only an unresolvable boundary or tool fault. Never use `ssh`, `scp`, or remote `docker`/`kubectl` (or equivalent remote host/cluster escape) to reach another host or service, even to diagnose a fault; stop and report instead.
- Abstract upwards. When the work makes or changes a rule, instruction, tool or fix, place it at the widest class it governs that reaches no case or session it is not meant for. When fixing a fault, fix what should have prevented it, not only the instance.

## When to include

Every task.
