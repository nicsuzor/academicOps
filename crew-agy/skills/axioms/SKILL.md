---
name: axioms
description: Provides the axioms that govern agent behavior from universal, user, and project scopes.
---

# Axioms

Axioms are packaged across three scopes:

1. Universal axioms: always-loaded rules live directly in `plugins/crew/rules/` (alongside plugin-scoped rules in `plugins/*/rules/*.md`), and on-demand reference axioms live in every `*.md` file in this skill's own directory except `SKILL.md` and `README.md`. Read them all; `README.md` indexes them.
2. Project local axioms: `$CWD/.agents/rules/*.md`.
3. User-specific axioms: stored in the PKB under `type: rule`.

## Scope does not weaken baseline axioms

- Axioms are universal truths. They cannot conflict and they cannot be modified or read down by other rules.
- If it is not possible to satisfy all axioms, escalate for rule-making review.
