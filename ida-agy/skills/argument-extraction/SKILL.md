---
name: argument-extraction
description: Extract and reconstruct the argument a text or draft makes -- main conclusion, chained premises, and the rules that license each step -- as parsed plain Argdown, or extract a four-part descriptive structural map (Aims, Methodology, Analytical theory, Contribution) without evaluation. Use for "extract the argument", "map the argument", "reconstruct the reasoning", "argdown this", "structural map". Not for evaluating arguments, readable gap maps, or agent handback reports.
---

# Argument Extraction

Reconstruct what a text argues, keeping the author's framing and making each step explicit, without adding your own view. Use Argdown reconstruction for reasoning chains or descriptive map mode for summarizing an academic work's structure.

## Argdown Reconstruction

Write it in top-down plain Argdown using the plain-Argdown notation skill (conclusion on line 1, `<+ <Rule name>: sentence.` where a rule is stated, direct `<+ [Premise]: sentence.` where facts support a claim without a general rule, named claims throughout, and inline `<_` / `<-` relations).

1. **Decide how far down to go.** Choose a depth that fits the text and what the reader wants it for: chapter claims for a whole thesis, individual findings for a paper, single inferences for a disputed passage. Say what depth you chose.
2. **Fix the main conclusion.** Write one named claim at the top of `# Summary` for what the text exists to establish.
3. **Reconstruct each line of support.** Under each claim, add `<+ <Rule name>: sentence.` with linked premises indented under that rule, or separate `<Rule>` siblings for independent convergent proofs. Use direct `<+ [Premise]: sentence.` when the text gives facts without stating a general rule. Reuse a sub-conclusion by title only where multiple branches rely on it, and expand its multi-premise sub-tree once under `# Detail`. Attach objections and caveats the author raises inline (`<-` or `<_`), and attach the author's replies under those objections (`<-`). Leave out branches the text sets aside, and list them at the end.
4. **Supply what is unstated.** Where the author moves between steps without a premise or rule the step needs, add it and say in the sentence that it is your addition and not the author's.
5. **Keep it traceable.** Inline concise primary locators (page, section, or short quote) directly in `# Summary` claim sentences, reserving `# Detail` for multi-premise sub-arguments.
6. **Check it parses.** Run `argdown json --logParserErrors --throwExceptions` as defined by the plain-Argdown notation skill (walking `relations[]` to confirm every claim and rule reaches the main claim) and deliver only output that passes.

## Descriptive Map Mode

Use when reading or summarizing another author's academic work descriptively rather than evaluating it.

Single-pass descriptive map (no evaluation, critique, or rewriting) with four sections of up to four bullets each, quoting key clauses verbatim (write `Not stated` if absent; search abstracts and introductions too):

1. **Aims**: object of study and core research questions.
2. **Methodology**: empirical design, data sources, analytical methods, and stated scope boundaries.
3. **Analytical theory**: conceptual framework, lens, and referenced traditions.
4. **Contribution**: claimed delta against existing literature (empirical, methodological, theoretical).
