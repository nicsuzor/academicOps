---
name: pull
description: Claim a PKB task, do the job it specifies to completion, release it with verified evidence, and run the session-exit handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, do the job it specifies, release it with verified evidence, and execute the session-exit handover.

## 1. Claim & Assemble

- Claim the assigned task via `pkb_claim_task` (`assignee` set to your agent or role), looking it up by exact ID or title (`pkb_get_task`); if untracked, ensure a task exists on the graph before claiming it.
- Once claimed, set your name to a meaningful summary of the task so the active session is identifiable at a glance.
- Read `## Acceptance` as the deliverables checklist before starting work. Leave it and `## Ask` as written (tick boxes only): they are what your delivery is checked against. This is a convention for the worker, not a lock the server enforces. If the task names no workflow, compose one first. Execute its steps and nothing more.

## 2. Do the Job

- Execute the task end-to-end in-session, coordinating subagents in parallel where helpful and reading each target file in full before editing.
- When the task's `## Ask` or your caller passes on the user's explicit approval for a specific action quoting the user's words, execute that named action within the approved scope without re-asking the user, and quote those approving words to any subagent carrying it out. That approval covers only the named action, never wider or later actions.
- Commit work incrementally (no PKB or session IDs on public surfaces) so work survives pre-emption; push or open a pull request only when the task's `Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` (or equivalent remote host/cluster escape) to reach another host or service, even to diagnose a fault; halt and report instead.
- Run only the checks the task or repository calls for. When work requires a different repository, a different execution window or external wait, or another session, open a follow-up task.

## 3. Fold Durable Facts into Notes

Fold settled durable facts (decisions, constraints, verified system state, KB corrections; never exploratory thinking) into the canonical note that owns the subject, rewriting it in place. Never record them on the task.

## 4. Verify Criteria & Determine Status

Tick (`[x]`) each criterion your work meets, naming what shows it (`file:line`, quoted output, counts, PR URL, or test run); leave others unticked (`[ ]`) with limits stated.

- `done`: All in-scope criteria are met with evidence in the release `summary` and delivered where `Output` names in GitHub or the PKB (a PKB note, a pushed branch, or a PR), with any out-of-session follow-up queued. Exit without waiting for CI, review, merge, or proof of user installation or deployment.
  - Branch work counts as delivered only once `git ls-remote origin <branch>` shows the tip is, or contains, the commit you name; never leave deliverables in ephemeral `scratch` or local container paths.
- `partial`: In-session criteria remain unfinished (blocker, missing tool, scope seam, missing evidence, a failed push with its error quoted in `reason`, or unapproved pre-work approval boundary), or the task checklist contains an unreachable post-exit criterion (complete reachable work, leave that item unticked, and cite it in `reason`).
- `failed`: Check or review task fails; document failure evidence and root cause.
- Never set `review`, and never create speculative follow-up tasks.

## 5. Session Exit Handover

Execute the session-exit handover on exit regardless of release status (`done`, `partial`, `failed`, `cancelled`, or `in_progress`) so the final handover report is delivered.
