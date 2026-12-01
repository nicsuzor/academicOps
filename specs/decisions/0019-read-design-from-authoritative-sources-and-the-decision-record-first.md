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

Chosen option: the first. The user's words, then `specs/` and each subject's decision record, then the design theory are what an agent consults for the design; code, instructions, task bodies and agent notes are leads ([`doc-taxonomy.md`](../meta/doc-taxonomy.md)). The read-first, rewrite-after process is stated once, in a replaceable seed workflow composed into design work; where records live and their form belong to [`architectural-decision-records.md`](../meta/architectural-decision-records.md). The `INDEX.md` guidance alone was never read at the moment of design.

### Consequences

- Good, because no hook or gate is added; the one always-loaded change is a sentence in the citation axiom.
- Good, because the process ships without project paths or formats, so any project can supply its own.
- Bad, because the seed workflow reaches design work only when composed; the strategic-fit review checks that a proposal shows what was tried before.
