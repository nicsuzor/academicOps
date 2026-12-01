---
status: "proposed"
date: 2026-12-01
decision-makers: ["framework-architect"]
---

# Read Design From Authoritative Sources and the Decision Record First

## Context and Problem Statement

Design work re-proposed options already tried and removed, and answered questions about the design from whatever it held: live code, skill text, a task body another agent wrote. The rules said to keep records of each change's effect but nothing made reading them the first step of design, and nothing said which sources settle what the design is. How does an agent reliably start from the recorded design and history, without a new hook or more always-loaded text?

## Considered Options

- Name the authoritative sources in order, and ship one composable seed workflow that reads the subject's decision record before deciding and rewrites it after
- Add a "read history first" line to every design and review workflow
- Rely on the existing pre-design guidance in `INDEX.md`

## Decision Outcome

Chosen option: the first. What the design is comes from the order of authoritative sources in [`doc-taxonomy.md`](../meta/doc-taxonomy.md); everything else is a lead. The read-first, rewrite-after process is stated once, in a replaceable seed workflow composed into design work; where records live and their form belong to [`architectural-decision-records.md`](../meta/architectural-decision-records.md). The `INDEX.md` guidance alone was never read at the moment of design.

### Consequences

- Good, because no hook or gate is added; the one always-loaded change is a sentence in the citation axiom.
- Good, because the process ships without project paths or formats, so any project can supply its own.
- Bad, because the seed workflow reaches design work only when composed; the strategic-fit review reads the subject's record as a backstop.
- Bad, because, like the earlier impact-tracking devices (evidence-loop steps 4-5, dogfood pre-registration, per-spec experiment records, the checker register, weekly evaluations), it asks for an outcome nobody is woken to measure. Those devices were set up forward-looking, with no routine step that reads the outcome, and outcomes were rarely recorded (none for most, one entry in the checker register, one result set for the weekly evaluations). What differs here is only that the record is read and quoted at the start of the next decision on the same subject, so a missing outcome surfaces when it matters. A review date still wakes nobody.
- It is failing if, at each of the next three decisions to change a mechanism, the proposal does not quote the subject's record, or the record gains a history line with no measured effect.

## History

- 2026-12-01: proposed (academicOps#3816); no prior evidence recorded.
