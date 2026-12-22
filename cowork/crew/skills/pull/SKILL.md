---
name: pull
description: Claim a PKB task, do the job it specifies to completion, then /dump. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, do the job it specifies, then `/dump`.

## Claim and Assemble

- Look up and claim the task per `pkb://instructions` and `pkb://guides/task-graph`; if untracked, place it on the graph first. Name the session after the task summary.
- Treat `## Goal` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or template-backed `## Appendix: Sources` is missing (and the task is not `invoke /<skill>`), delegate composition to `bayard` on the `fast` tier; never self-compose. Follow those steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service; halt and report instead.
- Run only checks the task or repository calls for. Queue a follow-up task for work needing another repository, external wait, or separate session.

Then `/dump`.
