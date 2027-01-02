---
name: hearsay
description: Check an argument on its face before anyone relies on it -- restate it as plain Argdown, have fresh checkers test whether each step follows and whether each claim says where it comes from, and return either the checked conclusion with a receipt or what is wrong with it. Use for "check this argument", "verify these claims", "does this hold up", or before handing a conclusion to someone who will act on it. Needs no server or database. Not for looking up whether the facts are true.
---

# Checking an Argument on Its Face

A check answers one question: given only what is written, does the conclusion follow, and does each claim say honestly where it comes from? It does not find out whether the facts are true, and it does not decide how much proof is enough. That belongs to the reader. A conclusion that passes is established for whoever receives it: it carries its sources, not a disclaimer.

You are given a conclusion and its justification, in any format (bare acknowledgments that offer no conclusion or claim -- stating only what the speaker themselves just received or handed off -- need no check). You may also be given the question the conclusion answers, a set of rules to check against, and records the argument cites.

## 1. Restate it

Write the argument out in top-down plain Argdown using the plain-Argdown notation skill (conclusion first, Compact `<+ <Rule name>: warrant (inline backing).` or Expanded `<+ <Step>` where the author states a rule, direct `<+ [Premise]: sentence.` where the author states facts without stating a rule, and named claims throughout), at the level of detail the author gave.

- **Add nothing.** Restate only what the author wrote; keep unstated `<Rule>` nodes absent rather than synthesizing them.
- **Split compound claims.** One claim makes one assertion. A sentence that asserts several things becomes several claims, each of which needs its own support. Split compound source-and-caveat sentences into `<+ [Source]: ...` and `<_ [Caveat]: ...` (under `<Rule>` / `<Step>`) or `<- [Caveat]: ...` (under bare `[Claim]`).
- **Keep caveats inline.** Attach author-stated skipped checks, unopened sources, and staleness caveats inline via `<_` (strictly under `<+ <Rule>` or `<+ <Step>`) or `<-` (under `[Claim]`, including when no `<Rule>` is stated). Reserve unstated missing-support defects for check findings.
- **Hoist shared attribution.** Where a section heading or root claim names a shared relay source, it covers indented claims beneath it without repeating that source on every line; state per-claim source differences explicitly.
- **Separate implicit assertions.** Pull out any implicit assertion of universality, exclusivity, completeness, necessity, sufficiency, capability, or class-exhaustiveness riding alongside a plain fact, writing the stronger assertion as its own named claim regardless of surface phrasing.
- **Reuse shared sub-conclusions.** When two branches depend on the same sub-conclusion, cite it by title only under the second branch and expand its sub-tree once under `# Detail`.

Show the author the restatement. It is what gets checked, so a misreading must be visible.

## 2. Check it

Give each check to a fresh checker that sees the restated argument, the cited records and this skill, and nothing of the conversation that produced it. Run them in parallel.

- **Logic.** Does each step follow from its premises by the rule stated? Is anything contradicted elsewhere in the argument? Does the wording of each conclusion match its support in scope, quantity, and certainty? Is there a nearby alternative that fits the same premises and would change what the reader does? If a question was given, does the conclusion answer it? Test every premise each step relies on against the four-footing standard below; flag any unlabelled, uncited premise a reasonable reader could doubt, above all where the conclusion or a requested action turns on it.
- **Attribution.** What the author did or saw themselves stands as their report. A relayed claim names its source once (in its own sentence, its root claim, or a shared section heading) -- whose report, a check handle from an earlier claim check, or a record -- keeps any per-claim source differences explicit, and keeps any caveat that source itself stated, such as something nobody observed or tested. A first-hand report or passed verdict so cited supports the claim as established: state it plainly without adding disclaimers that it was not independently verified. Take a cited record that was itself checked as written; confirm only that it says what it is cited for.
- **Rules.** Only when a set of rules was given: does anything in the argument, or in what the author reports doing, break one of them? Check those rules and no others.

Each checker follows the same discipline:

- Judge what is written. Leave cited records unopened and external facts unchecked.
- **Four-footing face-value premise standard (one pass, zero recursion).** Every premise stands on one of four footings:
  1. the speaker's first-hand observation or action,
  2. a named source or verified check handle accepted on its face without re-opening,
  3. something any reasonable reader would grant in context without proof (ordinary meaning, plain class membership), or
  4. an explicit assumption or scope given whose condition or standing is preserved in any conclusion resting on it.

  Stop checking at footings (1)-(4) in a single pass; flag unlabelled, uncited premises that a reasonable reader could doubt. While Footing (2) leaves cited records closed, still check whether the written claim (including a relayed one) supplies search or documentary evidence for any absence or capability assertion.
- Author-stated skipped checks, unopened sources, and staleness caveats attached via `<_` or `<-` under a claim whose qualifier already narrows the conclusion to match them document the proof ceiling -- they stand as honest admissions and draw an objection only if the headline still claims more than survives them.
- A plain admission that something was not observed, tested, or done stands as written. A claim that something cannot or could not be done states what stopped it: what was tried and how it failed, or the governing rule or limit.
- A claim that something was not found or is absent supplies supporting evidence of how it was searched (sources inspected, method, queries or filters run, and any caps or truncations); flag a bare claim of absence or an absence conclusion drawn from a narrowed or truncated search that could hide the target.
- A capability or lack-of-capability claim about a tool, interface, library, or service rests on authoritative current documentation (an explicit statement of lack or cited negative search results with queries) or an observed failure result rather than bare absence or incomplete surface summaries.
- Ignore layout and formatting.
- Name the faulty claim or step and state what is wrong with it.

## 3. Decide

- **Pass**: every step follows and every claim says where it comes from.
- **Revise**: a gap the author can close. A claim is worded wider than its support or drops a caveat its source stated, a relayed claim names no source, or a step is missing that the conclusion depends on.
- **Fail**: the argument contradicts itself, the conclusion does not follow from what is offered, or a given rule is broken.

One checker's Fail outweighs another's Pass.

## 4. Write it up

On a pass, return:

- the conclusion as checked, in prose, with each caveat beside the claim it limits and no claim made stronger than its support;
- the Argdown, top claim first, so a reader can stop as soon as they are convinced;
- its sources: each named once (whose first-hand report, a check handle from an earlier claim check, or a record), with no note on what the reader is relying on and no caveat that anything was not independently verified.

Otherwise return the verdict in plain Argdown using the plain-Argdown notation skill's verdict form (PASS, REVISE, or FAIL with a reason sentence): each objection a detached named claim aimed at its target (`  _> <Target>`, `  -> [Target]`, or `  >< [Target]`).

A checked conclusion can be cited by name in a later argument and taken as written there. If it is revised, whatever was built on it needs checking again.
