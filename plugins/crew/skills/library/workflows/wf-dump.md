---
id: wf-dump
title: Session exit and handover
type: template
alias: [dump]
description: "Crew: session exit and handover -- emergency stop on user command or routine wrap-up committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a handover report."
tags: [wf-template, dump, handover, lifecycle]
---

On a user-invoked emergency handover, stop immediately, instruct active subagents to return current state, cancel timers and background tasks, then wrap up as work stands (`partial` unless all criteria were verified). On routine wrap-up, run in order:

1. **Save work**: stage specific modified files (never `add -A`), commit, push or persist outputs to the durable destination in `## Output` (evidence: branch, SHA, PR or artifact link).
2. **Retroactive tasks (interactive sessions only)**: if repo files changed without an assigned task or a significant operational fault was resolved, route task creation under the governing parent (per `crew:q`; exempt routine pings and minor edits) and release `done` with evidence. Container workers never mint retroactive tasks (record breaches and release `partial` or `failed`). Evidence: task ID, or `none` with exemption.
3. **Durable facts**: offer settled decisions, constraints, verified current state, and KB corrections (never exploratory thinking aloud; include source pointers) to the store the composed workflow names, or under `Durable facts` in the release summary when shared writes are unavailable. Evidence: pointer or `none`.
4. **Release claimed tasks, children first**: refetch current state, tick met `## Acceptance` items in place, and release with the report (step 6) as its `summary` (`cancelled` if obsolete; leave `in_progress` unreleased for an active successor; never release `review`). Evidence: task ID and status.
5. **Summary and next step**: update an external summary only when the composed workflow targets one (else put it in the release summary). List existing dependents, queued follow-ups, a resumption prompt if `partial`/`in_progress`, or `None` if `done`.
6. **Final handover report**: plain prose stating task ID, status, original ask, each criterion with primary evidence, durable facts, limitations, rule violations, next step, and any summary entry.

## When to include

Session exit, context reset, environment transition, or user-invoked emergency handover.
