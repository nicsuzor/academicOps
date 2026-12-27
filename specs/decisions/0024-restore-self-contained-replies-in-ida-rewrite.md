---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Make Ida's Replies Readable Cold, Without the Earlier Thread

## Context and Problem Statement

A reply can pass the claim check, which finds nothing untrue in it, and still fail a user who returns hours later with only that message. It assumes they remember the thread, leaves an ID or shorthand unexplained, cites lines without saying what they do, or asks for a decision without its trade-offs. On 2026-12-27 a checked reply asked the user whether to keep some clauses, named only by file and line, and they had to ask which clauses. The owner directed that the earlier self-contained briefing standard be restored. Where should it live, and what is the least wording that makes Ida apply it?

### Goal, Principles, and Classification

- **Goal**: Every reply from Ida, and every decision request in particular, makes sense on its own, and face Ida rejects a summary that does not.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Know before changing`; the axioms `human-readability-first`, `single-source-of-truth`, `proportionate`, and `judgment-non-delegable`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2), because it changes what face Ida holds a **Summary** to. Instructions only, with no hook, checker, or axiom change.
- **Owner limits**: Restore wording the owner previously had and add no prohibition; anyone wanting other wording says why and takes it back to the coordinating agent. No edit to `plugins/ida-telegram/` or any axiom.

## Considered Options

- **Change nothing**: Leaves the failure open.
- **Clarify or cut existing text only**: Removing the phrases that pulled against context gives neither a worked contrast nor a cold-reader test for face Ida.
- **Add a one-line rule to the reply-rewriting skill**: Still missed in one of three authoring runs.
- **Restore the standard with a worked example in the skill, cut the opposing phrases, and give face Ida the cold-reader test (chosen)**.
- **Put it in a universal axiom, `plugins/crew/CORE.md`, or a mechanical checker**: Axioms are reserved to the owner and reach workers that never speak to the user, `CORE.md` does not reach Ida's twin, and self-containment needs judgment.

## Decision Outcome

Chosen option: **restore the standard in the skill and give face Ida the cold-reader test**.

- `plugins/ida/skills/rewrite/SKILL.md`, Register 1, has a **Self-contained** section with a WRONG/RIGHT decision request: "One message answers the whole request, with no back-references. Say in plain words what each thing is and what it does; if you don't know, find out before you send."
- In the same register, **Name things** requires every ID's plain-language name "(looked up, never guessed)", with no exemption when the source gives none; **Keep the hedges** no longer says to cut restated context; and **One decision at a time** requires what is being decided, the trade-offs, and what follows from each answer, with a recommendation.
- `plugins/ida/agents/ida.md`, face Ida's receipt check, reads the **Summary** "as the user will: later, with nothing but this message" and rejects one that fails materially, "too long or not self-contained included".

The skill stays the one home for reply style; the sentence in `ida.md` sets the reading stance without repeating the rule. It complements [ADR 0008](0008-reserved-decisions-reach-the-user-once.md) (whether and by whom a reserved decision is brought), [ADR 0017](0017-two-ida-receipt-checking-chain.md) (the two-Ida receipt check, unchanged), and [ADR 0021](0021-ida-citations-below-the-fold.md): exact source pointers go below the fold, and what the reader needs to understand or decide stays above it.

Trials on one Claude Sonnet model, using one failed message (inputs not held in this repository): authoring explained the clauses in 0 of 3 runs under the old text, 2 of 3 with a one-line rule, and 3 of 3 with the chosen wording and example; face Ida caught the missing explanation in 0 of 2 runs before and 2 of 2 after.

### Delivery, Leakage, and Placement

- **Audience**: Face Ida, Ida's twin, `/nope` workers, direct `/rewrite` callers, and other sessions that write to the user through the skill.
- **Delivery**: The `ida` plugin ships `ida.md` and the skill, with no hook. Both Idas are told to load the skill fresh each round, `/nope` loads it, and the `ida-telegram` instructions defer to it when `ida` is installed (read; runtime loading inferred; installed copies change on reinstall).
- **Leakage**: None outside sessions using the skill. The new wording sits in Register 1, not the outside-reader register; verbatim review verdicts and the identity block stay exempt.
- **Placement**: The skill reaches drafting, judging, and direct rewrites from one place; `ida.md` alone would miss the other callers. Not covered: sessions without the `ida` plugin (including `ida-telegram` alone, the group channel, headless workers, and surfaces using pasted `SURFACE-INIT.md`), and face Ida's own halt and empty-turn messages.

### Consequences

- Good, because the user can act on a reply without scrolling back or looking anything up, with the style still maintained in one skill.
- Bad, because replies run slightly longer, an unexplained reference in a crew report costs the twin another lookup, nothing mechanical enforces the rule, the trial sample is very small, and the routes above remain uncovered.
- **What would show this decision wrong**: With the skill loaded, replies still arrive with bare IDs, unexplained references, or back-references, or face Ida accepts them; summaries bloat or drag evidence above the fold; twins guess explanations instead of looking them up; or decision-card framing appears in outside-reader drafts.

## History

- **2026-08 to 2026-09**: `ida.md` carried the standard, finally worded "He may read your reply hours later, having forgotten what he asked. No back-references." (`0dd3bacf6`).
- **2026-10-10 to 2026-11-20**: Cut to "Usable cold without back-references" (`3f0925367`), then removed during instruction slimming (`25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-25**: The reply-rewriting skill became the one home for style (`80a1abc97`) and told writers to cut restated context; ID naming was later limited to "where the source gives one".
- **2026-12-27**: Proposed, passed the step 6 review, and built (`a204123ea`, PR `#3982`), targeting `dev` because the branch first directed had already been merged and deleted.
