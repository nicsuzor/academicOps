---
id: wf-empirical-review
title: Performance review on real traces
type: template
alias: [wf-performance-review]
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

## Output contract

Report: frame and gaps first, each figure with trace locators, and a conclusion bounded by the gaps.

## When to include

Any ask to measure, evaluate, or compare agent, workflow, check, tool, or framework performance.
