---
id: wf-coordinator
title: Coordinator jobs
type: template
alias: [wf-interactive, wf-lookup]
description: "Crew: the index of coordinator jobs -- which one workflow or skill does each. Start here for any coordinator ask."
tags: [wf-template, workflow, coordinator, fast-path]
---

## What this step does

Names the one workflow or skill for a coordinator job (the agent working directly for the user). Follow it; add nothing. Any thread or worker started for the user opens with the user's words verbatim and is titled by the ask, not by a proposed solution.

## Jobs

- Run work in a worker, or move queued work: `wf-dispatch`.
- Catch up, "where are we", re-engaging after an absence: `wf-reconcile`.
- Open pull requests or issues in a repository: `wf-pr-sweep`. One pull request to merge: `wf-pr-move-along`.
- A new ask to record: `/q`. Overlapping or stale tasks: `pkb://workflows/task-consolidation`.
- "Sleep", "dreaming" or "gardening" the PKB: `pkb://workflows/curation`.
- The daily note or another of the user's recurring jobs: the PKB template for it (such as `wf-daily`).
- Review an artifact: `/strategic-review`. Plan or think something through: `/strategize`. Critical work, or "explore this properly": `wf-deliberate`.
- Find something out: `wf-research`. End the session: `/dump`.

## When to include

Any coordinator ask that is not a one-line answer.
