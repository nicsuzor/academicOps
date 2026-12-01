---
status: "accepted"
date: 2026-11-15
decision-makers: ["framework-architect"]
---

# Reserve "Gate" for Channel Guards, and Make Glossaries Binding

## Context and Problem Statement

Agents used "gate" for any review step, milestone or checklist, and reasoned from that loose sense to wrong conclusions: a subagent's handback was treated as ungated because the sender had no outbound check, overlooking the receiver's inbound check on arrival. A defined term used loosely by one party on a boundary misleads every other party. How should the framework fix the meaning of its terms?

## Considered Options

- Leave term usage to each instruction's author.
- Keep a canonical glossary, define "gate" strictly, and make honouring active glossaries a universal axiom checked in compliance review.

## Decision Outcome

Chosen option: the glossary and a universal axiom, because the failure was a shared vocabulary drifting across agents, which only a single definition every agent loads can fix.

Current state:

- [`specs/glossary.md`](../glossary.md) defines a gate as a guard on a boundary between contexts, roles, sessions or trust domains that holds passage until a condition is met, working outbound, inbound or both; it prohibits the word for ordinary stages, rubrics, checklists and decisions.
- The `glossaries` axiom, loaded in every session, requires agents to look for active glossaries and apply defined terms strictly; the compliance review checks it.

### Consequences

- Good, because an arriving report is understood as crossing the receiver's gate, whatever the sender did.
- Bad, because the word was replaced across agent definitions, skills, workflows and specs, and each new glossary term adds to what every agent must honour.

## History

- 2026-11-15: glossary and axiom added, and loose "gate" wording replaced across the framework (academicOps #3670).
- 2026-12-01: consolidated from the enforcement spec's change log into this record.
