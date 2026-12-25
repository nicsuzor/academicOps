---
id: wf-review-isolated
title: Isolated-session independent review
type: workflow
description: "Review: run an independent review in a fully separate isolated session or worker task; use for high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work."
tags: [wf-template, workflow, review, isolated]
---

Runs the review procedure in a fully separate session that shares no session state or authoring context with the builder.

## Precondition

Before dispatch, the composer separates implementation from review into distinct tasks: the implementation task ends once its deliverable is persisted to its durable destination, and this review runs as a dependent task in a fresh isolated session.

## Procedure

1. Load only the neutral review brief and confirm the session shares no history or authoring context with the builder.
2. Act directly as the independent reviewer: this isolated session is itself the reviewer, runs the review procedure directly on the real artifact, and returns its review and verdict verbatim at the task's destination.

## Output contract

The review and verdict, recorded verbatim at the task's destination.

## When to include

High-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work where the composed workflow calls for an independent review.
