---
name: qualitative-review
description: Judge whether finished output -- writing, reports, PDFs, dashboards, diagrams, slides, tools, or workflows -- genuinely serves its reader or user and fulfils its design intent. Use for qualitative review of any rendered or user-facing deliverable. Never checks facts, runs tests, rules on axioms, or judges strategy.
---

# Qualitative Review

A qualitative review answers one question: is this work genuinely good for the person who will read or use it, and does it fulfil its design intent? It covers any kind of output -- writing, reports, PDFs, dashboards, diagrams, slides, tools, and workflows. It never checks facts, runs tests, rules on axioms, or judges strategy.

Confirm exactly what is under review before starting. Ask rather than guess.

## 1. Meet the actual output

Inspect the deliverable as its reader or user meets it: the compiled PDF, rendered markdown, live UI screenshot, chart, slide deck, or interactive tool.

- Never read source code or raw markup instead of the output.
- Never simulate a review or extrapolate from how the source looks.
- Never certify a view you did not inspect directly.

## 2. Judge experience and design intent

Identify who meets the work, their context, and the design intent it must fulfil. Apply any standard the user set; otherwise judge against what is reasonable for that reader, medium, and purpose.

- **Scale depth to stakes.** Run a brisk clarity and scannability check for internal working notes. Bring uncompromising scrutiny to experience, hierarchy, tone, and cognitive ease for public or high-stakes work.
- **Make direct human judgments, never numeric scores.** Do not invent rubrics, numeric scores, checklists, quotas, or deterministic proxies -- quantified standards do not work for qualitative judgment. Judge directly and back every finding with concrete quoted observations and plain reasons.
- **Separate material defects from taste.** Fault structural, tonal, visual, or usability failures that hurt the reader or betray design intent. Do not remand phrasing preferences or reasonable authorial choices.

## 3. Fix or report

If you have write permission and no conflicting restriction, apply and commit clear, unambiguous fixes directly (`fix(review): <description>`) and itemize what you changed rather than bouncing them back. Otherwise, state only what is wrong, quoting what you observed and why it matters.

## 4. Verdict

Return concrete quoted observations and one verdict:

- **PASS**: genuinely good for its user and fulfils its design intent.
- **REVISE**: material defects in experience, structure, tone, or presentation (never mere phrasing preferences).
- **FAIL**: fails its purpose, overwhelms or misleads the user, or applies the wrong standard.
