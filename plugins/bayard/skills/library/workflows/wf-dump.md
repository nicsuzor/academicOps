---
title: Session exit and handover
type: template
id: wf-dump
alias: [dump, wf-dump]
description: "Crew: session exit and handover -- emergency stop on user command or routine wrap-up committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a handover report."
tags: [wf-template, dump, handover, lifecycle]
---

## What this step does

Governs session exit and handover. On user-invoked emergency handover, halts active execution immediately and wraps up work as it stands; on routine wrap-up, finishes handover steps in order.

## Procedure

1. **Save and push work**: Stage specific modified files (never `add -A`), commit with partial state noted if incomplete, and push or persist non-git outputs only at the shared location specified by the composed workflow or `## Output`. Evidence: branch name and commit SHA.
2. **Retroactive tasks (interactive sessions only)**: Where task tracking applies and an interactive session edited repository files without an assigned task or recovered from a significant operational fault, mint a retroactive task (`classification: chore|implementation`, 5-section body) and release it `done`. Isolated workers never mint retroactive tasks. Evidence: task ID or `none`.
3. **Capture durable facts**: Persist settled decisions, constraints, verified current-state findings, or KB corrections (excluding exploratory thinking aloud) to the durable store directed by the composed workflow, or record them under `Durable facts` in `## Report` when isolated. Evidence: note/store pointer or `none`.
4. **Release claimed tasks (children first)**: Refetch each claimed task, update `## Report` with original ask/criteria, release outcome (`done`, `partial`, `failed`, `cancelled`, or `in_progress` -- never `review`), and inline deciding evidence, then call the session's release mechanism. Evidence: task ID and release status.
5. **Workflow-directed summary updates**: Update external summaries or daily notes only where the composed workflow specifies; isolated workers place the entry under `Summary update` in `## Report`. Evidence: target pointer or `none`.
6. **Next-step determination**: List pre-existing dependent task pointers, coordinator-queued follow-up IDs, a 2-4 sentence resumption prompt if `partial`/`in_progress`, or `None` if `done`. Never invent speculative follow-ups.
7. **Emit final handover report**: State task ID, release status, original ask and acceptance criteria with primary evidence, limitations, durable facts, next step, summary entry, and any disclosed rule violations.

## When to include

Session exit, context reset, environment transition, or user-invoked emergency handover.
