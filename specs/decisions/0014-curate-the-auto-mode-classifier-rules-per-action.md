---
status: "accepted"
date: 2026-11-23
decision-makers: ["framework-architect"]
---

# Curate the Auto-Mode Classifier Rules per Action

## Context

Feeding one-line axiom descriptions into Claude Code's auto-mode permission classifier as deny rules gave the classifier no observable action to evaluate, causing false denials on user-directed instruction commits and verdict-recorder calls while leaving outbound email without an explicit hard block.

## Decision

Keep axioms as agent instructions only, and declare curated per-action classifier rules in the `ida` plugin (`allow`, `soft_deny` with cues and carve-outs, and `hard_deny` for outbound email and SSH/SSH keys), merged section-by-section into user settings while preserving Claude Code's built-in defaults ([auto-mode classifier spec](../enforcement/auto-mode-classifier.md)).

Rejected: continuing to inject abstract axiom slogans into the classifier deny list (unobservable and high false-positive rate).

## What would show it wrong

Curated rules still trigger recurring false denials on routine oversight operations (such as verdict recording or user-directed edits), or drift out of sync with the axioms they serve.

## History

- 2026-11-23: Replaced 23 axiom deny slogans with curated per-action `allow`, `soft_deny`, and `hard_deny` rules (academicOps#3745).
- 2026-11-28: Added SSH and user SSH-key prohibition to `hard_deny` (academicOps#3762).
