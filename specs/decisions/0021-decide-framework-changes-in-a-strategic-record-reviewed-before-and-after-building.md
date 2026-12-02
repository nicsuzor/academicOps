---
status: proposed
date: 2026-12-02
decision-makers: ["framework-owner"]
---

# Decide Framework Changes in a Strategic Record, Reviewed Before and After Building

## Context and Problem Statement

Changes to this repository were being designed while they were built, so a change could be over-specific, out of scope, or at odds with what the framework is for, and nothing caught it until the owner read the finished pull request. The goals and principles every change answers to were spread across the README, the knowledge base, enforcement theory, the axioms and an unadopted draft, so no agent could be held to them. How should a change be decided and checked so that it fits the framework before any of it is built, and so that a reader can see from the pull request that the process was followed?

## Considered Options

1. **Change nothing.** Rely on the axioms, project rules and post-build review already in place.
2. **Clarify existing text.** Add the principles to `.agents/CORE.md` and sharpen the rules that already exist.
3. **One goals page and one change workflow.** Put the goals and principles on one page (`specs/VISION.md`), and route every larger change through a single project workflow: read the page, decide in the subject's decision record, pass an alignment and axiom review of that record before building, build to the craft standard, and pass a full review posted on the pull request. Reviews are sized to risk. Rule changes run the enforcement options pass; axiom changes take a heavier path.
4. **A mechanism.** A hook or required check that blocks a pull request lacking a record or a review.

## Decision Outcome

Chosen option 3, because the failure is in the order of work, not in a missing rule: the review came after the build, against principles no one had written down in one place. A workflow fixes the order, and one page gives the review something to judge against. It adds one line of always-on text, and a reviewer judges the work.

- Option 1 leaves the order as it was.
- Option 2 adds always-on text that every session in this repository loads, and still reviews nothing before the build.
- Option 4 is mechanical enforcement with no pattern of failures under a lighter measure behind it, which the enforcement escalation rules forbid.

The decision record is the strategic document for its subject: the problem as a class, the goal and principles served, the options, the choice and its costs, and what would show it wrong. It states its subject's decision as it currently stands, with earlier positions in its history, as the [decision record spec](../meta/architectural-decision-records.md) sets.

An axiom change is held to more: a pattern of failures across projects, general wording, two blind reviews (one briefed to keep the axioms unchanged), a pull request holding only the proposal, and the owner's approval of the exact wording before it is built. Axioms load into every agent in every project, so a bad one costs the most.

Reviews are sized to risk. A small, safe fix, one that changes no rule, axiom or design decision, gets one light check by someone who did not make it. Any larger change keeps both reviews, before and after building.

The enforcement map changes only when an axiom, or a mechanism enforcing one, changes, and states the result as current state.

### Consequences

- Good, because a misfit is caught when the record is reviewed, before anything is built.
- Good, because every step leaves something on the pull request, so checking the work means checking that the process was followed.
- Good, because the goals and principles have one home that specs, workflows and reviewers point to.
- Bad, because larger changes now take two reviews. A small, safe fix takes one light check, and a fix that restores what a record already says leaves the record unchanged.
- Bad, because it depends on agents classifying a change correctly. The alignment review rules on the classification, or, for a small fix, its one check.
- It is failing if pull requests are still closed as over-specific or out of keeping after passing the alignment review, or if small fixes stall on ceremony.

## History

- 2026-12-02: first recorded with two reviews for every change; the same day the owner chose to size reviews to risk, so a small, safe fix gets one light check (academicOps#3827).
