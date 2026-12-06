---
status: "accepted"
date: 2026-11-30
decision-makers: ["user"]
---

# Hold Outbound Messaging Tools While Armed and Record Untraced Verdicts

## Context

When a coordinator slot is armed by an incoming report, outbound thread/coordinator messaging tools were not held, allowing unchecked relays to slip past the gate. Separately, review steps checked logic and ask wording without testing purpose fit, and when no OTel endpoint was configured, verdict recording failed closed and left the gate permanently armed.

## Decision

Keep arrival-side gating with held outbound messaging tools, add purpose fit to `premise-check`, and allow local untraced verdict recording when no OTel endpoint is configured:

- Hold outbound messaging and progress tools (`message_coordinator`, `message_thread`, `update_progress_checklist`) while a recipient slot is armed until a verdict disarms it.
- Include purpose fit in `premise-check` review (whether the deliverable serves the ask's purpose and its audience can act on it).
- When no OTel endpoint is configured, write verdicts to a local `untraced_verdicts.jsonl` ledger, disarm the gate, and emit `untraced` on stderr; export failures against a configured endpoint still fail closed.

Rejected: instructions alone (already failed on relays), gating every outgoing call including bare acknowledgements, and an outgoing-send digest gate (`outgoing_review_handler`, withdrawn the same day because it deadlocked senders).

## What would show it wrong

Armed sessions relay unchecked reports through an unheld messaging tool, or untraced verdict fallback masks export failures when an OTel endpoint is configured.

## History

- 2026-11-30: Adopted held outbound tools, purpose-fit review, and `untraced_verdicts.jsonl`; outgoing-send gate (`outgoing_review_handler`) withdrawn the same day due to sender deadlocks.
