---
status: "accepted"
date: 2026-11-23
decision-makers: ["framework-architect"]
---

# Curate the Auto-Mode Classifier Rules per Action

## Context and Problem Statement

Claude Code's auto mode runs a permission classifier on every tool call. The installer fed it the one-line description of every always-on axiom as a deny rule. Slogans such as "maintain one authoritative copy" give a classifier no observable action to judge, so it misfired: live traces showed "Undermining Oversight" denials on user-directed commits of instruction files and on calls to the verdict recorder, plus "Classifier unavailable" failures, while the one prohibition that needed to be absolute, sending email, had no explicit rule. How should the framework speak to the classifier?

## Considered Options

- Keep injecting every always-on axiom description as a deny rule.
- Declare a curated set of rules, each naming an observable action, with its cue and carve-outs, aligned to Claude Code's built-in defaults; keep the axioms as instructions only.

## Decision Outcome

Chosen option: curated per-action rules, because a classifier can only judge what it can observe in a tool call, and the axioms already reach agents as instructions.

Current state ([auto-mode classifier spec](../enforcement/auto-mode-classifier.md)):

- The axioms reach every session as instructions; none is injected into the classifier as a slogan.
- The crew plugin declares three groups of rules, most naming the axiom they serve: `allow` (routine internal work allowed without asking), `soft_deny` (held unless the user has asked for that action, each with its cue and carve-outs) and `hard_deny` (refused outright: outbound email, and SSH or the user's SSH keys).
- The installer merges them into the user's settings section by section, preserving Claude Code's own defaults; a template shows the user-side environment description.

### Consequences

- Good, because denials now name a concrete action and a safer path, and routine oversight operations are allowed.
- Bad, because each rule must be kept in step with the axiom it serves, by hand.
- Bad, because the classifier has no "ask" verdict, so each refusal is a hard stop for that call. Intermittent refusals of verdict-recorder calls were reported on 2026-11-30 ([ADR-0007](0007-delegates-settle-their-remit-and-no-agent-certifies-its-own-work.md)); their current rate is not measured.

## History

- 2026-11-23: 23 axiom descriptions removed from the deny list and replaced with 8 allow, 12 soft-deny and 1 hard-deny rules (no outbound email), verified by installer and build tests of the merge and of default preservation (academicOps #3745). The live traces behind the decision are not linked. Effect on refusal rates not measured.
- 2026-11-28: second hard-deny rule added: no SSH, no use of the user's SSH keys (academicOps #3762). No evidence or effect recorded.
