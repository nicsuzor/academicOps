---
id: naming-and-decisions
title: Task Naming, Filename Standards, and Decision Representation
type: spec
status: ready
tier: core
---

# Task Naming, Filename Standards, and Decision Representation

Standards for naming tasks and files, and for representing architectural decisions on the task graph.

## 1. Naming standards

- **Task titles:** Verb-led active imperative, 4–10 words describing a concrete outcome (e.g. `Migrate config loader to Pydantic v2`). Never include personal names (use `assignee:`) or artificial type prefixes (`DECISION:`, `PROBE:`, `TASK:`) -- use frontmatter `type:` / `classification:` instead.
- **Filenames:** Lowercase `kebab-case`, purpose-driven, never containing personal names, placed per [`doc-taxonomy.md`](doc-taxonomy.md).

## 2. Decisions on the graph

Standalone "decision" tickets as holding bins for open questions are prohibited.

- **Groundwork first:** Investigate unknowns (PKB, repo host, traces) and choose the recommended route directly. Ask in-session interactive questions directly; set `status: review` (`assignee: user`) with a reasoned recommendation only at invariant boundaries or explicit user holds.
- **Options live in the body or an ADR:** Keep competing options inside a single scoping task body or an ADR -- never split into option nodes or wire `alternative`/`settles` edges. Reify only the chosen route as a downstream task linked via `needs`.
- **Empirical unknowns as probes:** Model missing runtime data or benchmarks as `classification: probe` tasks wired via `needs` to the waiting task.

## 3. Task body shape

Task bodies are concise executable instructions for cold executors (50–150 words atomic, ≤300 words composite, `## Ask` aside), using the canonical sections defined in [`plugins/ida/skills/reify/SKILL.md`](../../plugins/ida/skills/reify/SKILL.md): `## Ask` (immutable), `## Goal`, `## Context`, `## Acceptance`, `## Instructions`, `## Output`, `## Report`, and `## Appendix: Sources`.

- Omit local paths, narrative history, and prose task links ("blocks #123") -- task relationships belong on graph edges (`needs`, `parent`, `serves`), while `[[wikilinks]]` point to durable knowledge.
- Graph placement, consolidation, and edge-economy rules live in [`plugins/ida/skills/q/SKILL.md`](../../plugins/ida/skills/q/SKILL.md) and [`plugins/ida/skills/reify/SKILL.md`](../../plugins/ida/skills/reify/SKILL.md).
