---
status: accepted
date: 2026-12-30
decision-makers: framework owner
---

# Require Search Evidence for Absence Claims and Documentary or Failure Evidence for Functionality Claims

## Context and Problem Statement

An investigation into CLI functionality missed two existing terminal commands and passed face-value claim checking clean:

1. **Undisclosed narrowed search filters hid existing features:** A helper filtered short `--help` output with a plural-only regular expression and truncated another subcommand's help output to 15 lines, then reported `"I saw no ..."` and `"not as described"` without stating the filters or reading current official documentation.
2. **Hedged absence wording bypassed face-value checking:** Existing claim-checking rules required naming what was tried and how it failed only for explicit impossibility claims (`"can't"` / `"could not"`), letting bare absence claims (`"I saw no X"`, `"none found"`) pass on their face and ride verified-review chaining downstream.
3. **Unreliable CLI probing substituted for documentation:** Grepping or blindly executing binaries and relying on `--help` snippets alone misses documented capabilities whose subcommand names or terse help summaries do not match a guessed filter.

How should `academicOps` require verifiable search evidence for absence claims and documentary or observed-failure evidence for functionality claims across agents and claim checkers?

### Goal, Principles, and Classification

- **Goal**: Require every claim that something was not found or is absent to state how it was searched, and require every functionality or lack-of-capability claim to rest on current documentary evidence or an observed failure result rather than bare absence, blind binary grepping, or `--help` output alone.
- **Principles served (`specs/VISION.md`)**: `General, never specific`, `Boundary QA`, `Simple wins`, `Core is small; the rest is replaceable`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`axiom`** (`specs/FRAMEWORK-CHANGE.md` steps 2 and 7) -- updates the universal `honest-epistemics` axiom (`plugins/crew/rules/environment/honest-epistemics.md`), `plugins/crew/CORE.md`, `plugins/crew/skills/hearsay/SKILL.md`, and `SURFACE-INIT.md` on explicit owner direction.

## Considered Options

1. **Change nothing**: Leaves bare absence claims (`"I saw no X"`, `"none found"`) unchecked at face-value review and allows agents to infer missing software functionality from filtered `--help` output or blind binary grepping.
2. **Clarify only the claim-checking skill (`plugins/crew/skills/hearsay/SKILL.md`)**: Catches defects only after a helper produces a weak hand-back instead of instructing executing agents up front, and leaves the universal `honest-epistemics` axiom silent on search and documentary evidence.
3. **Extend `plugins/crew/rules/environment/honest-epistemics.md`, `plugins/crew/CORE.md`, `plugins/crew/skills/hearsay/SKILL.md`, and `SURFACE-INIT.md` together (chosen)**: Sets one consistent evidentiary standard across both executing agents (what to include when claiming absence or tool capabilities) and claim checkers (what to flag when an argument relies on bare absence, undisclosed filters, or `--help`-only proofs), without adding hooks or mechanical parsers.
4. **Wider rule requiring exhaustive negative proofs for every negative statement**: Covers non-software domains and ordinary negative observations where exhaustive negative proof is impossible or pedantic; rejected because it conflicts with ordinary-meaning scoping and creates false-positive checker objections on routine work.

## Decision Outcome

Chosen option: **Option 3**.

1. **Universal axiom (`plugins/crew/rules/environment/honest-epistemics.md`)**: Requires any not-found or absence claim to supply supporting evidence of how it was searched (sources inspected, exact queries, commands, or filters run, and any caps or truncations), and requires functionality or lack-of-capability claims to rest on documentary evidence from current official documentation (an explicit statement of lack or cited negative web-search results with queries) or an observed failure result -- never a bare claim of absence, blind binary execution or grepping, or `--help` output alone.
2. **Hand-back contract (`plugins/crew/CORE.md`) and non-plugin baseline (`SURFACE-INIT.md`)**: Mirror the search-evidence and documentary/failure-result requirements directly in hand-back and baseline instructions.
3. **Face-value claim checking (`plugins/crew/skills/hearsay/SKILL.md`)**: Requires checkers to flag bare not-found/absence claims lacking search evidence, absence conclusions drawn from narrowed filters or truncated output that could hide the answer, and functionality or lack-of-capability claims lacking documentary evidence or an observed failure result.

### Delivery, Leakage, and Placement

- **Audience**: Every agent investigating systems, codebases, or tools and every claim checker evaluating hand-backs or user-facing answers.
- **Delivery**:
  - `plugins/crew/rules/environment/honest-epistemics.md` flattens into `rules/honest-epistemics.md` per client build (`read`: `build/tree.py`), installs into client rule directories, and bakes into the standalone claim-checking service's `axioms` bundle at its next rule sync (`read`: `specs/enforcement/axioms-ownership.md`).
  - `plugins/crew/CORE.md` injects at `SessionStart` for interactive sessions (`read`: `specs/agents/startup-core-routing.md`).
  - `plugins/crew/skills/hearsay/SKILL.md` loads when checking arguments and syncs into the claim-checking service's skill bundle (`read`).
  - `SURFACE-INIT.md` supplies non-plugin surfaces (`read`).
- **Leakage**: None; the standard applies across every agent that searches or makes capability claims.
- **Placement**: Placing the standard in `honest-epistemics.md`, `CORE.md`, `hearsay/SKILL.md`, and `SURFACE-INIT.md` reaches executing agents and checkers alike with zero hooks or new files.

## Consequences

- **Good, because** an agent cannot pass face-value review with a hedged `"I saw no X"` or `"none found"` claim that conceals a broken filter, truncated output, or unchecked documentation.
- **Good, because** functionality claims rest on current official documentation or documented execution failures instead of brittle CLI flag guessing or binary grepping.
- **Bad, because** concise hand-backs carry one extra line naming the search boundary or documentary source when asserting absence, and checkers must distinguish ordinary admissions of unperformed work (`"I did not test this"`) from unsupported absence claims (`"none found"`).
- **What would show this decision wrong**: Checkers flagging plain admissions of unperformed work (`"I did not check X"`), demanding exhaustive negative proofs for ordinary scoped local checks where the full inspected boundary was stated, or continuing to pass undisclosed filtered-search absence claims cleanly.
