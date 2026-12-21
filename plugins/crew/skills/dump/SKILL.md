---
name: dump
description: Session exit and handover -- emergency stop on user command or routine wrap-up committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a handover report. Exclude routine progress updates.
---

# /dump -- Session Exit and Handover

On a user-invoked emergency handover, stop immediately, instruct active subagents to return current state, cancel timers and background tasks, then wrap up as work stands (`partial` unless all criteria were verified). On routine wrap-up (completion, context reset, or environment transition), run in order, on every exit whatever the status:

1. **Save work**: stage specific modified files (never `add -A`), commit, push or persist outputs to the durable destination in `## Output` (evidence: branch, SHA, PR or artifact link).
2. **Retroactive tasks (interactive sessions, personal/domain work only)**: if personal/domain work changed without an assigned task or a significant operational fault was resolved, route task creation under the governing parent (per `crew:q`; exempt routine pings and minor edits) and release `done` with evidence. Container workers never mint retroactive tasks (record breaches and release `partial` or `failed`). For software-development repositories, never call `pkb_create_task`, `pkb_create`, or `release_task` to create tasks, notes, specs, or ad-hoc session records in the PKB (avoiding fail-fast halts when software project slugs are excluded from the PKB registry); track software tasks, bugs, roadmaps, and deferred ideas in GitHub Issues (and PR threads/reviews). Evidence: task ID, or `none` with exemption.
3. **Durable facts**: fold settled decisions, constraints, verified current state, and corrections (never exploratory thinking aloud; include source pointers) into the canonical store owning the subject -- canonical PKB notes for personal/domain work (rewriting in place, never on the task), or for software-development repositories `docs/decisions/` (MADR), canonical `specs/`, and concise root `AGENTS.md` + `.agents/` (`rules/`, `skills/`, `templates/`). Keep ephemeral plans and scratchpads in native harness local/session state, never in `~/.claude/projects/*/memory/`. Fall back to `Durable facts` in the release summary only when shared writes are unavailable. Evidence: pointer or `none`.
4. **Release claimed PKB tasks, children first**: for claimed PKB tasks only (never call `release_task` for software-repository work), refetch current state, tick met `## Acceptance` items in place (`[x]`, leaving unmet items `[ ]`), and release with the report (step 6) as its `summary` (`cancelled` if obsolete; leave `in_progress` unreleased for an active successor; `review` only at a reserved action recorded as `exercise-authority` says, never to ask permission or feedback):
   - `done`: all in-scope criteria verified and delivered to durable GitHub or PKB `## Output` (`git ls-remote origin <branch>` confirms pushed commits). Exit without waiting for CI, review, merge, or deployment.
   - `partial`: in-scope work remains, a blocker/approval boundary applies, or an unreachable post-exit criterion appears (finish reachable work, cite the gap in `reason`).
   - `failed`: check or review failed; record failure evidence and root cause.

   Evidence: task ID and status.
5. **Summary and next step**: update an external summary only when the task's `## Output` names one (else put it in the release summary). List existing dependents, queued follow-ups, a resumption prompt if `partial`/`in_progress`, or `None` if `done`. Never invent speculative follow-ups.
   - **Resumption prompt**: Write it as the user would brief a capable peer, not as a specification. Open with the ask: what to deliver, in what form, and any preference the user gave. Then state the goal and the requirements as outcomes.
   - State as a requirement only what the user said or confirmed. Leave out an inference of your own, or name it as an open question, because the next agent treats every stated rule as binding.
   - Carry the context the next agent cannot recover: what the user has, what they ruled out, and decisions they made.
   - Leave out your own working: candidate lists, prices, part numbers, derived specifications, checks you would run next, and housekeeping. Name options already considered in one line each and invite others, so the next agent searches afresh.
6. **Final handover report**: plain prose stating task ID, status, original ask, each criterion with primary evidence, durable facts, limitations, rule violations, next step, and any summary entry.
