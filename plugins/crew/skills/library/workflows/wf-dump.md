---
title: Session exit and handover
type: template
id: wf-dump
alias: [dump, wf-dump]
description: "Crew: session exit and handover -- emergency stop on user command or routine wrap-up committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a handover report. Runs in any session with the framework plugin installed; one that cannot write shared notes puts facts and summary entries in its report instead."
tags: [wf-template, dump, handover, lifecycle]
---

## What this step does

Governs session exit and handover. On a user-invoked emergency handover, stop all execution (no new reviews, dispatches, tests or remaining steps), tell active subagents to finish their turn and return current state, cancel timers and background tasks, then wrap up work as it stands, releasing `partial` unless every criterion was already verified. On routine wrap-up, run the steps in order.

## Procedure

1. **Save and push work**: Stage specific modified files (never `add -A`) and commit, noting partial state when incomplete. Push commits, open draft PRs, or persist non-git outputs in the PKB (or the remote store `## Output` names). Evidence: branch name and commit SHA, plus PR or PKB/artifact link.
   - Never leave deliverables in ephemeral `scratch` or local container paths: interactive-container `scratch` folders belong strictly to interactive containers and are inaccessible to polecats, and disposable containers persist nothing on exit except what is saved to GitHub or the PKB.
2. **Retroactive tasks (interactive sessions only)**: Where task tracking applies and an interactive session edited repository files with no assigned task, or recovered from a significant operational fault (outage, crashed daemon, credential failure, root-caused defect), route creation through the graph-custodian role under the governing project or operational parent (`classification: chore|implementation`; body `Goal`, `Deliverable`, `Scope`, `Acceptance criteria`, `Pointers`, single-session bounded job -- never parented under an unrelated or finished task) and release it `done` with SHA or health-check evidence. Routine health checks, status pings and minor edits are exempt. Route code bugs as the composed workflow directs. A container session on an assigned task never mints retroactive tasks: it records containment breaches and release `partial` or `failed`. Evidence: task ID, or `none` with the exemption named.
3. **Capture durable facts**: Offer settled decisions, constraints, verified current-state findings and KB corrections (6-month horizon; never exploratory thinking aloud) with source pointers to the durable store the composed workflow names; a session that cannot write shared notes records them under `Durable facts` in `## Report`. Evidence: note pointer, or `none`.
4. **Release claimed tasks, children first**: Refetch each task's current state, write `## Report`, then release it with the status below. Evidence: task ID and release status.
   - `done`: every in-scope criterion has primary evidence in `## Report` and deliverables sit where the composed workflow or `## Output` says. Never wait for CI, review, merge, or proof of user installation. A worker releases `done` when its in-session deliverables finish and out-of-session work is queued as follow-up tasks.
   - `partial`: the worker's own criteria or in-session subtasks remain (blocker, scope seam, missing tool, pre-work approval boundary), or a criterion can only be met after exit. Finish the reachable work, leave that item unticked, and cite it in `reason`.
   - `failed`: unrecoverable blocker or failed check. `cancelled`: obsolete or invalidated. `in_progress`: an active successor session continues immediately.
   - Never release `review` (a human hold only).
5. **Report skeleton** (the content of `## Report`):
   ```markdown
   - **Original Ask (`<task-id>/AC1`)**: <acceptance criterion in full>
   - **Outcome**: Task `<task-id>` (<title>) released as `<status>` on `<branch>` (`<sha>`, `<pr-url or artifact>`), subject to `<limitations or none>`.
   - **Deliverable Verification**: per criterion, the deciding command output, count, test receipt or artifact link inline; plus `none observed` or each rule violation disclosed with its citation.
   - **Handover Disposition**:
     - Durable facts: <facts with pointers, or none>
     - Next step: <existing task-id | 2-4 sentence resumption prompt | none>
     - Summary update (only if the composed workflow specifies): <entry for its summary target>
   ```
6. **Summary updates**: Update an external summary or daily note only where the composed workflow specifies, in its format and target. A session that cannot write shared notes places the entry under `Summary update` in `## Report` and mutates no shared note. Evidence: target pointer, or `none`.
7. **Next step**: List existing dependent task pointers, coordinator-queued follow-up IDs, a self-contained 2-4 sentence resumption prompt when `partial` or `in_progress`, or `None` when `done`. Never invent speculative follow-ups.
8. **Final handover report**:
   - Agent-to-agent (workers, subagents, container coordinators): task ID and release status (`done | partial | failed | cancelled | in_progress`), original ask and criteria with sourced primary evidence (branch, SHA, PR or artifact link, test receipts), limitations, durable facts, next step (`task-id` link | resumption prompt | none), any summary entry, and disclosed rule violations.
   - User-facing: a concise Markdown handover of task, status, outputs, verified evidence, next step, durable facts, limitations and disclosed rule violations.

## When to include

Session exit, context reset, environment transition, or user-invoked emergency handover.
