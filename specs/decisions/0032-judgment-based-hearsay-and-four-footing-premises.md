---
status: proposed
date: 2027-01-01
decision-makers: framework owner
---

# Replace Mechanical Trigger Lists with Judgment-Based Hearsay Checks and the Four-Footing Premise Standard

## Context and Problem Statement

Two defects appeared in [`plugins/ida/skills/hearsay/SKILL.md`](../../plugins/ida/skills/hearsay/SKILL.md) and the coordinated claim-checker prompts:

1. **Lexical trigger-word enumerations and CLI-specific examples**: Rules for splitting implicit assertions and checking absence or capability claims listed quoted cue words (`"Required"`, `"only"`, `"always"`, `"none found"`, `"I saw no X"`, `"X has no Y"`) and CLI-specific methods (blind binary grepping, `--help` output alone). Enumerations treat capable agents like deterministic parsers, breach the principle that agents judge outcomes rather than match strings, and miss paraphrased claims asserting the same universality, exclusivity, completeness, capability, or absence.
2. **Blanket premise-acceptance loophole**: `hearsay/SKILL.md` stated `"A premise the author asks the reader to accept is not a defect"`. That wording allows an author to launder any unlabelled, uncited, debatable assertion past face-value review merely by offering it as a premise, without clarifying when a premise stops requiring further proof (and without preventing infinite regress into lower-level sources).

The governing class is **face-value argument checking across agent handbacks, user-facing summaries, and external claim-checker lenses**. Tried on unlike cases inside the class -- a software capability claim, a policy inference resting on an unstated assumption, a relayed subagent report, and a scoped negative search result -- one judgment-based epistemic standard paired with a single-pass four-footing stopping rule covers all four. It stops at face-value review: it does not verify external factual truth or open cited primary sources.

### Goal, Principles, and Classification

- **Goal**: Express face-value checking rules as judgment-based epistemic outcomes rather than keyword lists, and close premise laundering with a terminating, non-recursive four-footing premise standard.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Say what and why, not how`, and `Current state only`.
- **Axioms reviewed ([`plugins/ida/rules/`](../../plugins/ida/rules/))**: Aligns with [`honest-epistemics`](../../plugins/ida/rules/environment/honest-epistemics.md), [`cite-sources`](../../plugins/ida/rules/environment/cite-sources.md), and [`human-readability-first`](../../plugins/ida/rules/environment/human-readability-first.md) (which requires prose written for readers rather than mechanical parsers and bars mechanical checks of natural language). Universal axiom files under `plugins/ida/rules/` are **not** modified by this change. Note: `plugins/ida/rules/environment/honest-epistemics.md` still names blind binary execution or grepping and `--help` output alone; revising that file requires a separate `axiom`-class change under explicit user direction ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 7).
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- changes the checking standard governing what passes or fails face-value verification in `hearsay/SKILL.md`.
- **Enforcement discipline ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**: Lightest kind first -- prose skill guidance only, with zero hooks, parsers, or free-text matching mechanisms. Trigger: face-value argument checking. Surface: `plugins/ida/skills/hearsay/SKILL.md` and synced companion claim-checker prompts. Scope: restatement and face-value checks only (leaving external truth verification and universal axioms unchanged). Cited pattern of failures: (1) [ADR 0029](0029-evidence-for-absence-and-functionality-claims.md) documented paraphrased absence claims (`"I saw no X"` rather than `"can't"`) slipping past earlier trigger-word rules, showing lexical enumerations fail on surface variation; (2) owner review on 2027-01-01 identified both parser-style trigger lists breaching `Agents judge; mechanisms deliver` and `human-readability-first`, and the blanket premise-acceptance sentence enabling unjustified premise laundering.

## Considered Options

- **Option 1: Change nothing** -- Keeps lexical cue-word lists inviting parser-like matching (and missing paraphrases) while leaving `"A premise the author asks the reader to accept is not a defect"` open to premise laundering.
- **Option 2: Clarify or cut trigger lists only (leaving premise acceptance unchanged)** -- Removes mechanical keyword matching, but leaves unlabelled, uncited, debatable premises immune to objection.
- **Option 3: Judgment-based epistemic outcomes + four-footing face-value premise standard (chosen)** -- Replaces trigger-word enumerations and CLI-specific examples in `hearsay/SKILL.md` with categorical epistemic outcomes (universality, exclusivity, completeness, capability, class-exhaustiveness, absence, and impossibility regardless of phrasing), keeps ADR 0029's substantive evidentiary standards intact, and replaces blanket premise acceptance with the non-recursive four-footing rule.
- **Option 4: Wider rule -- require recursive justification of every premise back to primary artifacts** -- Causes infinite regress (demanding proof of each premise's premises ad infinitum), violates face-value checking and `honest-epistemics`'s rule accepting first-hand reports and passed claim checks, and forces checkers to re-open named sources.

## Decision Outcome

Chosen option: **Option 3**.

1. **Judgment-based implicit-assertion and epistemic-gap rules ([`plugins/ida/skills/hearsay/SKILL.md`](../../plugins/ida/skills/hearsay/SKILL.md))**:
   - Restaters and checkers pull out implicit assertions of universality, exclusivity, completeness, capability, or class-exhaustiveness regardless of surface phrasing, without enumerating quoted trigger words.
   - Evidentiary requirements remain aligned with `honest-epistemics` and [ADR 0029](0029-evidence-for-absence-and-functionality-claims.md) by stating the epistemic outcome required: plain admissions of unperformed work stand; impossibility claims state what stopped them (the attempt and failure, or the governing rule or limit); absence or not-found claims disclose the search boundary, method, filters, and any caps or truncations that could hide the target; capability or lack-of-capability claims rest on authoritative current documentation or an observed failure rather than bare absence or incomplete surface summaries.
2. **Four-footing face-value premise standard (single pass, zero recursion)**: Replace `"A premise the author asks the reader to accept is not a defect"` with the rule that every premise stands on one of four footings:
   1. the speaker's first-hand observation or action,
   2. a named source or verified check handle accepted on its face without re-opening,
   3. something any reasonable reader would grant in context without proof (ordinary meaning, plain class membership), or
   4. an explicit assumption or scope given whose condition or standing is preserved in any conclusion resting on it.
      Flag unlabelled, uncited premises that a reasonable reader could doubt. Footing (2) bars re-opening cited records to verify their authenticity or unquoted contents, while point (1) still checks whether the written claim (including a relayed one) supplies search or documentary evidence for any absence or capability assertion. Because footings (1)-(4) terminate on their face without asking for backing behind a first-hand report, named source, verified handle, reasonable-reader grant, or labelled assumption, checking completes in one pass with zero recursion.
3. **Companion claim-checker alignment**: Sync the external claim-checker service's copy of `hearsay/SKILL.md` and apply the same judgment-based wording and four-footing rule to its Stage 1/2 prompts in the companion repository.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Sessions executing face-value checks via `plugins/ida/skills/hearsay/SKILL.md` across Claude Code, `agy`, and OpenClaw, and the external claim-checker service syncing that skill.
- **Delivery**: `plugins/ida/skills/hearsay/SKILL.md` (`read`) is validated by [`build/skills.py`](../../build/skills.py) and packaged into Claude Code ([`build/clients/claude.py`](../../build/clients/claude.py)), `agy` ([`build/clients/agy.py`](../../build/clients/agy.py)), and OpenClaw ([`build/clients/openclaw.py`](../../build/clients/openclaw.py)) (`read`). Frontmatter `description` routes at session start; the body loads on demand (`inferred`). The external claim-checker service fetches it via its `scripts/fetch-aops.sh` sync script (`inferred` from cross-repo contract; owned by the claim-checker repository) and deploys updated Stage 1/2 prompts on its next build (`inferred`).
- **Leakage**: None beyond sessions invoking `hearsay` and the claim-checker service. Public/private data-boundary leakage: none.
- **Placement**: Placing the standard in `plugins/ida/skills/hearsay/SKILL.md` (and companion claim-checker prompts) reaches every face-value checker with zero startup-token growth and no edits to universal axioms. Placing it in `plugins/ida/CORE.md` or `plugins/ida/rules/` loses because it governs face-value checking specifically, not every non-checking turn.

### Consequences

- Good, because checkers reason over epistemic categories rather than matching quoted words, paraphrases no longer slip past lexical rules, premise laundering is closed, and the four footings guarantee single-pass termination without infinite regress.
- Bad, because checkers must exercise real judgment rather than surface-pattern matching, and authors must explicitly label or support debatable premises instead of assuming readers will grant them silently.
- **What would show this decision wrong**: Checkers recursing into premises already standing on footings (1)-(4) (re-opening cited sources, verified handles, or plain class membership); unlabelled, uncited, debatable premises passing unchecked; or paraphrased universality, exclusivity, completeness, capability, or absence overclaims slipping past review.

## History

- **2027-01-01**: Initial decision superseding the lexical trigger-word phrasing and blanket premise-acceptance sentence in `plugins/ida/skills/hearsay/SKILL.md` (retaining ADR 0029's evidentiary standards as judgment-based outcomes and leaving `plugins/ida/rules/environment/honest-epistemics.md` unchanged).
