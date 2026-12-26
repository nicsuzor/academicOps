---
id: wf-review-in-session
title: In-session independent review
type: workflow
description: "Review: run an independent review within the current session via a contextless subagent acting read-only (mechanically read-only where the harness supports it, otherwise strictly read-only by brief) whose review is passed on verbatim; use for routine, low-risk, or defeasible work."
tags: [wf-template, workflow, review, in-session]
---

Runs the review procedure inside the current session through a fresh subagent.

## Requirements

1. **Zero additional context (acting read-only)**: Spawn a fresh subagent acting read-only (mechanically read-only where the harness supports it, otherwise strictly read-only by brief) given only the neutral review brief (passing an explicit allowlisted review-capable agent type when running under a scoped agent allowlist), with no access to the parent session's conversation history, scratch files or working notes.
2. **Verbatim relay**: Pass the subagent's review and verdict on unchanged; never paraphrase away defects, soften findings, or override its verdict.

## If any requirement cannot be met

If any requirement cannot be met for any reason (for example: subagent spawning is unavailable, parent context cannot be isolated from the subagent, the subagent cannot inspect the real artifact, or verbatim relay cannot be guaranteed), stop the review step instead of substituting a self-review. Persist any completed work to the task's durable destination, then release the task as `failed` with a reason naming which requirement could not be met and stating that the task must be split into separate implementation and isolated-review tasks before re-dispatch.

## Output contract

The subagent's verbatim review and verdict at the task's destination, or a `failed` release citing the unmet condition so the task can be split.

## When to include

Routine, low-risk, or defeasible work where the composed workflow calls for an independent review, run by an executor that can spawn subagents (a worker that cannot spawn them gets the isolated-session mode instead).
