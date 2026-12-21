---
name: dump
description: Session exit and handover -- emergency stop on user command or routine wrap-up at session end. Exclude routine progress updates.
---

# /dump -- Session Exit and Handover

On user-run `/dump` (emergency), stop immediately, ask active subagents to return current state, and cancel timers and background tasks first; then execute already-composed `wf-dump` steps or delegate `wf-dump` composition to `bayard` on the `fast` tier (never self-compose), releasing `partial` unless all criteria were already verified. On agent-run `/dump` (routine), run already-composed `wf-dump` steps or delegate composition to `bayard` (`fast`) at completion, context reset, or environment transition.
