---
title: Research Decomposition
type: spec
status: ready
tier: workflow
---

# Research Decomposition

Domain contract for decomposing academic research projects beyond the stage outline in [`wf-research-output.md`](../../plugins/ida/skills/library/workflows/wf-research-output.md) and general decomposition rules in [`/decompose`](../../plugins/ida/skills/decompose/SKILL.md).

## Primitives and sequencing

Nine semantic labels on existing task types (no schema changes): `probe` (`learn`), `lit-review` (`learn`), `methodology` (`task`), `ethics` (`task` + gate), `data-collection` (`task`), `analysis` (`task`), `writing` (`task`), `pilot` (`task`), and `collaboration` (`task` + gate).

- **Discovery**: `probe -> lit-review -> methodology`.
- **Hard gate**: `ethics -> data-collection` is strictly sequential and non-negotiable; treating ethics as parallel to data collection is a defect.
- **Soft dependencies**: `pilot -> data-collection` (hard only if the pilot could invalidate the design), `lit-review -> analysis`, and `analysis -> writing`.
- **Collaboration gates**: placed wherever external judgment or co-author sign-off blocks a stage (typically `methodology` or `writing`).
- **Shape variants**: secondary data replaces `data-collection` with a data-access `probe`; theoretical work substitutes `conceptual-development` for collection and analysis; replication fixes `methodology` and focuses `probe` on reproduction feasibility.

## Research review lenses

When reviewing research decompositions via [`/strategic-review`](../../plugins/ida/skills/strategic-review/SKILL.md) (`wf-dialectical-review`), select 3–4 lenses from this registry (plus self-consistency) in place of general lenses:

- **Methodological coherence**: design validity and alignment with research question and epistemology.
- **Literature awareness**: scope of review, foundational citations, and adjacent-field coverage.
- **Ethics and governance**: IRB/ethics approval, consent, anonymisation, data retention, dual-use risks.
- **Feasibility**: realistic academic timelines, validated data access, confirmed collaborators, venue fit.
- **Assumption hygiene**: methodological vs empirical assumptions separated; recruitment and data assumptions tested.

## Seedling vs forest modes and MVC

- **Seedling mode** (early question or unshaped idea; stopping rule for intake--leaves idea at `inbox` with zero task graph, estimates, or MVC): emits exactly five items--interest statement (1–2 sentences), bulleted assumption inventory (confidence + one-line validation), 2–5 literature pointers, 1–3 cheap probes, and a go/no-go prompt.
- **Forest mode** (defined question with preliminary methodology or promoted seedling): emits four items--assumptions table (confidence, validation path, contingency), dependency-aware task graph (`needs` prerequisites, gate markers, `mvc: true` tags, zero leaf `serves` edges), Mermaid dependency visualisation (solid hard / dashed soft), and a **Minimum Viable Contribution (MVC)** statement defining the minimum publishable claim and the tasks required to substantiate it.
