---
title: Daily note design invariants
status: ready
---

# Daily note design invariants

Standing design invariants governing daily note generation, change-only sweeps, open-ask accounting, and scannable presentation. Execution contracts and sweep schemas live in [daily-reconcile-contract.md](daily-reconcile-contract.md).

## Runtime and execution model

- **On-demand execution**: daily note runs are unscheduled and executed on demand inside a privileged coordinator session (not via bare worker containers) because continuous hourly scheduling wastes tokens.
- **Mandatory reconciliation gates**: graph reconciliation and compact state assembly (`< 8 KB`) are fail-loud preconditions; never compose a daily note when either fails.
- **Lean process**: resist adding extra sweeps, queries, or mechanical checks without explicit cost and complexity justification.
- **Delta-only, single-flight runs**: every recurring sweep reads only changes since its centralized cursor record, exits immediately on zero delta, and aborts if an active heartbeat lock (`< 15` minutes) is held. Never stamp check dates onto untouched open tasks.
- **Turn-based catch-up, no polling**: coordinators catch up on later turns via event feeds (`since_seq`) and inspect logs on demand rather than polling in loops.
- **Bounded helpers**: retire long-running helpers at idle/task boundaries, dispatch fresh subagents per unrelated ask, batch knowledge-base reads, and avoid idling past prompt-cache TTL. Trust primary sweep finders on facts; evaluate method and conclusions once without re-finding facts or writing brittle regex checkers.

## Scannable structure and content rules

- **Two-minute read**: open with one clear starting action, place obligations owed to people first, separate personal work from agent-system sessions, and keep single-line bullets concise (`<= 16` words before the reference link, 3--8 word gloss, no bare IDs, no framework/git jargon, no empty negative statuses, no un-checkboxed actionable headings).
- **Never drop completed asks**: finished results appear under completed outcomes rather than disappearing silently.
- **Judgement over completeness**: leave exhaustive lists and invitations to the dashboard or knowledge base; triage mobile captures daily; keep multi-step parent epics visible even when a child appears in today's focus.
- **Prose-graph parity and immediate closures**: never strike out or drop an active task from prose without updating the task record in the same session. Close matching tasks immediately on explicit user confirmation or primary evidence (merged PR, sent confirmation, verified receipt).
- **Event-bound tasks are never overdue**: meetings, supervisions, and appointments use soft deadlines and an event-bound marker; once passed, surface them for explicit `[done | cancel | reschedule]` resolution rather than repeating them as overdue. Reading for a meeting and the meeting itself stay one task.
- **Soft-decline recurring broadcast guard**: exclude already-answered calendar invites by cross-checking sent items. Suppress opt-in recurring broadcast series only when explicitly configured patterns match AND the user is not directly invited or addressed (fail open on missing/truncated attendee lists or tool errors).
- **Direct edits are instructions**: treat checkboxes, inline comments, and repository diffs in the daily note as direct user instructions.
- **Consolidate tracking tasks**: favour fewer long-lived tracking checklists over small-task sprawl, and record major strategic or architectural directions with date, time, and source in a closing backup section.
- **No make-work offers**: treat facts mentioned during exploratory dialogue as decision inputs, never as invitations to offer unasked sub-tasks or scheduling errands.
