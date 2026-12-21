---
title: Framework design principles and standing rulings
status: ready
---

# Framework design principles and standing rulings

Durable principles extending [`specs/VISION.md`](../VISION.md) across governance roles, scholarly judgment, review discipline, task-graph hygiene, and substrate performance.

## Constitutional separation of powers

Multi-agent governance relies on structural separation between distinct institutional roles rather than collapsing authority into one generalist session:

- **Universal rules and compliance review**: guards axioms, rule alignment, and strategic fit.
- **Workflow composition**: selects and composes reusable workflow templates onto bounded tasks.
- **Quality oversight**: evaluates substantive excellence and spec completeness (missing specs are a quality failure).
- **Review coordination**: coordinates in-session execution and multi-lens dialectical review.
- **User-boundary relay**: owns user-facing communication and enforces provenance checks before delivery.
- **Isolated workers**: execute bounded briefs inside disposable sandboxes or containers with least-privilege access.

## Academic integrity and non-delegable judgment

- On scholarly work where the user holds domain expert judgment, agents may recommend approaches and articulate strengths and weaknesses, but never draw cutoff lines or declare that an academic standard is met.
- Determinations affecting academic integrity, construct validity, or defensible methods remain solely with the user.
- Focus effort on surfacing weaknesses, assumptions, and defensible alternatives rather than rushing to a superficially finished analysis.

## Review, evidence, and generalization discipline

- **Verify live state, reject laundered claims**: ground claims against live container, PR, API, or trace state; halt on tool refusals and escalate missing infrastructure rather than improvising.
- **Computed != Delivered != Seen**: logs prove computation, wire logs prove delivery, and only rendered transcripts prove an agent saw an instruction (see [`.agents/templates/wf-gate-compliance.md`](../../.agents/templates/wf-gate-compliance.md)).
- **Proportional remands**: return handbacks only for load-bearing errors; note incidental scope limits transparently without token-wasting retry loops.
- **Closed-record review**: auditors judge on the closed record (original ask, quoted sources, reasoning chain) without external re-checking; ungrounded claims return to their author. User-facing brevity rules apply to human-facing prose, not inter-agent handbacks.
- **Empirical reviews use live traces**: evaluate agent performance against live OpenTelemetry traces rather than synthetic test runs.
- **Pre-fix research and generalization**: inspect logs, specs, enforcement state, and proportionality before proposing framework fixes. Generalize findings two steps past the incident (addressing both the defect and why the check missed it) into concise critical-thinking guidance rather than one-off patches.
- **Unified dialectical review**: integrate strategy/fit, compliance, and quality lenses into one review process proportional to risk.

## Task graph and workflow hygiene

- **Useful, not a graveyard**: preserve zero-friction task capture, consolidate fragmented asks into fewer long-lived tracking checklists, and regularly prune stale tasks. Delete tasks whose sole deliverable is an approved permanent knowledge document once approved so search stays clean.
- **Research-project validation gate**: prove build and evaluation pipelines against live read-only data before approving new data collection; frame impact under power-law payoff rather than win rate alone.
- **Mine real sessions into templates**: generalize strong traced sessions into concise reusable templates via the template library and `craft` standard; keep subagent calls short-lived and proportional.

## Substrate latency bar

- Interactive knowledge-base writes should feel instant: target single-write latency **`p95 <= 200 ms`** with zero timeouts, measured with the index quiet (no active reindex lock).
- Better-than-baseline numbers outside the instant band still fail the bar. Raising client timeouts hides waiting rather than fixing latency and is never acceptable evidence.
