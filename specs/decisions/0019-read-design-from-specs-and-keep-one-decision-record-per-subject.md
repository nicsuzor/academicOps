---
status: "proposed"
date: 2026-12-01
decision-makers: ["framework-architect"]
---

# Read Design From Specs, and Keep One Decision Record per Subject

## Context and Problem Statement

Design work re-proposed options already tried and removed, and answered questions about the design from whatever it held: live code, skill text, a task body another agent wrote. The standing rule to keep a concise record of each regulatory experiment named no place for it, so findings scattered across tasks, pull request bodies, notes with dated appends and an append-only log inside a spec, while immutable ADRs hold no measured effect. Where does an agent learn what the design is and what was tried, and where is the measured effect of each change tracked over time, without a new hook or more always-loaded text?

## Considered Options

- Name the authoritative sources in order, and keep one current-state decision record per subject in its spec, read and rewritten through a composable seed workflow
- Keep one central experiment register, a table with one row per change, as the user floated ("maybe even experiment registers")

## Decision Outcome

Chosen option: the first. The user's words, then specs, then design theory are what an agent consults for the design; code, instructions, task bodies and agent notes are leads. A subject's record lives where design work already reads, and a bounded record rewritten whole cannot be updated without reading it, which stops append-without-reading. The definition is in [`architectural-decision-records.md`](../meta/architectural-decision-records.md); the authority order is in [`doc-taxonomy.md`](../meta/doc-taxonomy.md). The plugin ships only the process, as a replaceable seed workflow.

### Consequences

- Good, because one place per subject holds what was tried and its measured effect, and `INDEX.md` lists them all.
- Good, because no hook or gate is added. Always-loaded text changes in three places: one sentence added to the citation axiom, and two project rules each replaced line for line.
- Bad, because a register row is quicker to scan than a record.
- Bad, because no record exists until each subject is seeded, and specs that still carry experiment-record or rejected-choice sections must be converted.
