---
name: pull
description: Claim a PKB task, do the job it specifies to completion, release it with verified evidence, and run the session-exit handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, do the job it specifies, release it with verified evidence, and execute the session-exit handover.

## Claim and Assemble

- Look up the task by exact ID or title and claim it as your agent/role; if untracked, place it on the graph first. Name the session after the task summary.
- Treat `## Ask` and `## Acceptance` as fixed (tick boxes only). If `## Instructions` or template-backed `## Appendix: Sources` is missing (and the task is not `invoke /<skill>`), delegate composition to `bayard` on the `fast` tier; never self-compose. Follow those steps only.

## Do the Job

- Execute end-to-end in-session, reading every target file in full before editing and delegating independent pieces in parallel where helpful.
- Commit incrementally (no private task/session/KB IDs on public surfaces); push or open a PR only when `## Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service; halt and report instead.
- Run only checks the task or repository calls for. Queue a follow-up task for work needing another repository, external wait, or separate session.

## Durable Facts, Verify and Release

Fold settled durable facts (decisions, constraints, verified state, KB corrections) into the canonical note that owns the subject, rewriting it in place; never record them on the task.

Tick (`[x]`) each criterion met; leave unmet items unticked (`[ ]`). Release with the evidence (`file:line`, quoted output, counts, PR URL, or test run) and reasons in the release `summary`:

- `done`: All in-scope criteria verified and delivered to durable GitHub or PKB `## Output` (`git ls-remote origin <branch>` confirms pushed commits). Exit without waiting for CI, review, merge, or deployment.
- `partial`: In-scope work remains, a blocker/approval boundary applies, or an unreachable post-exit criterion appears (finish reachable work, cite the gap in `reason`).
- `failed`: Check or review failed; record failure evidence and root cause. Never set `review` or invent speculative follow-ups.

Run the session-exit handover on exit regardless of status (`done`, `partial`, `failed`, `cancelled`, or `in_progress`).
