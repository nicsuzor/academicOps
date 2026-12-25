---
id: wf-empirical-review
title: Performance review on real traces
type: workflow
alias: [wf-performance-review, wf-meta-eval]
description: "Review: measure how agents, workflows, checks or tools perform, from the trace store of real sessions only -- never synthetic, constructed or simulated runs, or earlier reports' figures."
tags: [wf-template, evaluation, performance, traces]
---

## Evidence

- Source every figure from real session spans in the configured trace store (never local logs, synthetic/seeded runs, or carried-over report figures); name store, project, and UTC window first.
- Compare before/after using real traffic on both sides.
- State gaps first; if coverage cannot answer the question, stop and report coverage without filling gaps.

## Procedure

1. Write down the exact figure answering the question before reading spans.
2. Check trace-store coverage for the window.
3. Measure with a span or session locator per item, labeling each measured, inferred, or judged.

## Judging a finished run or a weekly evaluation

- The yardstick is the user's own words that started the work, quoted with their locator, never a brief's restatement. Quality means it was good to use, not that it ran; running is a cost line.
- Freeze the window and record the spawn tree and telemetry gaps before judging.
- Cover what the question needs: outcome and cost per delivered unit; problems grouped into classes, each traced to the instruction or tool that produced it; handbacks (format, whether review caught real defects, readability); searches (episodes, misses, tool-surface faults); delegation briefs (length, outcome, shortest brief that would have worked).
- Where items need a qualitative judgment (including week-on-week comparisons), assemble a review process proportionate to what turns on the answer, and compare windows only under the same standard. This workflow does not say how the judgment is reached.

## Output contract

Report: frame and gaps first, each figure with trace locators, and a conclusion bounded by the gaps, delivered to a durable place the requester can reach.

## When to include

Any ask to measure, evaluate, or compare agent, workflow, check, tool, or framework performance.
