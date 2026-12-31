---
id: wf-review-in-session
title: In-session independent review
type: workflow
description: "Review: run an independent review within the current session via a contextless subagent acting read-only whose review is passed on verbatim; use for routine, low-risk, or defeasible work."
tags: [wf-template, workflow, review, in-session]
---

Runs the review procedure inside the current session through a fresh subagent.

## Steps

1. **Start the reviewer**: Spawn a fresh subagent acting read-only and give it the neutral review brief and nothing else (passing an explicit allowlisted review-capable agent type when running under a scoped agent allowlist).
2. **Pass the review on verbatim**: Put the subagent's review and verdict, unchanged, at the task's destination.

## If the review cannot run

When no subagent can be started, or it cannot be given the brief alone, or it cannot open the real artifact, persist any completed work to the task's durable destination, then release the task as `failed`, saying which of these happened and that the task needs splitting into an implementation task and an isolated-review task before re-dispatch.

## Output contract

The subagent's verbatim review and verdict at the task's destination, or a `failed` release saying why the review could not run.

## When to include

Routine, low-risk, or defeasible work where the composed workflow calls for an independent review, run by an executor that can spawn subagents (a worker that cannot spawn them gets the isolated-session mode instead).
