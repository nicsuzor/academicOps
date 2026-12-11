---
id: wf-interactive
title: Interactive session
type: template
description: "Crew: how an interactive session is run -- the composed workflow decides task tracking, role assignment, output placement, and handover."
tags: [wf-template, workflow, interactive, in-session, delegation]
---

## What this step does

Governs a session with the user on the other end. The composed workflow decides whether and how work is tracked in a task, how roles are assigned, where outputs go, and how the session hands over; pure lookups and direct questions need no task ceremony.

## Structure

1. **Task tracking and placement**: the composed workflow decides whether an outer task is opened, who creates or claims it, where outputs are placed, and whether any work is prepared for worker containers.
2. **Role assignment**: the composed workflow decides delegation and role routing rather than fixing an internal chain.
3. **Handover**: session close and release follow the composed workflow and the session's release mechanism.

## Delegating intensive work

The interactive session keeps management, critical thinking and evaluation, and hands intensive implementation and review to worker containers running other models, because the session's own model is the scarcest resource.

- **Read the knowledge base before managing**: before deciding, dispatching or running anything that touches data or settled plans, search the knowledge base (or have a worker search it) for the project's standing decisions, so no step contradicts a plan already made.
- **Think first, then delegate**: work the change out at a high level before writing any task.
- **State what and why, never how**: an implementation task carries the user's words, the outcome wanted, constraints and acceptance; it prescribes no steps, files or design, leaving those to an equally capable worker.
- **Have the review ready before implementation finishes**: write an equally non-prescriptive review task for a similarly capable model, blocked on the implementation, covering independent review and live acceptance testing against the actual generated outputs.
- **Proportionate models**: match each worker's cost and capability to the complexity of its problem, resolved at launch from the deployment's launch policy; this template names no models.

## The brief

The coordinator keeps briefs ultra-short with a concise summary of the originating ask (with message id) and authority boundary, states the depth of effort warranted, frames a job one agent finishes in one session with its end stated, and words input guards as what to judge. Closing reviews run only when the composed workflow selects them. Any receiving party returns a brief that misjudges effort or distorts the ask.

## When to include

Any interactive session with the user.
