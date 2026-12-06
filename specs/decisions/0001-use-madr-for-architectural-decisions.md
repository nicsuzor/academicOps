---
status: "accepted"
date: 2026-11-08
decision-makers: ["framework-architect", "review-supervisor"]
---

# Use MADR for Architectural Decisions

## Context

Specifications in `specs/` define target system contracts without historical provenance or rejected options, yet design and review work needs to know why an architecture was chosen without bloating specs or context windows.

## Decision

Keep architectural decisions as minimal git-local MADR files in `specs/decisions/` indexed by `specs/decisions/INDEX.md`, with generic authoring guidance in `plugins/tools/skills/madr/` and repository conventions in [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md).

Rejected: inline rationale in specs (bloats contracts), PKB-only decision nodes (external dependency and private-data risk), and a custom JSON/CLI registry (unneeded code).

## What would show it wrong

Agents routinely skip `INDEX.md` and re-propose settled options, or sequential `NNNN` numbering causes recurring merge conflicts across parallel branches.

## History

- 2026-11-08: Adopted git-local MADR with two-level indexing (`INDEX.md` + `NNNN-<slug>.md`).
