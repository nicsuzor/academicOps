---
id: wf-task-base
title: Task base
type: template
description: "Worker: the base every task carries -- goal, acceptance, where the output goes, and the report. Use alone for any task no narrower base fits."
tags: [wf-template, base, task]
---

Sets the minimum every task needs; add nothing the ask or composed workflow does not require.

## Task shape

- **Goal**: single-session end state (never ongoing state maintenance).
- **Acceptance**: observable executor deliverables, one line each; judgment-worded input guards; no line numbers, mechanisms, or post-exit acts.
- **Output**: durable GitHub or PKB destination (never `scratch` or container-local paths).
- **Report**: final message with evidence per acceptance item (or why unmet).

## Rules

- One task by default; never pause, ask approval, or escalate mid-task (failures as `failed`, approval boundaries as `partial`, never `review`). Container workers create no tasks (return follow-ups in the report); PKB-connected sessions route follow-ons per `crew:q`.
- Read what you change in full before changing it, and stay within workflow-granted privileges (no unrequested push, PR, merge, publish, deploy, or send).
- Never bypass container boundaries or use `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service; stop and report instead.
- Abstract upwards: place rules, instructions, tools, and fixes at the widest class they govern without overreaching.

## When to include

Every task.
