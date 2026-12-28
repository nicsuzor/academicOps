---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# Keep Checking Notes out of Finished Documents

## Context and Problem Statement

Agents write notes about their own checking (what they consulted, when, and what they left untested) into the documents they deliver. A reader of a README has no use for them, and they go stale at once. The sentences are messages to the person who asked for the work, delivered in the wrong place.

The likely cause (`inferred`) is an instruction with no destination. The first bullet of `plugins/crew/CORE.md` tells every session it reaches to cite every source and name what was not checked, but does not say that this belongs in the handback. `VISION.md` principle 11 (`Current state only`) covers specs and decision records, and the writing rules for replies cover replies; nothing covers a finished document.

### Goal, Principles, and Classification

- **Goal**: A finished document says only what its reader needs; the account of how it was checked reaches the person reviewing the work.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Current state only`.
- **Classification**: **instruction**. It says where an existing duty is discharged and removes none of it. No axiom, hook, or check changes.

## Considered Options

- **Option 1: Change nothing** -- The same instruction keeps producing the same text, and each case waits for a person to catch it.
- **Option 2: Say where the notes go, in the bullet that asks for them (chosen)** -- One sentence, at the cause.
- **Option 3: Amend the `cite-sources` axiom** -- Reaches every agent, including named helpers. Axioms are revised only by their owner, and the lighter fix comes first.
- **Option 4: Add the rule to `specs/meta/doc-taxonomy.md`** -- Covers this repository only, and only sessions that read that file.
- **Option 5: Check documents mechanically for dates or phrases like "checked on"** -- Parses prose to decide, against `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 2**. The handback bullet in `plugins/crew/CORE.md` states that notes on the writer's own checking go in the handback or pull request, not in a finished document, which keeps the citations for its claims and the limits its reader needs.

### Delivery, Leakage, and Placement

- **Audience**: Sessions that receive the handback bullet and produce or finish a document.
- **Delivery**: `plugins/crew/CORE.md` is injected at `SessionStart` on interactive Ida, `crew`-role, and unnamed interactive sessions (`read`: `specs/agents/startup-core-routing.md`; `observed` in a cloud session). It takes effect once a release carrying it is installed (`inferred`).
- **Leakage**: None; the sessions reached are the ones given the duty it qualifies.
- **Placement**: Beside the instruction it qualifies. Named helper agents, polecat container and task sessions, and non-`crew` roles do not receive `CORE.md`, so this sentence does not reach them. Their work is relied on to pass through a session that does (`inferred`).

### Consequences

- Good, because the instruction likely behind the fault now names the right destination, at the cost of one sentence of startup text.
- Bad, because a helper or worker that commits or opens a pull request with a document is reached only through whoever briefs or reviews it.
- **What would show this decision wrong**: Checking notes still appearing in documents written by sessions that received the sentence, or agents dropping citations that a document's reader needs. If helper agents are the source, reopen Option 3 with the axiom's owner.
