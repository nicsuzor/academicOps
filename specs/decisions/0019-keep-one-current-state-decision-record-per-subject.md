---
status: "proposed"
date: 2026-12-01
decision-makers: ["framework-architect"]
---

# Keep One Current-State Decision Record per Subject

## Context and Problem Statement

The standing rule to keep a concise record of each regulatory experiment named no place for it. Findings landed in task records, pull request bodies, knowledge-store notes with dated appends, an append-only log inside an enforcement spec, and immutable ADRs that carry no measured effect. Design work that changed a mechanism read none of it and re-proposed options already tried and removed. Where should the measured effect of changes to one subject be tracked over time, so that reading it becomes the normal first step of design, without a new hook or more always-loaded text?

## Considered Options

- One current-state decision record per subject, in its spec, listed in `INDEX.md`, read and rewritten through a composable seed workflow
- One central experiment register: a table, one row per change, as the user floated ("maybe even experiment registers")

## Decision Outcome

Chosen option: "One current-state decision record per subject", because the spec is already what design work reads for that subject; a bounded record rewritten whole cannot be updated without reading it, which stops append-without-reading; `INDEX.md` gives the central list with review dates; and the process arrives just in time as a replaceable seed workflow, leaving format, location and measures to the project's own spec ([`architectural-decision-records.md`](../meta/architectural-decision-records.md)). ADRs remain the immutable rationale the record links to.

### Consequences

- Good, because one place per subject holds its current position, earlier attempts with their measured effect, and the next review.
- Good, because the plugin adds no hook, gate or always-loaded text.
- Bad, because a register row is quicker to scan than a record; the `INDEX.md` list of records and review dates covers the cross-subject view.
- Bad, because no record exists until each subject is seeded; the first come from the consolidated enforcement history.
