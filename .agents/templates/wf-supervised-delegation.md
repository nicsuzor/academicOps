---
title: Supervised delegation
type: template
description: "Crew (interactive): split a supervised chunk into units, dispatch substantive execution to a lower-cost executor harness, and verify returns against pre-written criteria."
tags: [process, delegation, cost]
---

# Supervised delegation

Delegates substantive execution from higher-cost supervising sessions to a lower-cost executor harness (such as `agy`) under tiered acceptance criteria. High-capability tokens cover supervision and judgment only; execution lands on the cheaper harness while each tier applies a distinct check.

## Three roles

1. **Coordinator**: interacts with the user, holds the standard, sets objectives and acceptance criteria, interrogates returns, and reports once. Performs no substantive unit work and does not invoke the executor directly.
2. **Organiser**: receives a mid-sized chunk from the coordinator, cuts it into dispatchable units, writes acceptance criteria before dispatch, dispatches units, reconciles returns, and hands back one verified report with evidence. Performs no unit work directly.
3. **Executor**: runs dispatched substantive acts (reads, writes, edits, builds, searches, drafting) inside the lower-cost harness.

## Obligations

- **Judge success from reported outcomes, never exit codes**: a run whose status is not success or whose response is empty is a failed run; report it rather than silently retrying into a success narrative.
- **Instruct in plain language**: use plain descriptions without leaking supervising-harness plugin, skill, server, or function names into executor prompts.
- **Pre-write criteria and reject hearsay**: every unit carries acceptance criteria written before dispatch. Verify returned artifacts against those criteria; return unsupported claims to their author.
- **Escalate off the cheaper harness**: route a unit back to a supervising agent whenever it requires a missing tool or a judgment call rather than execution.

## Exclusions

- Unattended runs with the user absent (use unattended dispatch instead).
- Private knowledge-base mutations (route through the knowledge-base custodian).
- Security-sensitive changes, final artifacts the user will sign, or work where one rejected round costs more than tokens saved.
- Trivial one-shot asks that cost more to brief than to perform.
