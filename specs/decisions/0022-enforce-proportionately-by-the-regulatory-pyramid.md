---
status: "accepted"
date: 2026-12-03
decision-makers: ["user"]
---

# Enforce Proportionately by the Regulatory Pyramid

## Context

Agents repeatedly proposed hooks, gates, and bespoke rules after single failures, turning the enforcement spec into a log of ad-hoc mechanisms rather than a coherent theory of when force is justified.

## Decision

Govern enforcement by a responsive-regulation pyramid of six named kinds (not a mechanical ladder) with written escalation rules in [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md), cross-referenced per axiom with delivery and leakage columns in [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md):

- Default to clear instructions (first suspect unclear or diluted wording); enforce framework process rules only, never workflow substance.
- Require an observed pattern of failures, a lighter measure tried and measured, a full spec, and a decision history before adding any mechanical enforcement; ban blocking on mechanical matches of free text or changeable agent names.
- Route owned-work failures through `/learn` and the framework-change workflow ([ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md)).

Rejected: adding hooks or bespoke mechanisms on single incidents at the designer's discretion.

## What would show it wrong

Real, recurring process failures persist unmitigated because waiting for pattern evidence causes unacceptable harm, or enforcement changes bypass the options pass and leakage check.

## History

- 2026-12-01: Reduced `specs/enforcement/enforcement.md` to theory, moved change history into ADRs, and turned `ENFORCEMENT-MAP.md` into an axiom-to-mechanism map with leakage evaluation (academicOps#3819).
- 2026-12-03: Connected `/learn` failure diagnosis to the instruction-first framework-change workflow (academicOps#3851).
