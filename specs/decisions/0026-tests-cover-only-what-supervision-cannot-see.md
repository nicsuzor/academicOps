---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Keep Only the Tests a Supervising Agent Cannot Replace

## Context and Problem Statement

The v2 conformance cycle added 3,201 net lines of tests and test scaffolding in five days: tests of a test helper, assertions that built markdown contained given paragraphs, permutations of cases already covered, and checks that removed code stayed removed. On 2026-12-27 the owner directed a severe cut: mechanical tests are the wrong tool for an agent-instruction harness, agent behaviour is tested under a supervising agent, and only what is genuinely useful and necessary stays. PR `#3983` removed 2,976 of those lines and kept three pieces.

`.agents/rules/tests-verify-behaviour.md` already banned mirror tests and tests of markdown, yet every line cut had been written under it. It set no bar for whether a test is needed at all, and two of its lines pushed volume: a test for every fix, and hooks spawned across every environment. `specs/FRAMEWORK-CHANGE.md` (`Adding a New Component`) also asked for an integration test with new code.

What bar does a test meet to enter or stay in this repository's suite, and where is it stated?

### Goal, Principles, and Classification

- **Goal**: The suite holds only tests that are useful and necessary; how agents behave is judged in supervised live runs.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `Agents judge; mechanisms deliver`, and `Nothing certifies itself`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- rewords one repository rule. Instructions only, the lightest kind (`.agents/rules/enforcement-changes.md`): zero hooks, zero CI gates, zero axiom edits.

## Considered Options

- **Option 1: Change nothing** -- The rule that admitted 3,201 lines admits them again in the next cycle.
- **Option 2: Cut the two volume-pushing lines only** -- Removes the pressure to add tests but still gives a writer no question to answer before adding one.
- **Option 3: State a necessity bar in the rule and cut what conflicts with it (chosen)** -- A test stays only where a named failure would otherwise go unseen by an agent supervising a live session.
- **Option 4: A mechanical limit on the suite (line budget or CI gate)** -- Replaces a judgment with a number, against `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 3**. `.agents/rules/tests-verify-behaviour.md` now reads:

- **Necessity bar**: keep or add a test only when its author can name what would go wrong without it and why an agent supervising a live session would not see it: a failure in deterministic code that is silent, out of band, or already irreversible by the time anyone looks. A test that does not meet the bar is deleted.
- **Agents are judged, not asserted**: instructions, skills, and agent behaviour are verified in live runs read by a supervising agent, and specs by review. Code never grades prose or a session.
- **Outputs, not contents**: tests exercise public interfaces against real outputs, never internals, private helpers, configs, built markdown, or source text. Test helpers and scaffolding get no tests of their own.
- **Banned**: mirror, tautological, implementation-coupled, and one-off tests; permutations of a case already covered; tests that a removed thing stays removed.
- **Quality**: unchanged (single-behaviour, hermetic, independently expected; doubles are never evidence of agent behaviour; policy inputs in `tests/policy.toml`).

Removed from the rule: a red-before-fix test for every fix, and spawning hooks across environments. `specs/FRAMEWORK-CHANGE.md` (`Adding a New Component`, step 4) now asks for a test only where this rule calls for one. The three pieces PR `#3983` kept show the bar applied: the loopback launcher that keeps live tests off the live knowledge base ([ADR 0023](0023-isolated-test-kb-and-bulk-delete-confirmation.md)), one trace-duration test, and one bot-token isolation check. Tests that predate v2 are judged against the same bar in a follow-on change.

### Delivery, Leakage, and Placement

- **Audience**: Agents and contributors writing, reviewing, or removing tests in this repository.
- **Delivery**: `.agents/rules/tests-verify-behaviour.md` is a repository rule (`trigger: always_on` frontmatter, `read`) named as required reading by `AGENTS.md` and `.agents/CORE.md` (`read`; whether a given session loads it is `inferred`). `specs/FRAMEWORK-CHANGE.md` is read for every framework change (`read`).
- **Leakage**: None -- `.agents/` is absent from every built plugin (`observed`: no match in `make build` output), so installed plugins and other repositories never load it.
- **Placement**: The existing test rule is the one place a test writer in this repository already reads. An axiom would bind every project to this repository's testing choice; a workflow step would miss ad hoc edits.

### Consequences

- Good, because the suite stays small enough to read, each kept test has a stated reason, and qualitative judgment of agent behaviour stays with an agent reading the real session.
- Bad, because a regression in untested code is caught only when a supervised run exercises it, a fix no longer leaves a regression test behind by default, and whether a supervisor would see a failure is a judgment two agents can make differently.
- **What would show this decision wrong**: A defect reaching a release that a removed kind of test would have caught and no supervised run surfaced, or the suite regrowing with tests that cannot name their failure.

## History

- **2026-12-27**: Recorded after PR `#3983` applied the bar to the tests v2 added.
