---
id: wf-review-isolated
title: Isolated-session independent review
type: workflow
description: "Review: run an independent review in a fully separate isolated session or worker task; use for high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work."
tags: [wf-template, workflow, review, isolated]
---

High-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience reviews must run in a fully separate isolated session with zero shared session state or authoring context, using the exact same review procedure as an in-session review.

## Precondition

Before dispatch, the composer separates implementation from review into distinct tasks: the implementation task ends once its deliverable is persisted to its durable destination, and this review runs as a dependent task in a fresh isolated session.

## Procedure

1. Load only the neutral review brief (commissioning ask, acceptance criteria, applicable standards, and the artifact itself) and verify the session shares no history or authoring context with the builder.
2. Execute the full review procedure directly on the real artifact and record concrete cited observations with a verdict (`PASS`, `REVISE`, or `FAIL`).
3. Write the review and verdict verbatim to the destination the task specifies.

## Output contract

Verbatim review findings and verdict (`PASS`, `REVISE`, or `FAIL`) produced in a fully separate isolated session and recorded at the task's destination.

## When to include

High-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work where the composed workflow calls for an independent review.
