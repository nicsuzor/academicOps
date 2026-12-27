---
title: Context Discovery Reference
type: reference
category: ref
permalink: analyst-ref-context-discovery
description: Discover and verify existing models, schemas, and conventions before performing data analysis.
---

# Context Discovery

Read existing project context before taking analytical actions to prevent duplicate models, conflicting conventions, or unaligned questions.

## Sources to inspect

1. **`README.md` (root and directory hierarchy)**: Extract core research questions, current project phase, conventions, and tool dependencies.
2. **`data/README.md` (and subdirectories)**: Identify data provenance, raw schemas, refresh cadence, and known data-quality limitations.
3. **Project overview notes (when present in the repository or configured knowledge base)**: Note project goals, historical decisions, blockers, and timelines.
4. **Transformation layer**: Inspect existing models across `staging`, `intermediate`, and `marts` (where present). Review `schema.yml` for field descriptions and tests.
5. **Presentation layer (workbooks, dashboards, manuscripts)**: Identify existing analytical workbooks, manuscripts, dashboards, and consumed marts.

## Pre-action discovery summary

Before writing code or models, establish and summarize pipeline inventory and factual coverage (presenting to the user in interactive workflows, or recording in task context in headless workflows) without substantive result narration:

- Research questions and scope stated in project documentation (without asserting empirical conclusions).
- Data sources, locations, refresh status, and access patterns.
- Inventory of existing models by layer (staging, intermediate, marts) and test coverage.
- Existing analytical workbooks, manuscripts, dashboards, and transformation/presentation engines in use.
- In interactive workflows, ask for user direction on the specific task; in headless workflows, proceed per task instructions.

## Ambiguous or incomplete context

- **Empty or unmanaged repository**: Propose scaffolding baseline documentation (`instructions/research-documentation.md`) before running ad-hoc queries.
- **Mature repository**: Adopt existing naming conventions and style patterns over generic defaults.
- **Conflicting patterns**: Clarify with the researcher in interactive workflows (or follow task/workflow instructions in headless workflows) which pattern is authoritative, then record the decision.
