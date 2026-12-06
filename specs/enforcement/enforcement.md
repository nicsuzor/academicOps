---
id: enforcement_architecture
title: Enforcement
type: spec
status: ready
tags: [enforcement, compliance, framework-architecture, regulatory-pyramid]
decisions: [ADR-0022]
---

# Enforcement

Theory governing how academicOps holds agents to its rules: what may be enforced, the regulatory pyramid, escalation rules, and the format of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md). This spec is theory only (never add change entries); live state lives in the map and escalation history in [decision records](../decisions/INDEX.md) ([ADR-0022](../decisions/0022-enforce-proportionately-by-the-regulatory-pyramid.md)).

## Governing principles and scope

- **Agents decide; mechanisms deliver.** Never pass programmatic or deterministic verdicts on work quality or rule compliance, and never block by mechanical matching on free text. Structural prevention (isolation, permissions, delivery guards) prevents breaches by construction; the sole authorised procedural exception is holding an agent until it records its own judgment on a received report ([evidence-contract.md](evidence-contract.md)).
- **Framework process only, not workflow substance.** Only cross-project framework process rules derived from [`plugins/ida/skills/axioms/`](../../plugins/ida/skills/axioms/) may be enforced. Domain procedures belong in workflows or skills; the only framework rule about workflows is that agents follow the workflows they are given.

## The regulatory pyramid

Mechanisms scale with risk (likelihood × severity) and cost (tokens and user attention paid at every firing). Compliance is probabilistic; pick the least invasive kind that fits the risk (not a mandatory ladder):

| Kind | What it is | Force (lightest to heaviest) |
| :- | :- | :- |
| **Doctrine only** | Declared principle with no delivery path to agents. | -- |
| **Instructions** | Text an agent reads (personas, skills, rules, axioms). | suggestion, advisory, imperative, absolute |
| **JIT injection** | Reminder delivered at the workflow moment it applies. | -- |
| **Structural** | Environment and tooling shaping what an agent can do. | scoped, permissions, warning, friction, block, protection, isolation |
| **Process** | Check by another agent or person. | advisory check, routing, required gate |
| **Post-hoc** | Record making breaches recoverable or visible later. | reversibility, observability, proactive detection |

## Options pass and escalation rules

1. **Default to instructions; clarify and cut before escalating.** Unclear or bloated instructions are the first suspect; a breach of an existing axiom is not a new failure class.
2. **Run the options pass lightest first** before proposing any mechanism change. Escalate one step at a time on a recurring pattern (never a single salient incident) after measuring lighter changes in live use.
3. **Gate new mechanical enforcement.** No new hook or mechanical enforcement without a spec, a decision history showing prior steps, and explicit user approval. Never reintroduce a mechanism the user removed.
4. **Separate diagnosis from escalation.** Session failures route to instruction fixes first; a separate periodic pass over accumulated evidence proposes heavier mechanisms only where recurrence or user direction justifies them.
5. **History lives in decision records.** Before changing a mechanism, read its decision record and rewrite it whole as current state with prior positions and moving evidence in `## History` ([architectural-decision-records.md](../meta/architectural-decision-records.md)).

## Enforcement map rules

[`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) is a single three-column table (`Rule`, `How it is enforced`, `Leakage`) covering **only** the universal axioms in [`plugins/ida/skills/axioms/`](../../plugins/ida/skills/axioms/) (never local rules, specs, or workflows), with shared baseline mechanisms stated once at the top:

- **Mechanism lines:** one plain-English sentence per active mechanism led by its pyramid kind (`Instructions`, `JIT injection`, `Structural`, `Process`, `Post-hoc`), stating what sets it off, what happens, and what it stops or shows -- no file paths, line numbers, hook/tool/function names, force keywords, or history. Mark switched-off, plugin-scoped, or unknown states explicitly.
- **Leakage:** `"None"` if the rule and its mechanisms reach only their intended audience; otherwise name each unintended session class and delivery path in plain words (rules telling wrong sessions to skip them are marked `"self-scoped"`).
