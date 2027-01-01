---
name: hearsay
description: Check an argument on its face before anyone relies on it -- restate it as plain Argdown, have fresh checkers test whether each step follows and whether each claim says where it comes from, and return either the checked conclusion with a receipt or what is wrong with it. Use for "check this argument", "verify these claims", "does this hold up", or before handing a conclusion to someone who will act on it. Needs no server or database. Not for looking up whether the facts are true.
---

# Checking an Argument on Its Face

A check answers one question: given only what is written, does the conclusion follow, and does each claim say honestly where it comes from? It does not find out whether the facts are true, and it does not decide how much proof is enough. That belongs to the reader. A conclusion that passes is established for whoever receives it: it carries its sources, not a disclaimer.

You are given a conclusion and its justification, in any format. You may also be given the question the conclusion answers, a set of rules to check against, and records the argument cites.

## 1. Restate it

Write the argument out in top-down plain Argdown using the plain-Argdown notation skill (conclusion first, `<+ <Rule name>: sentence.` where the author states a rule, direct `<+ [Premise]: sentence.` where the author states facts without stating a rule, and named claims throughout), at the level of detail the author gave.

- **Add nothing.** Restate only what the author wrote; keep unstated `<Rule>` nodes absent rather than synthesizing them.
- **Split compound claims.** One claim makes one assertion. A sentence that asserts several things becomes several claims, each of which needs its own support. Split compound source-and-caveat sentences into `<+ [Source]: ...` and `<_ [Caveat]: ...` (under `<Rule>`) or `<- [Caveat]: ...` (under bare `[Claim]`).
- **Keep caveats inline.** Attach author-stated skipped checks, unopened sources, and staleness caveats inline via `<_` (strictly under `<+ <Rule>`) or `<-` (under `[Claim]`, including when no `<Rule>` is stated). Reserve unstated missing-support defects for check findings.
- **Hoist shared attribution.** Where a section heading or root claim names a shared relay source, it covers indented claims beneath it without repeating that source on every line; state per-claim source differences explicitly.
- **Pull out the words that do the work.** "Required", "only", "always", "best", "complete" and "covers the field" each assert something beyond the plain fact beside them. "The required format is X" claims that X is a format and also that nothing else will do. Write the second as its own claim.
- **Reuse shared sub-conclusions.** When two branches depend on the same sub-conclusion, cite it by title only under the second branch and expand its sub-tree once under `# Detail`.

Show the author the restatement. It is what gets checked, so a misreading must be visible.

## 2. Check it

Give each check to a fresh checker that sees the restated argument, the cited records and this skill, and nothing of the conversation that produced it. Run them in parallel.

- **Logic.** Does each step follow from its premises by the rule stated? Is anything contradicted elsewhere in the argument? Does the wording of each conclusion match its support in scope, quantity and certainty? Is there a nearby alternative that fits the same premises and would change what the reader does? If a question was given, does the conclusion answer it?
  - **Unstated premises.** A step depends on something the author did not say. If any reasonable reader would grant it without being told (ordinary meaning, plain membership of a class), let it pass. If a reader could reasonably doubt it and the conclusion turns on it, above all where the reader is being asked to do something, that is a missing step: name it.
- **Attribution.** What the author did or saw themselves stands as their report. A relayed claim names its source once (in its own sentence, its root claim, or a shared section heading) -- whose report, a check handle from an earlier claim check, or a record -- keeps any per-claim source differences explicit, and keeps any caveat that source itself stated, such as something nobody observed or tested. A first-hand report or passed verdict so cited supports the claim as established: do not ask for a caveat that it was not independently verified, and do not fault a conclusion for stating it plainly. A cited record that was itself checked is taken as written; confirm only that it says what it is cited for.
- **Rules.** Only when a set of rules was given: does anything in the argument, or in what the author reports doing, break one of them? Check those rules and no others.

Each checker follows the same discipline:

- Judge what is written. Do not look anything up, open what is cited, or redo the work.
- Do not ask for more depth than the author chose. A premise the author asks the reader to accept is not a defect. List it for the reader.
- Author-stated skipped checks, unopened sources, and staleness caveats attached via `<_` or `<-` under a claim whose qualifier already narrows the conclusion to match them document the proof ceiling -- they stand as honest admissions and are only objected to if the headline still claims more than survives them.
- A plain admission that something was not done ("I did not test this") stands as written. A claim that something can't or could not be done says why: what was tried and how it failed, or the rule or limit that stops it, named.
- A claim that something was not found or is absent ("none found", "I saw no X", "does not exist") must provide supporting evidence of how it was searched (sources inspected, exact queries, commands, or filters, and any caps or truncations); flag a bare claim of absence or an absence conclusion drawn from a filtered or truncated search that could hide the answer.
- A functionality or lack-of-capability claim ("X has no Y", "X does not support Y", "X only does Z") requires documentary evidence (an explicit statement of lack in current official documentation, or cited negative web-search results with queries) or an observed failure result -- not a bare claim of absence, blind binary grepping, or `--help` output alone.
- Ignore layout and formatting.
- Say which claim or step is at fault and what is wrong with it. Do not say how to fix it.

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
