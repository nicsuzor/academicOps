---
status: "accepted"
date: 2026-12-03
decision-makers: ["framework-owner"]
---

# Decide Framework Changes in a Strategic Record, Reviewed Before and After Building

## Context

Framework changes were designed during implementation, re-proposing previously rejected options from code or notes rather than authoritative sources, while rule changes in deployment repos and release branches merged without checking delivery or leakage and treated review `FAIL`s as wording tweaks.

## Decision

Govern changes to this repository and to agent-facing rules or instructions anywhere they live through one goals page ([`specs/VISION.md`](../VISION.md)) and one framework-change workflow:

- **Read authoritative sources and the decision record first:** Take current design from the source hierarchy in [`doc-taxonomy.md`](../meta/doc-taxonomy.md), start design from the subject's decision record so rejected options are not retried without new evidence, and update the record as current state after the change ([`architectural-decision-records.md`](../meta/architectural-decision-records.md)).
- **Review before and after building, sized to risk:** Larger changes pass an alignment/axiom review on the decision record before building (with delivery/leakage checks and enforcement options pass on rule changes, and a separate owner-approved proposal PR for axiom changes) and a full post-build review before any merge; small safe fixes take one light independent check. A `FAIL` halts the change until a record answers its reasons and a review aware of the `FAIL` accepts them.
- **Zero external leakage for governance triggers:** Place the framework-change and `/learn` startup trigger in `academicOps`'s `.agents/CORE.md` + `.agents/rules/enforcement-changes.md` (not global plugin `CORE.md`); external deployment rule repos configure their own `.agents/CORE.md`.

Rejected: status quo, clarifying prose without pre-build review, global plugin startup triggers (leaks into unrelated projects), and premature branch-protection hooks (violates enforcement escalation rules).

## What would show it wrong

PRs close as over-specific or misaligned after passing alignment review, proposals fail to cite the subject's decision record, small fixes stall on ceremony, or an enforcement change merges without a recorded delivery/leakage check across four weekly audits (which would justify mechanical merge checks).

## History

- 2026-12-03: Adopted single goals page, pre/post risk-sized reviews, delivery/leakage checks, and `/learn` routing (academicOps#3827, #3851); absorbed read-record-first rule from former ADR-0019.
- 2026-12-06: Relocated governance startup triggers from `plugins/crew/CORE.md` to `.agents/CORE.md` + `.agents/rules/enforcement-changes.md` and transitioned to `accepted` ([ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md)).
