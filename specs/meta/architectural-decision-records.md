---
title: Architectural Decision Records (MADR)
status: ready
---

# Architectural Decision Records (MADR)

Significant architectural choices in academicOps are recorded in `specs/decisions/` using the minimal MADR format defined in [`plugins/tools/skills/madr/SKILL.md`](../../plugins/tools/skills/madr/SKILL.md). Specs state current target contracts without provenance; ADRs record why a choice was made and what alternatives were rejected.

## When to write an ADR

Write an ADR only for a **real architectural choice** with durable trade-offs and credible rejected alternatives -- never to log routine implementation work or restate an existing axiom. Every accepted ADR must state its **falsification criterion** (what evidence would show the decision wrong and trigger reconsideration); experimental decisions also state `## Next review` (what keeps or drops it, and when).

## Repository-local conventions

- **Location & naming:** `specs/decisions/NNNN-<kebab-case-active-imperative-slug>.md`. No personal names or persona prefixes.
- **Frontmatter:** `status` (`proposed | accepted | rejected | deprecated | superseded by ADR-NNNN`), `date` (`YYYY-MM-DD`), and `decision-makers` (role names).
- **Brevity:** Target 25–50 lines; omit boilerplate sections that add no information.
- **Rewrite whole on change:** When a subject's decision changes, read the existing ADR first and rewrite it whole as current state. Move the earlier position to a dated line under `## History` naming the PR, the evidence that moved it (commit/PR/date/trace query -- never a live line number), and its measured effect (or "not measured"). Mint a new number only for a new subject; mark retired subjects `deprecated`.

## Invariants

- **Git is the sole authority:** All ADRs live in `specs/decisions/` with no external service required. Never include private PKB IDs, machine paths, or internal telemetry URLs.
- **Atomic index sync:** Every commit adding, editing, deprecating, or superseding an ADR updates [`specs/decisions/INDEX.md`](../decisions/INDEX.md) in the same commit (one compact row per ADR for low-token lookup before full retrieval).
- **Atomic spec sync:** When a decision change alters target contracts, update affected specs in the same PR.
