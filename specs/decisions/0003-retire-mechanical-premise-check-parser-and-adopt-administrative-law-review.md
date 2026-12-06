---
status: "accepted"
date: 2026-11-20
decision-makers: ["user"]
---

# Retire Mechanical Premise-Check Parser and Adopt Administrative-Law Review

## Context

The deterministic Argdown and seven-line reason parser achieved a 0% substantive defect catch rate across 87+ mechanical refusals while driving 21--27% refusal churn and judged-file tampering, and violated `human-readability-first`, `judgment-non-delegable`, and `no-over-engineering`. By contrast, structured argumentation and independent qualitative review caught 71% of confirmed true positives.

## Decision

Retire the mechanical Argdown/reason parser while keeping the recipient-scoped hearsay gate and fail-closed verdict tracing, and govern inter-agent review as administrative-law formal compliance review (`premise-check`):

- Checking agents judge strictly on the face of the record (validity, inline quoted provenance, ask coverage, authority bounds, rule compliance) with zero _de novo_ fact-checking; missing or conflicting evidence is remanded.
- Non-user-facing handbacks use human-readable Argdown prose without closed vocabularies or mechanical syntax checks; formal `.argdown` validation stays scoped to standalone maps (`argdown-toulmin`).
- The hearsay gate retains recipient-scoped arming and action holding (including `UserPromptSubmit` thread-activity wakes from agents) and fail-closed OTel verdict recording with natural-language reasons.

Rejected: tuning the mechanical parser (zero substantive yield) or dropping structured argumentation and gate friction altogether.

## What would show it wrong

Independent review degrades into rubber-stamping (missed logical or provenance defects in observed traces) or coordinators drift back into _de novo_ source re-checking instead of remanding.

## History

- 2026-11-20: Retired mechanical parser (~1,600 LOC) and adopted administrative-law formal compliance review.
- 2026-11-27: Extended hearsay gate arming to agent-triggered `thread-activity` wakes delivered via `UserPromptSubmit`.
