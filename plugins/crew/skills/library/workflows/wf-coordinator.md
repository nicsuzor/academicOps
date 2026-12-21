---
id: wf-coordinator
title: Coordinator jobs
type: template
description: "Crew: the index of coordinator jobs -- which one workflow or skill does each. Start here for any coordinator ask."
tags: [wf-template, workflow, coordinator, fast-path]
---

## What this step does

Names the one workflow or skill for a coordinator job (the agent working directly for the user). Follow it; add nothing. Any work needing independent reviews or repository changes goes to a polecat task rather than in-session execution.

## Jobs

- Quick question or live-state lookup: `wf-interactive-answer`.
- Quick in-session check of a PR, warning, diff, or artifact: `wf-interactive-check`.
- Lightweight in-session scoping or coordination: `wf-interactive-plan` (or `/strategize` for deeper strategic trade-offs).
- Run work in a worker, or move queued work: `wf-dispatch`.
- Catch up, "where are we", re-engaging after an absence: `wf-reconcile`.
- Open pull requests or issues in a repository: `wf-pr-sweep`. One pull request to merge: `wf-pr-move-along`.
- A new ask to record: `/q`. Overlapping or stale tasks: `pkb://workflows/task-consolidation`.
- "Sleep", "dreaming" or "gardening" the PKB: `pkb://workflows/curation`.
- The daily note or another of the user's recurring jobs: the PKB template for it (such as `wf-daily`).
- Critical work, or "explore this properly": `wf-deliberate`.
- Deep primary-source research (polecat): `wf-research`. End the session: `/dump`.

## When to include

Any coordinator ask that is not a one-line answer.
