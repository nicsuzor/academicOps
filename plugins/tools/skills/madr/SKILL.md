---
name: madr
description: Draft Markdown Architectural Decision Records (MADR) capturing context, considered options, decision outcomes, and consequences. Use when a choice between real alternatives is likely to be reopened and its reasons need a file of their own. Exclude changes whose reasons fit in a commit message, open option exploration before a choice is ready to record, declarative target-state specifications, or task planning.
---

# MADR Architectural Decision Records

Author structured Markdown Architectural Decision Records (MADR) to document technical choices, evaluated options, and downstream consequences.

## When a record is warranted

Write one when a later reader deciding whether to reopen the choice will need the losing options, what was tried, or whose ruling it was. Otherwise put the reasons in the commit message and any lasting rule in the document that covers the subject, and say so. Look first for an existing record on the subject and rewrite that.

## Structural Anatomy

Every MADR document follows a five-part structure:

1. **Title**: Short title representative of the solved problem and chosen solution (e.g. `# Use SQLite for Session State`).
2. **Context and Problem Statement**: Two to three sentences framing the architectural dilemma, constraints, and forces. Articulate the problem as an objective question where possible.
3. **Considered Options**: Enumerated list of genuinely distinct alternatives (composing compatible features into one option rather than splitting them into false foils), including the status quo or simplest baseline.
4. **Decision Outcome**: The chosen option paired with explicit justification explaining why it satisfies decision drivers, resolves specific forces, or outperforms alternatives.
5. **Consequences**: Downstream impacts separated into positive improvements (`* Good, because...`) and accepted trade-offs or operational costs (`* Bad, because...`).

## Drafting Procedure

1. **Load Template**: Read [`template.md`](template.md) for the minimal starting scaffold.
2. **Frame Problem First**: Describe the operational context and forces neutrally before detailing solutions, keeping the problem statement independent of the chosen option.
3. **Enumerate Alternatives**: Compare genuinely distinct alternatives (including the baseline or status quo) under `## Considered Options`, giving each a short descriptive title without manufacturing artificial foils out of composable elements.
4. **Justify the Choice**: State the chosen option under `## Decision Outcome` with functional reasoning directly addressing the problem statement drivers.
5. **Detail Consequences**: Record positive benefits and negative compromises under `### Consequences`. Acknowledge trade-offs and operational liabilities.

## Invariants and Scope Boundaries

- **Brevity**: Keep records concise (typically 30-60 lines). Where the repository's own process requires further sections, state each once, as briefly as it can be said.
- **Changing a decision**: Where records are kept as current state, rewrite the existing record whole, keeping an earlier position only where it would stop someone repeating a failed attempt; otherwise record a new decision.
- **Format**: This is the [MADR](https://adr.github.io/madr/) format ([source](https://github.com/adr/madr)).
