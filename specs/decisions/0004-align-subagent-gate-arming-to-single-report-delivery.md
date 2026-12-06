---
status: "accepted"
date: 2026-11-27
decision-makers: ["user"]
---

# Align Subagent Gate Arming to Single Report Delivery

## Context

Subagents deliver reports across asymmetric hook surfaces (foreground tool returns, `SubagentHandback` via `<agent-message>` with pointer stubs, named teammate messages, and `agy` turn-start messages). Arming eagerly on every hook event caused duplicate claims on pointer stubs, mid-turn root blocks on unseen queued reports, and missed pairing across dual-channel deliveries.

## Decision

Align `hearsay_gate` arming to the moment and surface where each caller actually receives a report, guaranteeing one claim per delivered report while keeping verdict recording (`hearsay_verdict.py`) purely procedural with zero prose parsing ([ADR-0003](0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md)):

- Buffer root-destined handbacks until `UserPromptSubmit` (or a metadata-only foreground bridge) delivers them; arm non-root subagent coordinators immediately on child handback and bridge notices on foreground returns.
- Suppress non-report envelopes (`SubagentHandback` pointer stubs and resultless `idle_notification` JSON) across all surfaces.
- Register spawn-name aliases onto canonical agent IDs and pair dual-channel deliveries symmetrically into one claim until the caller resumes the child.

Rejected: arming only on `UserPromptSubmit` (misses non-root coordinators) or arming eagerly on every hook event (duplicate claims and unseen mid-turn blocks).

## What would show it wrong

Observed traces show duplicate gate claims for a single subagent report, root sessions blocked mid-turn on unseen queued handbacks, or subagent reports bypassing review on any dispatch surface.

## History

- 2026-11-27: Aligned gate arming, pointer/idle suppression, and symmetric alias pairing across foreground, background, teammate, and `agy` surfaces.
