---
status: "accepted"
date: 2026-11-24
decision-makers: ["framework-architect"]
---

# Isolate Container Workers and Compose Their Instructions Before Dispatch

## Context and Problem Statement

Work handed to background workers needs to be cheap, safe and complete without the worker going back to the knowledge base for more context. Earlier arrangements split dispatched work across separate supervise, pull and review sessions, and let workers create their own follow-up tasks, which multiplied sessions and scattered task state. How should a dispatched worker get its instructions, and what may it touch?

## Considered Options

- Workers hold knowledge-base access, claim their task, and assemble their own workflow at run time.
- The crew composes the workflow onto one task body before dispatch; the container worker runs those instructions in isolation, with no knowledge-base access.

## Decision Outcome

Chosen option: compose before dispatch and isolate the worker, because it keeps the knowledge base and the user's credentials outside the container (`data-boundaries`), makes the brief the single source of what the worker does, and costs one session per task.

Current state:

- The composed workflow decides whether work runs in-session or in a container; universal plugins hardcode no route.
- When work goes to a container, the crew composes the workflow onto a single combined task body just before dispatch, written so the worker can finish it without further knowledge-base context.
- The worker runs on its own throwaway clone, with one baked, read-only build of the framework plugins ([polecat system](../polecat/polecat-system.md), Guarantee 5). It has no knowledge-base or trace-store credentials and never receives the user's SSH agent, git credential helpers or client configuration; it holds only an allowlisted set of forwarded tokens (Guarantee 2).
- The worker creates no tasks and writes no task status. Follow-up work it finds goes in its final output message for the crew to place.
- A crew worker in a session with knowledge-base access creates follow-up tasks only when work cannot be finished in that session: a different repository, a different time, or a separate external agent.

### Consequences

- Good, because a container cannot write to the knowledge base and holds none of the user's own credentials.
- Good, because one task produces one worker session and one deliverable.
- Bad, because the brief must be complete at dispatch; a gap in it cannot be filled from inside the container.

## History

- 2026-11-24: supervise merged into pull; dispatched work runs from one combined task body, with proportionate fan-out by the lead executor (academicOps #3752). Effect not measured.
- 2026-11-28: the choice of route moved from the plugins to the composed workflow (academicOps #3779). Effect not measured.
- 2026-11-29: the polecat spec records that workers load one baked, read-only plugin build; earlier text saying workers had no plugins was stale (academicOps #3786). A correction of the record, not a change of position; no effect to measure.
