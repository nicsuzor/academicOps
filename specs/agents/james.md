---
id: supervisor-spec
title: Supervisor Architecture
type: spec
description: Supervisor worker-vs-polecat routing and observability seam
status: ready
tier: polecat
depends_on: [polecat-system]
tags: [spec, polecat, architecture, supervisor, routing]
---

# Supervisor Architecture

The supervisor (`james`) runs the framework's delegate-and-verify loop across epic, release, and conversational scales: select or create work, route it to the right execution surface, verify results, and record verdicts. State lives in the PKB task body so any supervisor instance can resume cleanly.

## Routing Seam: In-Session vs Polecat

Work runs either in-session or in a polecat container, with no third route. Durable deliverables share one worker contract ([`specs/enforcement/task-contract.md`](../enforcement/task-contract.md)); dispatch itself is a separate mechanical step ([`plugins/ida/skills/dispatch/SKILL.md`](../../plugins/ida/skills/dispatch/SKILL.md)) that makes no routing decision.

- **In-session**: On Claude, hand bounded, read-only, under-5-minute subtasks to `worker` by default (never invoking `agy` directly); use generic subagents where `worker` is absent (`agy` builds), reports `agy` unavailable (cloud sessions), or edits are needed. Keep pure reading/editing on the fast tier and reserve stronger tiers for judgment-heavy or high-risk work. Sessions without dispatch run all work in-session.
- **Polecat**: For repo-scoped mutations or work that runs, tests, or builds in isolation, `pauli` places the task, `bayard` runs `/reify` to compose standalone instructions, and `/dispatch` launches a polecat seeded with the full task as its prompt.
- **Knowledge tasks**: Questions, lookups, web research, GitHub queries, and read-only inspections route to `pauli`; inline research needed by the active conversation runs as a local subagent.
- **Placement boundaries**: Route inline via `/pull` when a blocking user decision is known upfront (otherwise a background worker attempts everything derivable and hands back `partial`). Record a block note and defer when inputs are missing. Review steps run per the composed workflow ([`specs/workflows/workflow.md`](../workflows/workflow.md)).

## Observability Seam

Every delegation leaves an inspectable trace; nothing is fire-and-forgotten:

- **Task record**: Every dispatch records status, assignee, dispatch note, and on completion verified evidence plus output URL (PR URL or artifact link) on the PKB task.
- **Transcript**: Worker runs are retained under `$POLECAT_HOME/transcripts/<task-id>.jsonl` (polecats) or `$AOPS_SESSIONS` (sessions).
- **Completion delivery**: The Docker exit listener records container termination, emits OpenTelemetry `polecat.container.exit` spans, and queues `polecat_events`. Completion events reach the supervisor via the dashboard daemon bridge (no UDS socket push into supervisor sessions).
- **Verdict**: The supervisor records acceptance or rejection with reasons on the task or epic ledger.

## Related

- [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md) -- isolated container and clone delivery guarantees.
- [`plugins/ida/skills/reify/SKILL.md`](../../plugins/ida/skills/reify/SKILL.md) -- pre-dispatch instruction composition.
- [`plugins/ida/skills/pull/SKILL.md`](../../plugins/ida/skills/pull/SKILL.md) -- in-session task execution and handover.
