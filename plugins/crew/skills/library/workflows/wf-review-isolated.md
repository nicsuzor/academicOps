---
id: wf-review-isolated
title: Isolated-session independent review
type: workflow
description: "Review: run an independent review in a fully separate isolated session or worker task; use for high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work."
tags: [wf-template, workflow, review, isolated]
---

Runs the review procedure in a session of its own.

## Precondition

The review is its own task, run in a fresh isolated session. It depends on the implementation task, which ends once its deliverable is at its durable destination.

## Procedure

1. Read the neutral review brief.
2. Run the review procedure directly on the real artifact, and record the review and verdict at the task's destination.

## Output contract

The review and verdict, recorded verbatim at the task's destination.

## When to include

High-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work where the composed workflow calls for an independent review.
