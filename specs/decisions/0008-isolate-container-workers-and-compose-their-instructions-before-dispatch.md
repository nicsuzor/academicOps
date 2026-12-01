---
status: "accepted"
date: 2026-11-24
decision-makers: ["framework-architect"]
---

# Isolate Container Workers and Compose Their Instructions Before Dispatch

## Context and Problem Statement

Work handed to background workers needs to be cheap, safe and complete without the worker going back to the knowledge base or the framework's plugins for more context. Earlier arrangements split dispatched work across separate supervise, pull and review sessions, and let workers create their own follow-up tasks, which multiplied sessions and scattered task state. How should a dispatched worker get its instructions, and what may it touch?

## Considered Options

- Workers carry the plugins and knowledge-base access, claim their task, and assemble their own workflow at run time.
- The crew composes the workflow onto one task body before dispatch; the container worker runs only those instructions, with no plugins and no knowledge-base access.

## Decision Outcome

Chosen option: compose before dispatch and isolate the worker, because it keeps credentials and the knowledge base outside the container (`data-boundaries`), makes the brief the single source of what the worker does, and costs one session per task.

Current state:

- The composed workflow decides whether work runs in-session or in a container; universal plugins hardcode no route.
- When work goes to a container, the crew composes the workflow onto a single combined task body just before dispatch, written so the worker can finish it without further knowledge-base context.
- A container worker has no plugins and no knowledge-base access. It receives the composed instructions as its prompt, runs no claim, composition or handover skill, creates no tasks and writes no task status. Follow-up work it finds goes in its final output message for the crew to place.
- A crew worker in a session with the plugins installed creates follow-up tasks only when work cannot be finished in that session: a different repository, a different time, or a separate external agent.

### Consequences

- Good, because a container holds only a model-access token and a bot token, none of the user's own credentials, and cannot write to the knowledge base.
- Good, because one task produces one worker session and one deliverable.
- Bad, because the brief must be complete at dispatch; a gap in it cannot be filled from inside the container.

## History

- 2026-11-24: supervise merged into pull; dispatched work runs from one combined task body, with proportionate fan-out by the lead executor (academicOps #3752).
- 2026-11-28: the choice of route moved from the plugins to the composed workflow (academicOps #3779).
- 2026-12-01: consolidated from the enforcement spec's change log into this record.
