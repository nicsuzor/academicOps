---
name: argument-extraction
description: Extract and reconstruct the argument a text or draft makes -- main conclusion, chained premises, and the rules that license each step -- and write it as plain Argdown that parses. Use for "extract the argument", "map the argument", "reconstruct the reasoning", "argdown this". Not for evaluating arguments, readable gap maps, or agent handback reports.
---

# Argument Extraction

Reconstruct what a text argues, keeping the author's framing and making each step explicit, without adding your own view. Write it in plain Argdown as the `argdown-toulmin` skill describes.

## Procedure

1. **Decide how far down to go.** Choose a depth that fits the text and what the reader wants it for: chapter claims for a whole thesis, individual findings for a paper, single inferences for a disputed passage. Say what depth you chose.
2. **Fix the main conclusion.** Write one named claim for what the text exists to establish.
3. **Reconstruct each line of support.** For each line of reasoning, pair what the premises establish with the rule that licenses the step. Reuse a conclusion's name where it serves as a premise higher up. Write the objections the author raises as attacks on a claim or undercuts on an argument, and the author's replies as attacks on those objections. Leave out branches the text sets aside, and list them at the end.
4. **Supply what is unstated.** Where the author moves between steps without a premise or rule the step needs, add it and say in the sentence that it is your addition and not the author's.
5. **Keep it traceable.** Each claim the author states says where in the text it is, with a page, section or short quote in the sentence.
6. **Check it parses.** Run the Argdown CLI check from the `argdown-toulmin` skill and deliver only output that passes.
