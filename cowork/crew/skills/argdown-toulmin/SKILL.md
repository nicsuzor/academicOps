---
name: argdown-toulmin
description: How to write an argument in plain Argdown -- named claims in prose sentences, premises and a conclusion joined by the rule that licenses the step, and the relations between them. Use for standalone .argdown documents, handbacks between agents, and verdicts on another agent's argument.
---

# Writing Arguments in Argdown

Write an argument so that a person can read it as prose and a parser can draw it. Use standard Argdown and nothing on top of it: no metadata blocks, no tags, no categories of evidence. Anything a reader needs to know about a claim (where it comes from, how sure you are, what it leaves open) goes in the sentence itself.

Replies to the user and PR or issue text stay Markdown.

## The Parts

- **A claim** is one prose sentence with a name: `[Name]: sentence.` Name a claim when something else refers to it, and reuse the name exactly to mean the same claim. Say where a claim comes from in the sentence: a citation, a quote, a file and line, or "I assume".
- **An argument** has a name in angle brackets and lists its premises, then the step, then the conclusion:

  ```argdown
  <Why the spike is the retries>

  (1) [Slow spans hit 429]: Every span slower than 1,500 ms in the 12 October traces returned HTTP 429.
  (2) [Concurrency raised]: The deploy raised worker concurrency from 4 to 16 (worker/pool.py:34-48).
  -- Four times the concurrency against an unchanged quota produces retry storms. --
  (3) [Spike is the retries]: The latency spike comes from 429 retries and not from general slowness.
  ```

- **The step** is the line between the premises and the conclusion. A plain line of four hyphens (`----`) says only "therefore". A sentence between two hyphen pairs states the rule that licenses the step: why these premises are enough for this conclusion. State the rule whenever it is not obvious, in one plain sentence without commas (the parser splits the line on commas).
- **Chaining**: an argument's conclusion becomes a premise of the next argument by reusing its name. That is how an argument builds up from small steps to its main claim.

## Relations

Write a relation on its own indented line under the claim or argument it starts from:

- `+>` supports, and `<+` is supported by.
- `->` attacks a claim, and `<-` is attacked by.
- `_>` undercuts an argument: it attacks the step, not a premise.
- `><` marks two claims that contradict each other.

An objection is an ordinary named claim with an attack or an undercut on what it objects to. A reply to an objection is an attack on the objection. Say in the sentence how serious an objection is and what would answer it.

## Handbacks

A handback may be in any format (crew `CORE.md`). When you write one in Argdown, keep it short:

- Open with `Ask:` restating the instructions you received, and `Acceptance:` quoting the acceptance criteria when you were given them.
- Then the main conclusion as one named claim, with the conclusions that support it listed under it (`<+ [Name]: sentence.`).
- Then only the arguments you stand behind, at the depth the reader needs. Leave out your working.
- Something routine you did yourself is one claim on one line: `[Wrote task]: I wrote the results to note xyz123.` A one-line lookup is one claim with its source in the sentence.

## Verdicts

A verdict on someone else's argument opens with `Verdict: PASS`, `REVISE` or `FAIL` and a `Reason:` sentence saying whether the premises carry the conclusion. Each objection follows as a named claim aimed at what it objects to:

```argdown
Verdict: REVISE
Reason: The traces support a link to the retries but not that nothing else contributed.

[Other causes not excluded]: The traces cover one day, so a slow dependency on other days is not ruled out. Narrowing the conclusion to 12 October would answer this.
  _> <Why the spike is the retries>
```

## Standalone Files

A standalone `.argdown` file may open with a title between `===` lines, then the main claim, then the arguments. Check it with the installed CLI (`argdown json --logParserErrors --throwExceptions <file>.argdown <outdir>`) and confirm in the emitted JSON that every argument reaches the main claim. If `argdown` is missing or the check fails, stop and report the error; do not install it in the session.

Two things the parser needs: escape a literal underscore in a sentence as `\_`, and keep bare `[` `]` `<` `>` out of sentences.
