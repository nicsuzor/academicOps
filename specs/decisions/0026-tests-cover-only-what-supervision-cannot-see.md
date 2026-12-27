---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Keep Only the Tests a Supervising Agent Cannot Replace

## Context and Problem Statement

The v2 conformance cycle added 3,201 net lines of tests and test scaffolding in five days: tests of a test helper, assertions that built markdown contained given paragraphs, permutations of cases already covered, and checks that removed code stayed removed. On 2026-12-27 the owner directed a severe cut: mechanical tests are the wrong tool for an agent-instruction harness, agent behaviour is tested under a supervising agent, and only what is genuinely useful and necessary stays. PR `#3983` removed a net 2,976 of those lines.

`.agents/rules/tests-verify-behaviour.md` already banned mirror tests and tests of markdown, yet every line cut had been written under it. It set no bar for whether a test is needed at all, and two of its lines pushed volume: a test for every fix, and hooks spawned across every environment. `specs/FRAMEWORK-CHANGE.md` (`Adding a New Component`) also asked for an integration test with new code.

What bar does a test meet to enter or stay in this repository's suite, and where is it stated?

### Goal, Principles, and Classification

- **Goal**: The suite holds only tests that are useful and necessary; how agents behave is judged in supervised live runs.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `Agents judge; mechanisms deliver`, and `Nothing certifies itself`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- rewords one repository rule. Instructions only, the lightest kind: zero hooks, zero CI gates, zero axiom edits.
- **Trigger, surface, and scope (`.agents/rules/enforcement-changes.md`)**: triggered when a test is written, reviewed, or removed; the surface is the one repository rule and the two texts that point to it; scope is this repository's suite and no other project.

## Considered Options

- **Option 1: Change nothing** -- The rule that admitted 3,201 lines admits them again in the next cycle.
- **Option 2: Cut the two volume-pushing lines only** -- Removes the pressure to add tests but still gives a writer no question to answer before adding one.
- **Option 3: State a necessity bar in the rule and cut what conflicts with it (chosen)** -- A test stays only where a named failure would otherwise go unseen by an agent supervising a live session.
- **Option 4: A mechanical limit on the suite (line budget or CI gate)** -- Replaces a judgment with a number, against `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 3**. [`.agents/rules/tests-verify-behaviour.md`](../../.agents/rules/tests-verify-behaviour.md) holds the wording; this record holds what changed and why.

- **Added, the necessity bar**: a test is kept or added only when its author can name what would go wrong without it and why an agent supervising a live session would not see it: a failure in deterministic code that is silent, out of band, or already irreversible by the time anyone looks. A test that does not meet the bar is deleted by whoever is writing, reviewing, or changing tests, and the rule gives the three kinds the v2 cycle produced as examples (a permutation of a case already covered, a check that a removed thing stays removed, a test of a test helper). The three conditions are the reasons PR `#3983` gave for each piece it kept, in a pull request the owner approved; they apply the owner's direction and `Agents judge; mechanisms deliver`.
- **Added, where agent behaviour is verified**: instructions, skills, and agent behaviour are verified in live runs read by a supervising agent, and specs by review (the rule previously said this in a parenthesis).
- **Folded in**: the defect check (name the failure first; the test fails when it is present) is now part of the bar.
- **Removed**: a red-before-fix test for every fix, because a fix earns a test only by meeting the bar; and spawning hooks across environments to assert a fail-closed exit, because it produced 45 environment permutations of one case and a hook test that meets the bar needs no separate mandate.
- **Unchanged**: outputs not contents (sharpened to name private helpers, built markdown, and source text), the banned defects, policy inputs in `tests/policy.toml`, and the rest of the quality line.
- **Changed**: the quality line's last clause now reads "observed runs (the live session or its stored trace)" so that it agrees with the line on agent behaviour.

`specs/FRAMEWORK-CHANGE.md` (`Adding a New Component`, step 4) and `.github/copilot-instructions.md` now ask for a test only where the rule calls for one, and `specs/polecat/spec-partial-work-tight-loop-delivery.md` (clause 3) asks that each acceptance criterion of a partial chunk be verified by observed evidence where it asked for a green test. PR `#3983` applied the bar to the tests v2 added and kept two, each with a named unseen failure: one trace-duration test and one bot-token isolation check. The loopback launcher it also kept is a safety tool for live runs, not a test ([ADR 0023](0023-isolated-test-kb-and-bulk-delete-confirmation.md)). The pre-v2 suite was judged against the same bar, removing all 13 disabled-hook skipped tests and leaving only tests with named silent, out-of-band, or irreversible failures (plus conditional tool-availability skips where an external binary such as `git` or `agy` is absent). Active `plugins/crew/hooks/agy_tracer.py` has no dedicated parity suite after its mock-heavy tests were removed; its shared export/redaction path is covered through `lib/hooks/claude_code_tracer.py`, and `agy`-specific transcript paths rely on supervised live runs unless an unseen out-of-band regression warrants a public-interface test.

### Delivery, Leakage, and Placement

- **Audience**: Agents and contributors writing, reviewing, or removing tests in this repository.
- **Delivery**: `.agents/rules/tests-verify-behaviour.md` is a repository rule (`trigger: always_on` frontmatter, `read`) reached from `AGENTS.md` through `.agents/CORE.md`, which names `.agents/rules/` under `Read first`, and pointed to by `.github/copilot-instructions.md` and step 4 of `Adding a New Component` (`read`; whether a given session loads it is `inferred`).
- **Leakage**: None -- `.agents/` is absent from every built plugin (`observed`: no match in `make build` output), so installed plugins and other repositories never load it.
- **Placement**: The existing test rule is the one place a test writer in this repository already reads. An axiom would bind every project to this repository's testing choice; a workflow step would miss ad hoc edits.

### Consequences

- Good, because the suite stays small enough to read, each kept test has a stated reason, and qualitative judgment of agent behaviour stays with an agent reading the real session.
- Bad, because a regression in untested code is caught only when a supervised run exercises it, a fix no longer leaves a regression test behind by default, `agy_tracer.py`'s `agy`-specific transcript handling currently has no dedicated automated test coverage, and whether a supervisor would see a failure is a judgment two agents can make differently.
- **What would show this decision wrong**: A defect reaching a release that a removed kind of test would have caught and no supervised run surfaced, or the suite regrowing with tests that cannot name their failure.

## History

- **2026-12-27**: Recorded after PR `#3983` applied the bar to the tests v2 added.
