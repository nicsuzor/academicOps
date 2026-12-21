---
id: wf-reconcile
title: Graph reconciliation
type: template
description: "Crew: bring the task graph back in line with reality (needs PKB, GitHub and trace access) -- advance open asks, sync PRs and releases, clear agent work out of review, settle failed tasks, reset stale claims, and surface prepared user decisions where the composed workflow specifies."
tags: [wf-template, reconcile]
---

Align the graph to observed reality without re-running or re-reviewing work.

1. **Single-flight gate**: hold a lock marker (halt on active heartbeat); exit cleanly if unchanged since `<cursor>` with no open prompt-tracking or `review` tasks.
2. **Open asks and PRs**: verify PKB, PRs, issues, releases, and traces. Mark merged/released/finished parts `done` (never waiting for install proof), consolidate duplicates, leave `done` work tasks `done` for open PRs unless checks fail or changes are requested, and surface closed-unmerged PRs and important asks once.
3. **Review, parents, and failures**: reserve `review` (`assignee: user`) solely for user holds or prepared boundary decisions (move all else to `done`, `queued`, or `partial`). Set composite parents `ready` once all children finish. For failed tasks, queue remediation, cancel invalidated work, or surface a user choice.
4. **Evidence and staleness**: demote `done` tasks lacking evidence for criteria to `queued`/`partial` (`done` if only awaiting user install). Return stale `in_progress` (~1 day idle) to `queued` and untouched `ready`/`queued` (~2 weeks, enduring components exempt) to `inbox`; cancel only on body evidence (referent gone, superseded, falsified, dropped).
5. **Writes and handover**: write body then status, one task at a time, routing follow-on tasks under governing parents (never discovering/finished tasks). Atomically update `since: <cursor>` and clear the lock marker.

## Output contract

Window covered, updated cursor (lock cleared), and task IDs for every ruling, status change (with PR links), surfaced decision, demotion, and cancellation.

## When to include

Re-engagement after absence, before a briefing, or on demand.
