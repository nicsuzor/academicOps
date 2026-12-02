---
id: enforcement_architecture
title: Enforcement
type: spec
tags: [enforcement, compliance, framework-architecture, regulatory-pyramid]
---

# Enforcement

The theory that governs how academicOps holds agents to its rules: what may be enforced, the regulatory pyramid of mechanisms, and when a mechanism may be added or escalated. It is for anyone designing, changing or reviewing a mechanism that shapes agent behaviour.

This spec holds no live state. Which mechanism enforces which rule today is the [enforcement map](../ENFORCEMENT-MAP.md), governed by [its spec](enforcement-map.md). Why each mechanism has its current form, and the evidence that moved it, is in the [decision records](../decisions/INDEX.md).

## Governing principle: agents all the way down

Played out, agents all the way down means **we govern process, not substance** ([rule](../../.agents/rules/runtime-workflow-composition.md), [ADR-0018](../decisions/0018-govern-process-not-substance.md)); [what may be enforced](#what-may-be-enforced-framework-process-not-workflow-substance) applies it to rules.

- **No programmatic, deterministic or mechanical verdict on quality or process.** Whether work is good, or whether a rule was followed, is always an agent's judgment, held to a world-leading bar, never technically acceptable.
- **Mechanisms deliver; agents decide.** Hooks, server contracts and configuration remind, route and make things visible. They never rule on the quality of work.
- **Structural prevention is the only mechanical enforcement.** Isolation of credentials and workspaces, guards on where work can be delivered, and pinned models prevent a breach by construction. Never reactive detection, never content-sniffing, never a pass/fail on the substance of an agent's work.
- **One authorised exception: procedural friction.** A mechanism may hold an agent until it has recorded its own judgment on a report it received, provided it never rules on what that judgment says ([evidence contract enforcement](evidence-contract-enforcement.md)).
- **No blocking on mechanical matches of free text.** A mechanism must not decide to block by mechanical text matching on free text, such as a changeable agent name (Nic, console, 2026-11-29). The test is how a mechanism decides to block, not whether it is a hook.

## What may be enforced: framework process, not workflow substance

Enforcement covers framework process rules only (Nic, by Telegram, 2026-11-02).

- **Framework process rules** derive from the [axioms](../../plugins/crew/skills/axioms/) and bind agents in any project, whatever the repository or task: how work is claimed, sourced, verified, bounded, reviewed and reported.
- **Workflow substance** is what a particular workflow does in a particular domain: email sweeps, message formats, data transformations, search strategies. It lives as instructions inside its workflow or skill, never as an enforced rule, never in `specs/enforcement/`, and never on the enforcement map.
- **The only framework rule about workflows is that agents follow the workflows they are given.** When an agent fails to, the cause is unclear or missing workflow instructions or poor compliance, not a missing rule. A bespoke rule, gate, spec or map entry for one workflow is over-engineering.

To classify any proposed rule, ask in order:

1. Does it derive from the axioms and apply to agents in any project? If not, it is local or workflow substance, and stays off the enforcement map.
2. Does it prescribe what to do in a domain, or how agents comply with the framework's process? Domain content belongs in its workflow.
3. Would a failure to follow it stem from a missing general rule, or from not following a workflow? Fix the workflow's clarity, or enforce the existing axiom it breaches.

## The regulatory pyramid

Oversight follows Ayres and Braithwaite's responsive regulation: mechanisms scale with risk and uncertainty, most of the work is done at the wide base, and the heavier kinds of mechanism are used rarely and only where the lighter ones have been shown not to suffice. Every mechanism is one of six named kinds, and these short names are used everywhere enforcement is discussed (Nic, academicOps PR #3143 review, 2026-10-24: "please go through the whole enforcement docs and instructions and code; remove all the references to 'layers' of the pyramid. it's not a ladder. give a short name to each 'layer' and only use that throughout. we don't need to imply a strict order -- it's about proportionality and frequency and scope and force of intervention, assessed in context, not a mechanical ladder.").

| Kind | What it is | Force, from lightest |
| :- | :- | :- |
| **Doctrine only** | A declared principle with no path to agents. | -- |
| **Instructions** | Text an agent reads: personas, skills, rules, axioms. Timing, clarity and prominence decide how well it works. | suggestion, advisory, imperative, absolute |
| **JIT (just-in-time) injection** | A reminder delivered at the point in a workflow where it applies. | -- |
| **Structural** | The environment shapes what the agent can do, including tooling that makes the compliant path the easy one. | scoped, permissions, warning, friction, block, protection, isolation |
| **Process** | A check by another agent or person. | advisory check, routing, required gate |
| **Post-hoc** | A record that makes breaches recoverable or visible later. | reversibility, observability, proactive detection |

**It is not a ladder** (same review, quoted above). The table orders the kinds by invasiveness so an options pass can run lightest first; it does not require climbing every step.

## Proportionality and cost

- **Compliance is probabilistic.** Enforcement reduces risk; it never guarantees compliance.
- **Risk is likelihood times severity.** Severity raises the stakes of a miss and nothing else.
- **Cost is tokens and user attention, paid at every firing.** A mechanism that fires on every call taxes every call. User attention is the scarcest cost, so a mechanism that interrupts the user is the most expensive kind.
- **Coercion and cost are separate axes, and no escalation is free.** A check that fires reliably, backed by review downstream, beats an elaborate gate that aims for certainty and breaks the work.
- **Pick the least invasive mechanism that fits the risk,** weighing its cost at the frequency it will fire against the consequence of a miss.

## Escalation rules

1. **Default to instructions.** They work in the large majority of cases; the burden of proof is on adding or strengthening anything heavier.
2. **Unclear instructions are the first suspect.** When agents do not obey a rule, the most likely reason is that it was not stated clearly enough, or was buried in too much text; adding more text to instruction files degrades compliance (Nic, Claude project chat, 2026-11-30). Fix by clarifying and cutting before escalating.
3. **A breach of an existing rule is not a new failure class.** A design cites the rule a failure breaches instead of restating it, and keeps only genuinely new behaviour (Nic, by Telegram, 2026-11-01, as relayed on academicOps PR #3322).
4. **Run the options pass first.** Any proposed addition, change or escalation of a measure that shapes agent behaviour runs through the kinds above against this spec, lightest first, before a mechanism is proposed or built. Editing a workflow that adds or alters no rule is not an enforcement change.
5. **Escalate one step at a time, on a pattern.** A pattern of failures is the evidence for more force; the most recent, most salient failure is not. Exhaust the increments within a kind before moving to a heavier one. A single incident that is a bug is fixed at once; a single incident that might justify a mechanism is recorded and waits for the pattern.
6. **Measure the lighter change before proposing a heavier one.** A heavier option is not put forward while a lighter change already in motion has not been measured in live use (Nic, Claude project thread, 2026-11-29).
7. **No new hook and no new mechanical enforcement without a full spec and a decision history** showing the escalation step by step (Nic, 2026-11-05, on academicOps PR #3484). A new hook is put to Nic first, never installed on an agent's own reading of his words, and a mechanism he has removed is not reintroduced (Nic, Claude project chat, 2026-11-30).
8. **Instruction changes to Ida are made, then tested by use.** An instruction-level change to Ida (its persona, its instruction files, and the skills it checks and relays with) is made on Nic's direction without an empirical test first; if it does not work, the next experiment follows (Nic, console, 2026-10-29). Measurement governs mechanisms, not instructions. Each such experiment and its assessment is still recorded in the decision record for its subject.
9. **The escalation history lives in decision records.** Before changing a mechanism, read its decision record and the evidence it cites. Rewrite that record as current state, with the earlier position, the evidence that moved it and the assessment of the experiment in its history, per the [decision record spec](../meta/architectural-decision-records.md). Never as an entry appended to this spec or the map.

## Evidence loop

Two flows, kept apart as witness and judge, so the volume and direction of change follow patterns across incidents rather than the latest failure.

1. **Diagnose and route.** An agent that hits friction traces it to its structural cause and routes the lesson to the one place its scope claims. It proposes no fix to anything governing future sessions; writing a standing rule needs Nic to have asked.
2. **Improve the framework.** A separate pass over the accumulated findings, on a cadence Nic sets, proposes a mechanism only where recurrence or his direction justifies it.

## Principles

- **Bias hard against mechanical gates.** Every hard-coded check is permanent complexity and a new place for the framework to fail.
- **Authorial intuition is not evidence.** The evidence loop, not a designer's sense that a mechanism is needed, is the authority for adding or strengthening one.
- **Show, don't tell.** Where compliance is claimed, require the information that demonstrates it.
- **Never guess.** With no evidence either way, the current placement holds.
- **Agents before code.** Judgment belongs to agents; code is a permanent maintenance liability. Never build a script, tool or wrapper where an instruction or workflow meets the need.
- **Proportion measures change size too.** A change that adds files, specs, calibration schemes or map entries where a simple instruction or workflow edit would do is over-engineering, in prose as much as in code.
