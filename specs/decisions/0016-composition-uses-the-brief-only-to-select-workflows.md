# Composition Uses the Brief Only to Select Workflows; Placement Mints First

## Context and Problem Statement

A review of 88 composer runs in one day found callers' status notes and session rules turning into workflow steps, steps credited to workflows that did not contain them, and finished compositions being redone. Both `/q` and `/reify` could create tasks and write acceptance criteria. The owner directed that the composer:

> "should actively ignore additional information that he is given about specific processes and should only use the information provided for the purposes of selecting workflows, with specific instructions to only impose the steps required (and all steps required)"

## Considered Options

- **Change nothing**, or **tighten the wording**: two agents would still create tasks.
- **Compose first, then mint**: breaks whenever placement splits, merges, or adds tasks.
- **Let every receiver set caller process detail aside**: safe only for the composer, whose output comes from workflow records alone. Every other receiver has to send such a brief back ([ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)).
- **Mint first, then compose onto each placed task** (chosen).

## Decision Outcome

- Placement (`pauli`, with `/q` and `/decompose`) alone creates tasks and sets their goals and acceptance criteria.
- `bayard` then writes the steps onto each placed task, before dispatch. He takes from the brief only what selects workflows, names anything he set aside, and adds every step those workflows require and no other.
- A recurring job is composed once and reused until its ask changes.
- A single lookup, an action the user directs for the session, or a request they word as urgent in a session they are supervising runs directly.

### Consequences

- Good, because the same ask selects the same workflows however the caller words the brief.
- Bad, because a new task takes two hops, and the task server may show it as ready between them; an executor that claims a task without steps has it composed first.
- Bad, because urgent wording can skip a review that a workflow would have required.
