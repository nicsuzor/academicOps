---
id: wf-review-in-session
title: In-session independent review
type: workflow
description: "Review: run an independent review within the current session via a read-only contextless subagent whose review is passed on verbatim; use for routine, low-risk, or defeasible work."
tags: [wf-template, workflow, review, in-session]
---

Runs the review procedure inside the current session through a fresh subagent.

## Requirements

1. **Zero additional context (read-only)**: Spawn a fresh, read-only subagent given only the neutral review brief, with no access to the parent session's conversation history, scratch files or working notes. Inside an Ida session, the coordinating twin spawns the fresh read-only reviewer directly (subagents never spawn reviewers themselves).
2. **Verbatim relay**: Pass the subagent's review and verdict on unchanged; never paraphrase away defects, soften findings, or override its verdict. Inside an Ida session, if the coordinating twin's receipt claim check raises objections on the reviewer's verdict, it sends those objections back to the reviewer rather than editing the verdict text.

## If any requirement cannot be met

If any requirement cannot be met for any reason (for example: subagent spawning is unavailable, parent context cannot be isolated from the subagent, the subagent cannot inspect the real artifact, or verbatim relay cannot be guaranteed), do not self-review and do not improvise a substitute. (Routing the spawn through the coordinating twin inside an Ida session satisfies requirement 1 when the twin passes only the neutral brief and zero parent history or notes.)

Persist any completed work to the task's durable destination, then release the task as `failed` with a reason naming which requirement could not be met and stating that the task cannot be re-dispatched as-is and must be split into separate implementation and isolated-review tasks before re-dispatch.

## Output contract

The subagent's verbatim review and verdict at the task's destination, or a `failed` release citing the unmet condition so the task can be split.

## When to include

Routine, low-risk, or defeasible work where the composed workflow calls for an independent review, run by an executor that can spawn subagents (a worker that cannot spawn them gets the isolated-session mode instead).
