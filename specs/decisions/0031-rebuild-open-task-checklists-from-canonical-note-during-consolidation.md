---
status: accepted
date: 2026-12-01
decision-makers: ["framework-architect"]
---

# Rebuild Open-Task Checklists from Canonical Note During Consolidation

## Context and Problem Statement

Topic consolidation slims task bodies down to `## Goal`, a checklist, and `## Pointers` after moving design and specification prose into a canonical topic note. Previously, the slim-task invariant governed only settled (`done` or `cancelled`) tasks and left open tasks without a rule for their checklists. When an open task was consolidated against its canonical note, its specification prose was stripped while its old, compressed checklist was carried over verbatim--dropping pending build or physical operation steps that existed only in prose. How should topic consolidation handle open tasks so slimming never drops pending steps?

## Considered Options

- **Keep existing task checklists when slimming open tasks (status quo)**: Strip specification prose from open tasks and retain their prior checklist unchanged.
- **Prohibit slimming open tasks during consolidation**: Leave open task bodies untouched until they reach a settled state.
- **Extend the slim-task invariant to open tasks with canonical-note checklist regeneration**: Slim open tasks to `## Goal`, the remaining checklist, and `## Pointers`, regenerating the remaining checklist in order from the canonical note, diffing it against the old checklist, and converting any actionable stripped prose into checklist steps first.

## Decision Outcome

Chosen option: "Extend the slim-task invariant to open tasks with canonical-note checklist regeneration", because it preserves Single Source of Truth without losing executable steps. Keeping old checklists drops steps that were recorded only in prose, while prohibiting slimming leaves duplicated specification prose in open tasks where it drifts from the canonical note. Regenerating the checklist from the canonical note and diffing against the old list--after promoting any actionable prose into steps--ensures the task remains a complete, non-duplicative execution list.

### Consequences

- Good, because open tasks consolidated against a canonical note retain every pending build and operation step in order while eliminating duplicated specification prose.
- Good, because diffing the regenerated checklist against the old checklist catches steps that existed only in the task before stripping.
- Bad, because consolidation passes that touch open tasks must read and derive steps from the canonical note rather than copying the task's prior checklist.

## History

- 2026-12-01: Accepted decision extending slim-task checklist regeneration to open tasks consolidated against canonical notes.
