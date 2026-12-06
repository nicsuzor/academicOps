---
title: User-Scoped Rules
status: ready
---

# User-Scoped Rules

User-scoped rules let operators define personal cross-project governance constraints without committing user-specific policies to shared or public repositories.

## Sourcing contract

- **Single source (`type: rule` in PKB):** user-scoped rules are stored in the knowledge base as Markdown documents with frontmatter `type: rule`. General PKB notes carry no binding governance authority.
- **Discovery:** compliance reviewers and agents running across interactive hosts, containers, or sandboxes query the knowledge base for documents with `type: rule` and evaluate all matches alongside axioms and project rules.
- **Graceful absence:** when the knowledge base contains no `type: rule` documents (or no PKB is configured, as in CI), evaluation proceeds with universal axioms and project-local rules without error.

## Precedence invariant

Rule merging enforces strict, non-weakening precedence:

1. **Universal Axioms** ([`plugins/ida/skills/axioms/`](../../plugins/ida/skills/axioms/)) -- inviolable baseline.
2. **Project-Local Rules** (`.agents/rules/`) -- repository scope.
3. **User-Scoped Rules** (PKB `type: rule`) -- operator scope.

An axiom always overrides a project or user rule; a project rule always overrides a user rule. Narrower scopes may add obligations but never weaken or shadow higher tiers.
