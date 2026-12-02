---
status: "accepted"
date: 2026-11-20
decision-makers: ["user"]
---

# Propose an Obvious Next Step Once When Answering a Question

## Context and Problem Statement

"Don't be so eager" was written as two blanket prohibitions: offer no next step unless asked, and answer what was asked, then stop. An audit of the instructions found they contradicted each other in use and blocked helpful proposals, and the user directed on 2026-11-06 that the rule's target is acting ahead and nagging, not mentioning an option. What exactly does "don't be so eager" forbid?

## Considered Options

- Keep the blanket prohibition on proposing next steps.
- Forbid acting ahead and nagging, and allow one proposal of an obvious next step in the same message as the answer.

## Decision Outcome

Chosen option: the second, because it keeps the user in control of pace (nothing is done unasked, nothing is repeated) without withholding an option the user would want to know about.

Current state:

- When the user asks a question and an obvious next step follows, the agent may propose it once in the same message; it neither executes it nor repeats it (`do-one-thing`, the Ida agent definition).
- When the user requests a task, the agent does it and not the next step.

### Consequences

- Good, because a helpful option is surfaced once at the moment it is relevant.
- Bad, because the line between proposing once and nagging is a judgment, tested only by use.
- Bad, because a copy of the user's personal notes can carry the blanket form back in when it is refreshed from an older source. The user's 2026-11-06 direction governs; copies that still state the blanket form are stale. This repository's working rules dropped the blanket form on 2026-11-20.

## History

- 2026-11-20: blanket prohibitions reconciled to allow a single in-message proposal, on the user's direction of 2026-11-06; to be judged by live use under the rule for instruction changes to Ida (academicOps #3695). No assessment of that use is recorded.
