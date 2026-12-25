---
name: dump
description: Session exit and handover -- emergency stop on user command or routine wrap-up committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a handover report. Exclude routine progress updates.
---

# /dump -- Session Exit and Handover

On a user-invoked emergency handover, stop immediately, instruct active subagents to return current state, cancel timers and background tasks, then wrap up as work stands (`partial` unless all criteria were verified). On routine wrap-up (completion, context reset, or environment transition), run in order, on every exit whatever the status:

1. **Save work**: stage specific modified files (never bulk-stage every change in the working tree), commit, push or persist outputs to the durable destination in `## Output` (evidence: branch, SHA, PR or artifact link).
2. **Retroactive tasks (interactive sessions only)**: if repo files changed without an assigned task or a significant operational fault was resolved, route a single wrap-up record under the governing parent (the owning repository's issue tracker for software repositories; the knowledge-base task tracker for personal or academic work; exempt routine pings and minor edits) and release `done` with evidence. A single immediately-closed `done` wrap-up record is exempt from pre-mint plan review; for intermediate drafts or research that feed open work, cite committed pointers instead of creating retroactive closed stubs. In container workers, record any unassigned-file breach (releasing `partial` or `failed` when running with task-tracker access; otherwise recording it in final output for reconciliation). Evidence: task ID or issue URL, or `none` with exemption.
3. **Durable facts**: fold settled decisions, constraints, verified current state, and knowledge-base corrections (never exploratory thinking aloud; include source pointers) into the canonical note that owns the subject (rewriting it in place, never recording them on the task), or under `Durable facts` in the release summary when shared writes are unavailable. Evidence: pointer or `none`.
4. **Release claimed tasks, children first**: refetch current state, tick met `## Acceptance` items in place (`[x]`, leaving unmet items `[ ]`), and release with the report (step 6) as its `summary` (`cancelled` if obsolete; leave `in_progress` unreleased for an active successor; `review` only at a reserved action recorded as the delegated-authority rule (`exercise-authority`) directs, never to ask permission or feedback):
   - `done`: all in-scope criteria verified and delivered to the durable `## Output` destination on the owning repository's issue tracker or the knowledge-base task tracker (confirm pushed commits against the remote using any available remote or tracker tool). Exit without waiting for CI, review, merge, or deployment.
   - `partial`: in-scope work remains, a blocker/approval boundary applies, or an unreachable post-exit criterion appears (finish reachable work, cite the gap in `reason`).
   - `failed`: check or review failed, or a mandatory workflow precondition (such as in-session review isolation) could not be met so the task must be split or restructured before re-dispatch; record failure evidence and root cause.

   Evidence: task ID and status.
5. **Summary and next step**: update an external summary only when the task's `## Output` names one (else put it in the release summary). List only existing dependents and queued follow-ups, plus a resumption prompt if `partial`/`in_progress`, or `None` if `done`.
   - **Resumption prompt**: Write it as the user would brief a capable peer, not as a specification. Open with the ask: what to deliver, in what form, and any preference the user gave. Then state the goal and the requirements as outcomes.
   - State as a requirement only what the user said or confirmed. Leave out an inference of your own, or name it as an open question, because the next agent treats every stated rule as binding.
   - Carry the context the next agent cannot recover: what the user has, what they ruled out, and decisions they made.
   - Leave out your own working: candidate lists, prices, part numbers, derived specifications, checks you would run next, and housekeeping. Name options already considered in one line each and invite others, so the next agent searches afresh.
6. **Final handover report**: concise plain prose stating task ID, status, original ask, each criterion with primary evidence, durable facts, limitations, rule violations, next step, and any summary entry. Save bulky lists or evidence (such as sweep tables, long file inventories, or verbose logs) to a durable place (the repository or knowledge base) and cite them rather than pasting them inline.
