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
   - Never leave deliverables in ephemeral `scratch` or local container paths.
2. **Retroactive tasks (interactive sessions only)**: Where task tracking applies and an interactive session edited repository files with no assigned task, or recovered from a significant operational fault (outage, crashed daemon, credential failure, root-caused defect), route creation through the graph-custodian role under the governing project or operational parent (a single-session bounded job, never parented under an unrelated or finished task) and release it `done` with SHA or health-check evidence. Routine health checks, status pings and minor edits are exempt. Route code bugs as the composed workflow directs. A container session on an assigned task never mints retroactive tasks: it records containment breaches and release `partial` or `failed`. Evidence: task ID, or `none` with the exemption named.
3. **Capture durable facts**: Offer settled decisions, constraints, verified current-state findings and KB corrections (6-month horizon; never exploratory thinking aloud) with source pointers to the durable store the composed workflow names; a session that cannot write shared notes records them under `Durable facts` in the release summary. Evidence: note pointer, or `none`.
4. **Release claimed tasks, children first**: Refetch each task's current state, tick met `## Acceptance` items in place, then `release_task` with the report (step 5) as its `summary` and the status below. Evidence: task ID and release status.
   - `cancelled`: obsolete or invalidated. `in_progress`: leave it claimed, unreleased, when an active successor session continues immediately.
   - `review`: only when stopping at a prepared reserved-action decision (Exceptions 1-4 in `exercise-authority`), written in the task body with a recommendation and left unassigned for Ida to route; never to ask for permission or feedback.
5. **Report** (the release summary, in plain prose): each acceptance criterion with what shows it met (command output, test run, commit, PR or artifact link); the outcome (release status, branch, commit, limitations); any rule broken, with its citation; durable facts; the next step; and any summary entry the composed workflow asks for.
6. **Summary updates**: Update an external summary or daily note only where the composed workflow specifies, in its format and target. A session that cannot write shared notes places the entry under `Summary update` in the release summary and mutates no shared note. Evidence: target pointer, or `none`.
7. **Next step**: List existing dependent task pointers, coordinator-queued follow-up IDs, a resumption prompt when `partial` or `in_progress`, or `None` when `done`. Never invent speculative follow-ups.
   - **Resumption prompt**: Write it as the user would brief a capable peer, not as a specification. Open with the ask: what to deliver, in what form, and any preference the user gave. Then state the goal and the requirements as outcomes.
   - State as a requirement only what the user said or confirmed. Leave out an inference of your own, or name it as an open question, because the next agent treats every stated rule as binding.
   - Carry the context the next agent cannot recover: what the user has, what they ruled out, and decisions they made.
   - Leave out your own working: candidate lists, prices, part numbers, derived specifications, checks you would run next, and housekeeping. Name options already considered in one line each and invite others, so the next agent searches afresh.
8. **Final handover report**:
   - Agent-to-agent (workers, subagents, container coordinators): task ID and release status (`done | partial | failed | cancelled | in_progress`), original ask and criteria with sourced primary evidence (branch, SHA, PR or artifact link, test receipts), limitations, durable facts, next step (`task-id` link | resumption prompt | none), any summary entry, and disclosed rule violations.
   - User-facing: a concise Markdown handover of task, status, outputs, verified evidence, next step, durable facts, limitations and disclosed rule violations.

## When to include

Session exit, context reset, environment transition, or user-invoked emergency handover.
