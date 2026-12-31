---
name: argument-extraction
description: Extract and reconstruct the argument a text or draft makes -- main conclusion, chained premises, and the rules that license each step -- as parsed plain Argdown, or extract a four-part descriptive structural map (Aims, Methodology, Analytical theory, Contribution) without evaluation. Use for "extract the argument", "map the argument", "reconstruct the reasoning", "argdown this", "structural map". Not for evaluating arguments, readable gap maps, or agent handback reports.
---

# Argument Extraction

Reconstruct what a text argues, keeping the author's framing and making each step explicit, without adding your own view. Use Argdown reconstruction for reasoning chains or descriptive map mode for summarizing an academic work's structure.

## Argdown Reconstruction

Write it in plain Argdown using the plain-Argdown notation skill (named prose claims, premises joined by the rule that licenses each step, and indented relations).

1. **Decide how far down to go.** Choose a depth that fits the text and what the reader wants it for: chapter claims for a whole thesis, individual findings for a paper, single inferences for a disputed passage. Say what depth you chose.
2. **Fix the main conclusion.** Write one named claim for what the text exists to establish.
3. **Reconstruct each line of support.** For each line of reasoning, pair what the premises establish with the rule that licenses the step. Reuse a conclusion's name where it serves as a premise higher up. Write the objections the author raises as attacks on a claim or undercuts on an argument, and the author's replies as attacks on those objections. Leave out branches the text sets aside, and list them at the end.
4. **Supply what is unstated.** Where the author moves between steps without a premise or rule the step needs, add it and say in the sentence that it is your addition and not the author's.
5. **Keep it traceable.** Each claim the author states says where in the text it is, with a page, section or short quote in the sentence.
6. **Check it parses.** Run the Argdown parser CLI check defined by the plain-Argdown notation skill (confirming the document parses and every argument reaches the main claim) and deliver only output that passes.

## Descriptive Map Mode

Use when reading or summarizing another author's academic work descriptively rather than evaluating it.

Single-pass descriptive map (no evaluation, critique, or rewriting) with four sections of up to four bullets each, quoting key clauses verbatim (write `Not stated` if absent; search abstracts and introductions too):

1. **Aims**: object of study and core research questions.
2. **Methodology**: empirical design, data sources, analytical methods, and stated scope boundaries.
3. **Analytical theory**: conceptual framework, lens, and referenced traditions.
4. **Contribution**: claimed delta against existing literature (empirical, methodological, theoretical).
