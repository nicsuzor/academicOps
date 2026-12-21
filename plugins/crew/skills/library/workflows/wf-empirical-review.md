---
alias:
  - wf-empirical-review
  - wf-performance-review
  - wf-meta-eval
description: "Review: measure how agents, workflows, checks or tools perform, from the trace store of real sessions only -- never synthetic, constructed or simulated runs, or earlier reports' figures."
id: wf-empirical-review
tags:
  - wf-template
  - evaluation
  - performance
  - traces
title: Performance review on real traces
type: template
---

## What this step does

Answers how well something we run performs (a check's catch rate, a workflow's cost, the effect of a change) from what real sessions did.

## Evidence

- Every figure comes from spans of real sessions in the configured trace store (queried via the configured trace interface, never scraped from local logs). Name the store, project and UTC window first.
- Nothing stands in for them: no synthetic, seeded or simulated runs, no sessions started to make test data, no figures carried over from earlier reports or audits.
- A before/after comparison uses real traffic either side of the change.
- Gaps bound the answer. State them first; if what remains cannot answer the question, stop and report the store's coverage. Never fill a gap.

## Procedure

1. Before reading spans, write down which figure answers the question.
2. Check the store's coverage for the window.
3. Measure, citing a span or session for every item, and label each figure measured, inferred or judged.

## Judging a finished run or a weekly evaluation

- The yardstick is the user's own words that started the work, quoted with their locator, never a brief's restatement. Quality means it was good to use, not that it ran; running is a cost line.
- Freeze the window and record the spawn tree and telemetry gaps before judging.
- Cover what the question needs: outcome and cost per delivered unit; problems grouped into classes, each traced to the instruction or tool that produced it; handbacks (format, whether review caught real defects, readability); searches (episodes, misses, tool-surface faults); delegation briefs (length, outcome, shortest brief that would have worked).
- For week-on-week comparisons, two blind readers rate every item and an adjudicator settles disagreements; compare windows only under the same rubric.

## Output contract

A report: frame and gaps first, then each figure with its trace locators, then a conclusion bounded by the gaps.

## When to include

Any ask to measure, evaluate or compare how agents, workflows, checks, tools or the framework perform.
