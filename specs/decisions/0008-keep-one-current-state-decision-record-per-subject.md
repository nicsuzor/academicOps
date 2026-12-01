---
status: "proposed"
date: 2026-12-01
decision-makers: ["framework-architect"]
---

# Keep One Current-State Decision Record per Subject

## Context and Problem Statement

The standing rule to keep a concise record of each regulatory experiment named no place for it. Findings landed in task records, pull request bodies, knowledge-store notes with dated appends, an append-only "what moved" log inside `specs/enforcement/enforcement.md`, and immutable ADRs that carry no measured effect. Design work that changed a mechanism read none of it and re-proposed options already tried and removed. Where should the measured effect of changes to one subject be tracked over time, and how does reading it become the normal first step of design without a new hook or more always-loaded text?

## Considered Options

- One current-state `## Decision record` section per subject spec, rewritten whole, read and written through a composable seed workflow
- A separate per-subject record file beside each spec, plus an index
- One central experiment register (a table, one row per change)
- Status quo: immutable ADRs plus records on tasks

## Decision Outcome

Chosen option: "One current-state `## Decision record` section per subject spec", because the spec is already what design work reads for that subject, so no new document kind or second index has to be kept in sync; a bounded section rewritten whole cannot be updated without reading it, which stops append-without-reading; and the process arrives just in time as a composable seed workflow, leaving where records live and which measures matter to each project's own rules and templates. ADRs remain the immutable "why" that the record links to.

### Consequences

- Good, because one place per subject holds the current position, every earlier attempt with its measured effect, and the next review date.
- Good, because the process is a replaceable seed template; the plugin adds no hook, gate or always-loaded text.
- Bad, because subjects without a spec have no record until one is written, and existing history (the `enforcement.md` log, knowledge-store notes) must be consolidated into records once.
- Bad, because the user asked for "centralised MADR files and maybe even experiment registers": a single central register would give a faster cross-subject scan. That view can be generated from the records later if needed.
- Bad, because the workflow and rules point at records that do not exist until each subject is seeded; the first are seeded from the consolidated enforcement history, which also replaces the "what moved" entries in `specs/enforcement/enforcement.md`.
