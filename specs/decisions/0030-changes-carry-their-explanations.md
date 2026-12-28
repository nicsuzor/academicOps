---
status: proposed
date: 2026-12-28
decision-makers: framework maintainers
---

# A Change Carries the Explanations and Diagrams of What It Changes

## Context and Problem Statement

Changes to how something works arrived, in several repositories, with the overviews, guides and flow charts that explain it left as they were. The owner relies on those to understand what features do and directed that the workflow behind the omission be fixed. The carry-out workflow said to obey local rules, which often do not name these documents; the decision-record workflow covers the specs a record governs, but not overviews, guides or diagrams. Nothing in the finished work showed they had been missed.

- **Goal**: a change to how something works arrives with its explanations already true.
- **Principles served (`specs/VISION.md`)**: `General, never specific`; `Govern process, not substance`; `Simple wins`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2): the workflow makes current explanations a condition of a finished change. It uses the lightest kind, an instruction, with no hook or gate.

## Considered Options

- **Change nothing**: the explanations keep going stale.
- **Clarify or cut existing text**: the decision-record workflow exists to settle and record a decision, and is also selected for designs and reviews; widening it would put upkeep of guides and diagrams into that work.
- **A startup line, or a sentence in an agent definition**: rejected by the owner. It belongs in a workflow, and the plugin serves every subject.
- **A step in the general carry-out and review workflows**: puts text about changing features into work of every kind.
- **A workflow of its own, for work that changes how something works (chosen)**.

## Decision Outcome

`wf-feature-change` finds everything that explains the thing before changing it, and brings it into line in the same change. Its output contract asks, for each document and diagram, where it now shows the change, so an omission is visible to the person receiving the work and to any review.

- **Audience**: whoever changes what a feature, tool or process does.
- **Delivery**: the workflow store record, loaded from the seed file when this change merges, through the steps the organiser composes (read). A session that never asks for a workflow, or is given one directed action, does not receive it. How work reaches the organiser belongs to [ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md).
- **Leakage**: None; it is selected only for work that changes how something works.
- **Cost**: one more search on such changes, and a small diagram where the main description has none.
- **What would show this wrong**: changes composed from it still arriving with stale diagrams, or the organiser leaving it out of such changes.
