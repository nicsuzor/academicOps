---
name: pull
description: Claim a knowledge-base task, do the job it specifies to completion, then run session exit and handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a knowledge-base task, do the job it specifies, then run session exit and handover.

## Claim and Assemble

- Look up and claim the task per the configured knowledge-base server's canonical instructions and task-graph guide (which own its claim/release API); if untracked, place it on the graph first. Name the session after the task summary.
- Treat `## Goal` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or `## Appendix: Sources` is missing, execute directly when the task is a single lookup, a specific directed action, or `invoke /<skill>`; otherwise delegate composition to the workflow-composition agent on the `fast` tier (keeping composition isolated from execution), or, when the agent that briefed you says it coordinates the other crew agents itself, return the task pointer to it for composition. Follow any composed steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- If a task requires another host or service outside the current environment, halt and report.
- Run only checks the task or repository calls for. Queue a follow-up task for work needing another repository, external wait, or separate session (when the agent that briefed you says it coordinates the other crew agents itself, return it to that agent for placement).

Then run session exit and handover.
