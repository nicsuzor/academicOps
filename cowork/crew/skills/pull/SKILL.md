---
name: pull
description: Claim a PKB task, do the job it specifies to completion, record verified evidence under ## Report, and run the session-exit handover. Use as the task entry point in interactive sessions.
---

# /pull -- Task Execution

Claim a PKB task, do the job it specifies, record verified evidence under `## Report`, and execute the session-exit handover.

## 1. Claim & Assemble

- Claim the assigned task via `pkb_claim_task` (`assignee` set to your agent or role), looking it up by exact ID or title (`pkb_get_task`); if untracked, ensure a task exists on the graph before claiming it.
- Once claimed, set your name to a meaningful summary of the task so the active session is identifiable at a glance.
- Read `## Acceptance` as the deliverables checklist before starting work. Leave it and `## Ask` as written (tick boxes only): they are what your delivery is checked against. This is a convention for the worker, not a lock the server enforces. If the task lacks `## Instructions` and `## Appendix: Sources` (and is not `invoke /<skill>`), compose its workflow first. Execute those steps and nothing more.
- Keep the PKB task updated after major stages so progress survives container pre-emption.

## 2. Do the Job

- Execute the task end-to-end in-session, coordinating subagents in parallel where helpful and reading each target file in full before editing.
- When the task's `## Ask` or your caller passes on the user's explicit approval for a specific action quoting the user's words, execute that named action within the approved scope without re-asking the user, and quote those approving words to any subagent carrying it out. That approval covers only the named action, never wider or later actions.
- Commit work incrementally (no PKB or session IDs on public surfaces) so work survives pre-emption; push or open a pull request only when the task's `Output` names one.
- Never cross the sandbox boundary using `ssh`, `scp`, or remote `docker`/`kubectl` (or equivalent remote host/cluster escape) to reach another host or service, even to diagnose a fault; halt and report instead.
- Run only the checks the task or repository calls for. When work requires a different repository, a different execution window or external wait, or another session, open a follow-up task.

## 3. Consolidate Findings & Durable Facts

- Write the handback under `## Report`, stating the task's original ask and acceptance criteria upfront. What you did yourself is first-hand testimony: name what it touched (PR, commit, note, file); quote deciding evidence only for findings about what you read or observed. Anything another agent reported names that agent and where it said so.
- Record settled durable facts uncovered during work (decisions, architectural constraints, verified system-state facts, or KB corrections -- excluding exploratory thinking aloud) under `## Durable Facts` on the task and handover.

## 4. Verify Criteria & Determine Status

Tick (`[x]`) each criterion your work meets, naming what shows it (`file:line`, quoted output, counts, PR URL, or test run); leave others unticked (`[ ]`) with limits stated.

- `done`: All in-scope criteria are met with evidence in `## Report` and delivered where `Output` names in GitHub or the PKB (the PKB report or note, a pushed branch, or a PR with `pr_url` and `branch` when `Output` names one), with any out-of-session follow-up queued. Exit without waiting for CI, review, merge, or proof of user installation or deployment.
  - Branch work counts as delivered only once `git ls-remote origin <branch>` shows the tip is, or contains, the commit you name; never leave deliverables in ephemeral `scratch` or local container paths.
- `partial`: In-session criteria remain unfinished (blocker, missing tool, scope seam, missing evidence, a failed push with its error quoted in `reason`, or unapproved pre-work approval boundary), or the task checklist contains an unreachable post-exit criterion (complete reachable work, leave that item unticked, and cite it in `reason`).
- `failed`: Check or review task fails; document failure evidence and root cause.
- Never set `review`, and never create speculative follow-up tasks.

## 5. Session Exit Handover

Execute the session-exit handover on exit regardless of release status (`done`, `partial`, `failed`, `cancelled`, or `in_progress`) so `## Report` and the final handover report are recorded.
