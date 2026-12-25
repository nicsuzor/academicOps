---
id: wf-coordinator
title: Coordinator routing
type: workflow
description: "Crew: match a coordinator ask to the one workflow function or skill it needs, keeping in-session work lightweight and handing review-heavy or multi-step work to autonomous workers."
tags: [wf-template, workflow, coordinator, fast-path]
---

## What this step does

Routes a coordinator ask (working directly for the user) to the single function that fits it. Add nothing extra. Work that needs sustained execution, repository edits, or a separate isolated session goes to an autonomous worker task rather than in-session execution.

## Functions

- **Bounded in-session question or live-state lookup**: answer directly from primary sources with citations.
- **Quick in-session check of an artifact or warning**: inspect primary evidence and give a direct judgment without multi-lens review ceremony.
- **Lightweight in-session scoping or coordination**: ground trade-offs in primary sources and present a recommendation.
- **Delegating work**: hand it to another agent (such as a worker container) as a goal, acceptance criteria and a delivery place, then catch up asynchronously.
- **Graph reconciliation**: bring the task graph back in line with reality after an absence or before a briefing.
- **Knowledge-base curation and consolidation**: tidy recent changes, consolidate overlapping notes or tasks, or remove a falsified idea.
- **Recurring user routines**: follow the user's personal workflow for that routine (such as a daily note or correspondence sweep).
- **Deep research or critical deliberation**: run primary-source research or multi-stage deliberation before implementation.
- **Task intake or session exit**: invoke the task-intake skill to record an ask, the strategic-reasoning skill for strategic trade-offs, or the session-exit and handover skill to end the session.
