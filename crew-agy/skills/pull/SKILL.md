---
name: pull
description: Claim a knowledge-base task, do the job it specifies to completion, then run session exit and handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a knowledge-base task, do the job it specifies, then run session exit and handover.

## Claim and Assemble

- Look up and claim the task per the configured knowledge-base server's canonical instructions and task-graph guide (`pkb://instructions` and `pkb://guides/task-graph`, which own its claim/release API); if untracked, place it on the graph first. Name the session after the task summary.
- Treat `## Goal` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or template-backed `## Appendix: Sources` is missing (and the task is not `invoke /<skill>`), delegate composition to `bayard` (the sole workflow-composition agent, keeping composition isolated from execution) on the `fast` tier; never self-compose. Inside an Ida session, return the task pointer to the coordinating twin so it invokes `bayard` and checks the return on receipt rather than invoking another subagent directly. Follow those steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful (inside an Ida session, return requests needing parallel sub-tasks to the coordinating twin rather than spawning subagents directly).
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- Never cross the sandbox boundary using remote-shell, remote-copy, or remote container/cluster tools to reach another host or service; halt and report instead.
- Run only checks the task or repository calls for. Queue a follow-up task for work needing another repository, external wait, or separate session (inside an Ida session, return it to the coordinating twin for placement rather than invoking task placement directly).

Then run session exit and handover.
