---
name: argdown-toulmin
description: Write arguments in top-down plain Argdown -- named prose claims, licensing `<Rule>` steps, linked vs convergent premises, inline caveats, and detached objections. Use for standalone .argdown documents, handbacks between agents, and verdicts on another agent's argument.
---

# Writing Arguments in Argdown

Write an argument so a person reads it as prose and a parser builds its graph. Use standard Argdown prose sentences with no `{...}` metadata blocks: put each claim's source, qualifier, and open limits in the sentence itself. Replies to the user and PR or issue text stay Markdown.

## Structure

Lead with the conclusion on line 1, then indent its support beneath it. Name every claim in multi-claim trees (`[Name]: sentence.`) so `# Detail` and later checks have stable targets.

```argdown
# Summary

[Spike is the retries]: The 12 October latency spike in service A comes from 429 retry storms rather than general slowness, limited to 12 October until other days are checked (trace-12oct.log:14-40).
  <+ <Concurrency vs quota>: Raising worker concurrency fourfold against an unchanged quota produces retry storms whenever upstream throttles.
    <+ [Slow spans hit 429]: Every span slower than 1,500 ms in the 12 October traces returned HTTP 429 (trace-12oct.log:14-29).
    <+ [Concurrency raised]: The deploy raised worker concurrency from 4 to 16 (worker/pool.py:34-48).
    <_ [Other days unchecked]: Traces from other days were not inspected, leaving slowness outside 12 October open.
  <+ [Pool timeout lowered]: Deploy logs show the retry timeout dropped from 5s to 1s (deploy-12oct.txt:8).
    <- [Timeout unisolated]: No isolated run tested the timeout change alone.
  <+ [Retries exhausted budget]

# Detail

[Retries exhausted budget]: Worker retries consumed the per-minute request budget before foreground calls completed (metrics-12oct.csv:12).
  <+ <Retry amplification>: Retrying failed calls synchronously multiplies request volume against the same quota.
    <+ [Slow spans hit 429]
    <+ [Quota unchanged]: The gateway rate limit stayed at 600 req/min across the deploy (gateway.yaml:9).
```

- **Rule steps (`<+ <Rule name>: sentence.`)**: State the licensing rule or burden on the line under the conclusion. Linked premises that work together sit as siblings under one `<Rule>`; independent convergent proofs sit as separate `<Rule>` siblings under the claim.
- **Direct support (`<+ [Premise]: sentence.`)**: When an author cites facts without stating a general rule, attach `<+ [Premise]` and any `<- [Skipped check]` directly under `[Claim]`, reserving `<_` strictly for `<Rule>` nodes (Argdown 3.0 / RFC 0001 compatibility). Keep unstated rules out during restatement rather than synthesizing them.
- **Chaining & shared lemmas**: Reuse a sub-conclusion by title only (`<+ [Retries exhausted budget]`) under each branch that relies on it, and expand its sub-tree once under `# Detail`.
- **Locators & `# Detail`**: Put concise primary locators inline in `# Summary` claim sentences. Reserve `# Detail` strictly for multi-premise sub-arguments rather than 1-to-1 locator wrapper nodes.
- **Shared attribution & splits**: A section heading or root claim naming a shared relay source covers indented claims beneath it without repeating that source on every line; state per-claim source differences explicitly. Split compound source-and-caveat statements into `<+ [Source]: ...` and `<_ [Caveat]: ...` (under `<Rule>`) or `<- [Caveat]: ...` (under bare `[Claim]`).

## Relations by Role

- **Incoming (authoring, handbacks, and restatement)**: Indent `<+` (supported by), `<-` (attacked by, or caveat under bare `[Claim]`), and `<_` (undercut by, strictly under `<+ <Rule>`) beneath the claim or rule they qualify.
- **Detached (appended audits, verdicts, and check findings)**: Write each objection as a standalone named claim aimed at its target: `  _> <Target>` (undercuts a rule step), `  -> [Target]` (attacks a claim), or `  >< [Target]` (contradicts a claim).

Author-stated skipped checks, unopened sources, and staleness caveats attached via `<_` or `<-` under a claim whose qualifier already narrows the conclusion to match them document the proof ceiling; they stand as honest admissions and draw an objection only if the headline still claims more than survives them.

## Handbacks & Verdicts

For an Argdown handback, open with `Ask:` and `Acceptance:` (when given), then the main claim with indented support at the depth the reader needs. Write routine completed steps or single lookups as one-line claims with their source in the sentence.

For a verdict on another argument, open with `Verdict: PASS`, `REVISE`, or `FAIL` and a `Reason:` sentence, followed by detached objections:

```argdown
Verdict: REVISE
Reason: The traces link the 12 October spike to retries, but the rule overreaches if applied beyond 12 October.

[Scope wider than traces]: Other days were not inspected, so the rule does not cover spikes outside 12 October. Narrowing the rule to 12 October answers this.
  _> <Concurrency vs quota>
```

## Standalone Files & Verification

A standalone `.argdown` file may open with title/frontmatter between `===` lines, followed by `# Summary` and `# Detail` sections (with no `argdown.config.json`). Escape literal underscores in sentences as `\_`, and keep bare `[` `]` `<` `>` out of sentences.

Verify with `argdown json --logParserErrors --throwExceptions <file>.argdown <outdir>` and walk the emitted JSON `relations[]` (`from` → `to` across `support`, `attack`, `undercut`) to confirm every claim and rule reaches the main claim. If `argdown` is missing or compilation fails, stop and report the error.
