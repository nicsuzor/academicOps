---
status: "accepted"
date: 2026-11-29
decision-makers: ["framework-architect"]
---

# Deliver Hearsay Gate Notices to the Agent Only

## Context and Problem Statement

When the hearsay gate armed on an arriving report, or refused an action while a verdict was pending, it sent its notice both to the agent and to the user as a visible system message. Live harness output showed these notices reaching the user as noise on every arming. The refusal text was also fixed to the dispatch case, so a gate refusing some other tool told the agent it had refused a dispatch. Who should see gate notices, and how should a refusal describe what it stopped?

## Considered Options

- Keep paired agent and user notices with fixed refusal wording.
- Send notices to the agent only, as prompt hydration does, and describe each refusal by the action actually intercepted.

## Decision Outcome

Chosen option: agent-only notices with action-derived wording, because the gate is the agent's obligation, not the user's, and an agent can only correct course if told accurately what was stopped.

Current state (the gate belongs to the Ida plugin, which a deployment can switch off):

- Arming and refusal notices go to the agent only; the user sees none.
- A refusal names the action it stopped, derived from the intercepted event or tool, with "performing this action" when the tool is unknown.

How the gate decides when to arm is [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md) and [evidence contract enforcement](../enforcement/evidence-contract-enforcement.md).

### Consequences

- Good, because the user's view carries no gate noise.
- Bad, because the user cannot see from the conversation that an agent is held by the gate; that is visible only in traces.

## History

- 2026-11-29: user-visible notices and their message files retired; refusal wording derived from the intercepted tool; verified by unit and wire-format tests on both harness adapters (academicOps #3795). The harness output behind the decision is not linked.
- 2026-12-01: consolidated from the enforcement spec's change log into this record.
