---
name: argument-audit
description: Audit and stress-test a scholarly, legal, policy, or qualitative argument written out in Argdown -- finding logical gaps, hidden assumptions, overclaiming, method mismatches, and rival explanations the author has not answered. Use for "audit this argument", "check if this argument holds up", "find the gaps in this chapter/thesis", "evaluate argument strength", or "what assumptions are missing". Not for reconstruction alone, readable maps, or agent handback reports.
---

# Argument Audit

Judge whether an argument is made out by testing each step that carries weight. Write the argument and your findings in top-down plain Argdown using the plain-Argdown notation skill (conclusion first, Compact 1-node `<+ <Rule name>: warrant (inline backing).` by default, Expanded 2-node `<+ <Step>` with sibling `<+ [Ground]` and `<+ [Warrant]` when the warrant or its backing carries its own sub-debate, or direct `<+ [Premise]: sentence.` when no rule is stated, with named prose claims). Authored trees carry author-stated caveats inline (`<_` / `<-`); appended audit findings are detached named claims aimed at their target (`  _> <Target>`, `  -> [Target]`, or `  >< [Target]`).

## Procedure

### 1. Agree how far down to go

Ask the person who wants the audit, or work out from their purpose, what they are prepared to take as given: for example cited sources and uncontested definitions for a chapter review, or nothing below the raw observations for a single disputed inference. Say in your report what you took as given. This is their standard, not a fixed one.

### 2. Write the argument out

If the input is prose or a flat list, first write it as a top-down tree leading with each conclusion, then Compact `<+ <Rule name>: warrant (inline backing).` (with linked premises indented beneath it), Expanded `<+ <Step>` (with sibling `<+ [Ground]` and `<+ [Warrant]`, placing `<+ [Backing]` and `<- [Rule challenge]` under `[Warrant]` and `<_ [Exception]` under `<Step>`), or direct `<+ [Premise]: sentence.` when no rule is stated. Author-stated skipped checks, unopened sources, and staleness caveats attached inline via `<_` or `<-` beneath a claim whose qualifier already narrows the conclusion document the proof ceiling; object only if the headline still claims more than survives them.

### 3. Test each step that carries weight

- **Terms and scope.** Compare the nouns, populations and quantifiers in the premises with those in the conclusion. Look for "some" becoming "most", and for a measured proxy (a price, an absence from a catalogue, a count) becoming a substantive claim (exclusion, lost value, harm) with nothing linking them. Add the missing link as a premise that says it is assumed and why it is needed, or recommend narrowing the conclusion.
- **Method.** Where a finding from a particular method supports a substantive claim, ask whether the method can observe what is claimed. Look for categories defined by the outcome they are meant to explain, and for a joint outcome of several actors attributed to one of them. Write the limit as an undercut on the argument.
- **The rule and its backing.** Ask whether the cited literature establishes the rule the step relies on, or was developed for a different domain, population or sector. Write a mismatch as an undercut.
- **Rival explanations.** For each causal or interpretive step, ask what nearest alternative would leave the evidence looking the same: a change in demand rather than cost, substitution rather than exclusion, a gap in the instrument rather than a real absence. Write an unanswered rival as an undercut, and say what analysis or check would rule it out.
- **Diagnosis and remedy.** Across chapters, compare the problem diagnosed with the reform proposed. If one chapter finds that actor X refuses to buy and another proposes changing what actor Y sells, mark the two claims as contradicting (`><`).

An undercut looks like this:

```argdown
[Demand shift not excluded]: A fall in demand would produce the same movement in price and quantity. Holding demand constant across the two periods would rule this out.
  _> <Target argument>
```

### 4. Report

Deliver the argument with your findings attached where they apply, and a short list of the gaps. For each gap recommend the cheapest fix that works: narrow the claim so it matches what the evidence shows, supply the missing rule from existing scholarship, or run a specific check that rules out a rival.

When saving to a knowledge-base note, file it beside the audited artefact.
