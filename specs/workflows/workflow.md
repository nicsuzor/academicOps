---
title: Workflow
type: spec
category: workflow
status: ready
tags: [spec, workflow, composition, pipeline]
---

# Workflow

Work moves through a four-stage pipeline--each stage runs and stops without firing the next--governed by a risk-scaled four-step enforcement loop. Operative stage rules live in `plugins/ida/skills/`.

## Pipeline stages and altitude split

| Stage / Altitude | Skill | Object | Role & timing |
| - | - | - | - |
| Macro | [`/strategize`](../../plugins/ida/skills/strategize/SKILL.md) | whole graph | Direction and assumption framing; writes no tasks. |
| 1. Capture | [`/q`](../../plugins/ida/skills/q/SKILL.md) | one ask | Situate repo-scoped task under governing epic; value per [graph-valuation.md](graph-valuation.md). |
| 2. Expand (Meso) | [`/decompose`](../../plugins/ida/skills/decompose/SKILL.md) | one objective | Optional; run early to expose sub-objectives and intersections without binding an executor. |
| 3. Reify (Micro) | [`/reify`](../../plugins/ida/skills/reify/SKILL.md) | one task | Run late just before dispatch; binds executor class and composes templates onto one task body. |
| 4. Dispatch | [`/dispatch`](../../plugins/ida/skills/dispatch/SKILL.md) | ready task | Launches isolated worker containers ([polecat-system.md](../polecat/polecat-system.md)) seeded with the task body. |

Execution sits outside the pipeline: isolated polecat containers run baked read-only builds with no PKB access and persist only to GitHub or via final-output harvest; sessions with `ida` installed claim and execute inline via [`/pull`](../../plugins/ida/skills/pull/SKILL.md).

## Composability contract and template resolution

Workflow templates (`type: template`) are short (~≤100-line) outcome-based outlines with explicit named blanks (review lens, depth, companion template), composed by agent comprehension rather than mechanical parsing. Existence is determined by `type: template`, never static catalogs--enumerate live via [`/library`](../../plugins/ida/skills/library/SKILL.md).

Higher tiers shadow lower tiers completely (no cross-tier merging):
**Local** (`.agents/templates/*.md`, always first) > **Project PKB** (`project: <name>`) > **General PKB** (`project: null`) > **Universal** (`plugins/ida/skills/library/workflows/*.md`, or `BAYARD_WORKFLOWS_DIR` when no PKB is connected).

## Four-step enforcement loop

Every assembled workflow--and recursively every subtask within a composite parent--runs four steps scaled to task risk:

1. **Contract & composition**: settle premise, worth, and acceptance criteria (`/q`, `/reify`) before spending execution compute; dispatch trusts the contract.
2. **Execution**: run design, build, and local checks in one combined repo-scoped task by default; split across tasks only at real out-of-session boundaries (distinct repo, external wait, separate session).
3. **Rule-compliance review (`wf-rbg`)**: independent check against axioms, rules, authority scope, and data boundaries.
4. **Substantive QA (`wf-qa` / `wf-dialectical-review`)**: independent verification of the real artifact against requirements and purpose--run in-session via subagents, as a sibling review task wired via `needs`, or folded into the next pass for narrow low-risk fixes. Work tasks release `done` (or `partial` for declared-deferred chunks), never `review`; parent step 4 reads children's aggregate outcomes.
