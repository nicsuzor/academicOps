---
name: dump
description: Session exit and handover -- emergency stop on user command or routine wrap-up saving work, filing or updating tasks through task placement, capturing durable facts, releasing claimed tasks, and emitting a concise handover report. Exclude routine progress updates.
---

# /dump -- Session Exit and Handover

On a user-invoked emergency handover, stop immediately, instruct active subagents to return current state, cancel timers and background tasks, then wrap up as work stands (`partial` unless all criteria were verified). On routine wrap-up (completion, context reset, or environment transition), run in order on every exit:

1. **Save work**: stage specific modified files (without bulk-staging the working tree), commit, and push or persist deliverables to the destination in `## Output`, confirming pushed commits against the remote with any equivalent authorized remote or tracker tool.
2. **Save or update tasks**:
   - **Unfinished work to pick up later**:
     - When the session changed what comes next or uncovered a prerequisite (such as a missing item or upstream step required before continuing) on an existing active task -- even if unclaimed -- update that owning task in place alongside any reference note, replacing `## Next step` in place with one short plain sentence naming the single immediate unblocking move.
     - Otherwise create or update tasks directly through the task-placement skill and the tracker's task schema, using only its standard intake sections, without asking permission to save or tidy graph state (`exercise-authority`).
   - **Untracked interactive wrap-up**: when repository files changed without an assigned task or a significant operational fault was resolved (exempting routine pings and minor edits), file a single wrap-up record through the task-placement skill and release it `done` with evidence (requiring no composition).
   - **Container workers**: record any unassigned-file breach instead of creating retroactive tasks (releasing `partial` or `failed` when holding task-tracker access; otherwise reporting it in final output for reconciliation).
3. **Durable facts**: fold settled decisions, constraints, verified current state, and corrections (with source pointers) into the canonical record that owns the subject -- the owning repository's docs or decision record for software projects, or the canonical knowledge-base note for personal and academic work, rewritten in place rather than left only on a task -- or include them in the release summary when shared writes are unavailable.
4. **Release claimed tasks, children first**: refetch current state, tick met `## Acceptance` items in place (`[x]`, leaving unmet items `[ ]`), and release claimed tasks per the tracker's release guide with the handover report (step 5) as `summary`:
   - `done`: all in-scope criteria verified and delivered to the durable destination in `## Output` (exit without waiting for CI, review, merge, or deployment).
   - `partial`: unfinished in-scope worker acceptance items or an unreachable post-exit criterion remain (finish reachable work and cite the gap in `reason`; never for user-side post-release waits).
   - `failed`: checks, review, or a mandatory workflow precondition (such as a reviewer for an in-session review) failed; record failure evidence and root cause.
   - Use `cancelled` if obsolete, `review` only for a prepared reserved decision (`exercise-authority`), or leave `in_progress` unreleased only for an active successor.
5. **Handover report**: emit concise plain prose stating the ask (or task ID holding `## Ask`), status, outcome with primary evidence for each criterion, pointers to saved artifacts, durable facts, and any existing dependent or follow-up tasks, plus open gaps or broken steps. Save bulky evidence (sweep tables, long file inventories, verbose logs) to a durable place and cite it rather than pasting it inline.
