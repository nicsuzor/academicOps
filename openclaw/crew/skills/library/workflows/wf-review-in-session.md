---
id: wf-review-in-session
title: In-session independent review
type: workflow
description: "Review: run an independent review within the current session via a read-only contextless subagent whose review is passed on verbatim; use for routine, low-risk, or defeasible work."
tags: [wf-template, workflow, review, in-session]
---

Permits obtaining an independent review inside the same session by spawning a fresh, read-only subagent, using the exact same review procedure as an isolated review, provided every requirement below is met.

## Mandatory requirements

1. **Zero additional context (read-only)**: Spawn a fresh, read-only subagent with no access to the parent session's conversation history, scratch files, working notes, or extra context. Provide only the neutral review brief (commissioning ask, acceptance criteria, applicable standards, and the artifact itself).
2. **Same review procedure**: Direct the subagent to run the full review procedure and return concrete cited observations with a verdict (`PASS`, `REVISE`, or `FAIL`).
3. **Verbatim relay**: Pass the subagent's review and verdict on verbatim to the task's output destination and report -- never paraphrase away defects, soften findings, or override its verdict.

## If any requirement cannot be met

If you cannot meet every requirement above for any reason at all (for example: subagent spawning is unavailable, parent context cannot be isolated from the subagent, the subagent cannot inspect the real artifact, or verbatim relay cannot be guaranteed), do not self-review and do not improvise a substitute.

Persist any completed work to the task's durable destination, then release the task as `failed` with a reason naming which requirement could not be met and stating that the task cannot be re-dispatched as-is and must be split into separate implementation and isolated-review tasks before re-dispatch.

## Output contract

The subagent's verbatim review and verdict at the task's destination, or a `failed` release citing the unmet condition so the task can be split.

## When to include

Routine, low-risk, or defeasible work where the composed workflow calls for an independent review (not high-stakes, hard-to-undo (indefeasible), architectural, rule-changing, or external-audience work).
