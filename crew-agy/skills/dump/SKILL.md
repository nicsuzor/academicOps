---
name: dump
description: Session exit and handover -- execute an immediate emergency handover when invoked by the user, or a calm routine wrap-up when invoked by the agent at session end (committing work, minting retroactive tasks, capturing durable facts, releasing tasks, and emitting a final report). Use when the user runs /dump, or when completing work, resetting context, or transitioning environments. Exclude for routine in-session progress updates.
---

# /dump -- Session Exit and Handover

This skill is a pointer to the universal `dump` workflow template (`wf-dump`).

- **User-run `/dump` (Emergency Handover)**: Stop all task execution immediately (no new reviews, dispatches, tests, or remaining steps); instruct active subagents to finish their immediate turn and return current state; cancel active timers and background tasks; then execute the `dump` workflow template on work as it stands (releasing `partial`, or `done` only if all criteria were already verified).
- **Agent-run `/dump` (Routine Wrap-Up)**: Resolve and execute the `dump` workflow template (`wf-dump`, resolved across active workflow tiers) at session end (`/pull` completion, context reset, or environment transition).
