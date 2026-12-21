---
name: pull
description: Claim a PKB task, execute its composed workflow to completion, record verified evidence under ## Report, and run the session-exit handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, run its workflow, record verified evidence under `## Report`, and execute the session-exit handover.

## Claim and Assemble

- Look up the task by exact ID or title and claim it as your agent/role; if untracked, place it on the graph first. Name the session after the task summary.
- Treat `## Ask` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or template-backed `## Appendix: Sources` is missing (and the task is not `invoke /<skill>`), delegate composition to `bayard` on the `fast` tier; never self-compose.
- Follow those steps only, updating the task after major stages so progress survives pre-emption.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service; halt and report instead.
- Run only checks the task or repository calls for. Queue a follow-up task for work needing another repository, external wait, or separate session.

## Verify and Report

Write `## Report` stating the original ask, acceptance criteria, and primary evidence (first-hand testimony for what you did; cited sources for observations; attributed reports for other agents). Record settled durable facts (decisions, constraints, verified state, KB corrections) under `## Durable Facts`.

Tick (`[x]`) each criterion met with evidence (`file:line`, quoted output, counts, PR URL, or test run); leave unmet items unticked (`[ ]`) with reasons:

- `done`: All in-scope criteria verified and delivered to durable GitHub or PKB `## Output` (`git ls-remote origin <branch>` confirms pushed commits). Exit without waiting for CI, review, merge, or deployment.
- `partial`: In-scope work remains, a blocker/approval boundary applies, or an unreachable post-exit criterion appears (finish reachable work, cite the gap in `reason`).
- `failed`: Check or review failed; record failure evidence and root cause. Never set `review` or invent speculative follow-ups.

Run the session-exit handover on exit regardless of status (`done`, `partial`, `failed`, `cancelled`, or `in_progress`).
