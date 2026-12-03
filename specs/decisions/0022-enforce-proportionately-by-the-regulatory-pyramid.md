---
status: "accepted"
date: 2026-12-03
decision-makers: ["user"]
---

# Enforce Proportionately by the Regulatory Pyramid

## Context and Problem Statement

Agents repeatedly proposed hooks, gates and bespoke rules after single failures, and the enforcement spec grew into a log of them. The user gave a series of rulings on what may be enforced and when force may be added. How much force may enforcement use, and when may it add more?

## Considered Options

- Add a mechanism whenever a failure recurs, at the designer's judgment.
- Hold enforcement to a responsive-regulation pyramid with written escalation rules, defaulting to clear instructions.

## Decision Outcome

Chosen option: the pyramid with escalation rules, because it keeps judgment with agents, spends the user's attention and tokens only in proportion to risk, and makes every escalation answer to evidence.

Current state: the theory in [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md). Its rulings are the user's, as cited in History.

### Consequences

- Good, because a mechanism must show a pattern, a lighter measure tried and measured, and a spec before it is built.
- Bad, because a real risk may wait for a pattern before it gets more force.

## History

- 2026-10-24: the pyramid's levels became six named kinds, used everywhere, and not a ladder. The user, reviewing academicOps #3143: "please go through the whole enforcement docs and instructions and code; remove all the references to 'layers' of the pyramid. it's not a ladder. give a short name to each 'layer' and only use that throughout. we don't need to imply a strict order -- it's about proportionality and frequency and scope and force of intervention, assessed in context, not a mechanical ladder."
- 2026-10-29: instruction changes to Ida are made on the user's direction, then tested by use (the user, console).
- 2026-11-01: a breach of an existing rule is not a new failure class (the user, by Telegram, as relayed on academicOps #3322).
- 2026-11-02: enforcement covers framework process rules only, not workflow substance (the user, by Telegram).
- 2026-11-05: no new hook or mechanical enforcement without a full spec and a decision history (the user, on academicOps #3484).
- 2026-11-29: no blocking on mechanical matches of free text (the user, console: "it's the mechanicl text maching on free text that i don't like -- blocking on the basis of a changeable agent name"); and measure the lighter change before proposing a heavier one (the user, Claude project thread: "shouldn't we wait to see whether current changes work before escalating? remember how enforcement works?").
- 2026-11-30: unclear instructions are the first suspect (the user, Claude project chat: "if they don't [obey], the number 1 most likely reason is that we were not clear enough. we probably tried to feed them too much information"); a new hook is put to the user first, and a removed mechanism is not reintroduced (same chat).
- 2026-12-01: the spec was reduced to theory, its change log moved into ADR-0008 to 0016, and the enforcement map became a plain cross-reference of mechanisms per axiom, not an index of files (the user, by Telegram, date not recorded, and Claude project chat; academicOps #3819). Effect not measured.
- 2026-12-02: the map gained a leakage column (the user, Claude project chat: "i want a new column here (and in aops, put a thread on it) that evaluates leakage. in this case, a thread would get a rule that should only apply to coordinators. that's a bad thing."). Effect not measured.
- 2026-12-03: when the user has asked for the causes of an agent's own failures to be fixed, diagnosis routes the fix to the framework change workflow, kept to instructions; flow 2 still judges anything heavier (ADR-0021, academicOps#3851). Not measured. The user, Claude project chat: "when you fuck up, i want the framework improved EVERY SINGLE FUCKING TIME."
