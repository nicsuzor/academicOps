---
name: argdown-toulmin
description: The single Chained Toulmin Argdown grammar for all Argdown writing -- standalone `.argdown` documents (`argument-extraction`, `argument-audit`, `argument-map`) and shallower inter-agent handbacks and verdicts (`premise-check`). Defines names-then-record blocks, inference bars, chaining, relations, evidence and `{basis, pointer, source, reason}` metadata, diagnostic tags, granularity, layout, and `@argdown/cli` validation.
---

# Chained Toulmin Argdown

The one grammar for all Argdown writing. Standalone `.argdown` documents (`argument-extraction`, `argument-audit`, `argument-map`) use the full form with `===` frontmatter, `{metadata}`, and `@argdown/cli` validation. Optional Argdown for inter-agent messages, task handbacks, and evaluations (`crew:premise-check`) uses the same grammar at a shallower depth as unfenced prose Argdown blocks (zero format gating) -- omitting `===` frontmatter, `{metadata}`, and mechanical CLI checks, with natural punctuation. Replies to the user and PR/issue outputs stay Markdown.

## Opening and Sections

- **Standalone document**: Open with YAML frontmatter between `===` lines (`title`, `granularity` with `level` and `floor`, `model: mode: strict`; add keys such as `source`, `author`, `date`, or `omitted` as needed). Follow with `# Main Conclusion` (`[Main Claim]: text`), then `# Arguments` (or one `# <Part>` heading per part in document order).
- **Handback (shallow)**: Omit `===` frontmatter. Lead with `Ask: (<ask_id>) <concise restatement of the exact instructions received>`, followed by `Acceptance: <verbatim acceptance criteria>` when available, then `[Main conclusion]: <bottom-line answer with earned qualifier>`. Directly beneath `[Main conclusion]`, indent the roll-up stating each block's conclusion once in full (`<+ [Block conclusion]: <text>`). Group distinct questions under `# <Block Title>` and `<Argument Title>`. When relaying or dispatching after a gate-armed verdict, include the minted `verdict-<8hex>` ID and a concise summary of your epistemic basis and source attribution, logical integrity, internal consistency, and proportionate evidence sufficiency check.
- **Routine-action handback**: A routine action you did yourself (a write, read, run, or stamp) is one named claim on one line naming what it touched: `[Wrote task]: I wrote results to note xyz123.` It needs no `Ask:`, numbered block, warrant, or quoted output.
- **Trivial ask / 1-line lookup**: A 1-line lookup or trivial factual ask needs no `Ask:`, inference bar, or multi-block tree; answer in one named claim with its source inline (`[Config port]: server.ts:12 sets PORT=8026.`).
- **Verdict block**: Open with `Verdict: PASS|AMENDED|REVISE|FAIL`, followed by objections (`-> [Claim]` or `_> <Argument>`) and accepted claims (`[Claim] #accepted`).

## Statements, Arguments, and Names-Then-Record

Write every argument in **names-then-record** layout:

- **Block shows names and the rule**: Introduce each argument with `<Title>: gist` (or `<Title>` in handbacks). Inside the block, list only numbered premise names (`(1) [Title]`), the warrant on its own line (`-- ... --`), and the conclusion name (`(N) [Conclusion]`). Never put a warrant on a claim's line, and never repeat the conclusion after every claim.
- **Record sits directly beneath each block**: Write each claim in full (`[Title]: text`; reuse a title exactly to mean the same statement, since a new title is a new statement). Directly under a claim, indented, write each piece of named asserted evidence it leans on (`+ [Evidence]: text`). A second claim leaning on the same evidence repeats only its name (`+ [Evidence]`).
- **A node asserts something**: A claim, another agent's or person's statement, or a quoted rule or value gets its own line. A bare location (a file and line range, a file path, or a command) only says where you looked, so it rides inside the claim sentence (`(@[file]:10-20)` or `(@[file])`) or in `pointer` and never gets a `+` line of its own.
- **Relevance and layering**: Every premise on an inference is a condition of its warrant. Use one bar per epistemic layer (observation and method to pattern, pattern and mechanism to diagnosis, diagnosis and normative standard to evaluation).
- **Chain, don't widen**: Stack up to 3 bars in one block. Beyond that, start a new argument whose premise `(1)` reuses the upstream conclusion's `[Title]`.
- **Leave a blank line** between consecutive top-level statements and around headings.

## Warrants in the Inference Bar

Write the warrant on its own `-- ... --` line; add no facts in bars.

- **Standalone document**: `-- Name: warrant text. Unless: <defeater>; <status>. {uses: [1, 2], basis: "...", pointer: "..."} --`. Backing goes in the bar's metadata; a warrant needing its own support gets a child argument concluding it.
- **Handback (shallow)**: `-- Plain-prose rule; nearest rival/exception where non-obvious. --` (no `Name:` or `{metadata}` needed; routine or obvious warrants on low-stakes steps need no ceremony). Match conclusion nouns and quantifiers to premises and standard.

## Relations and Verdicts

Write each relation on its own indented line below the statement or argument it starts from:

- `+>` supports a statement.
- `<+` supported by a statement (used under `[Main conclusion]` to roll up block conclusions).
- `->` attacks a statement (a reply to an objection is `->` on the objection).
- `_>` undercuts an argument (attacks the inference, not a premise).
- `><` marks two statements that contradict.

Attach a relation to the argument that concludes or first states the claim, never to one that only borrows it as a premise.

**Optional Argdown verdict blocks** (`crew:premise-check`) use the same relation and tag syntax when Argdown layout is chosen: open with `Verdict: PASS|AMENDED|REVISE|FAIL` and a `Reason:` line saying whether and why the grounds carry the conclusion and serve the ask, optionally followed by each objection as a named statement pointing at a claim (`-> [Claim]`) or step (`_> <Argument>`) and tagged `#defeats` or `#weakens`, and accepted claims as `[Claim] #accepted` separated by blank lines:

```argdown
Verdict: REVISE
Reason: Why the grounds do or do not carry the conclusion and serve the ask.

[Objection name]: What fails on the record. Fix: exact cure or accepted wording. #defeats
  -> [Targeted claim]

[Hedge name]: What the evidence leaves open. Accepted as "hedged wording". #weakens
  _> <Targeted argument>

[Accepted claim 1] #accepted

[Accepted claim 2] #accepted
```

## Evidence and Metadata

- **Standalone document**: Put `{basis, pointer, source, reason}` on `[Main Claim]` (when stated/quoted) and on every leaf premise and warrant (omit on derived intermediate conclusions unless the text states them verbatim):
  - `basis`: `"observed"` (finding, quote, measured value, inspected state), `"method-bounded"` (sampling frame, operational definition, instrument limit), `"exhaustively-searched"` (absence/count with full search boundary), `"attempted-and-failed"` (stated failed attempt), `"theory"` (principle, mechanism, rule, standard), `"reported-by"` (cited secondary source/report), `"stated"` (author's framing, definition, roadmap), `"assumed"` (unstated bridge supplied for validity).
  - `pointer`: locator a reader can open (page/paragraph, section, citation handle, `owner/repo@sha:path:line`, span/node ID, URL, or exact query).
  - `source`: verbatim quote (line breaks joined by single spaces) or exact observed value (`status: MERGED`, `p = 0.004`).
  - `reason`: for `"assumed"` only, the gap the item bridges (no `pointer` or `source`).
  - An assumed inference rule goes in the bar with `basis: "assumed"`; an assumed condition goes in a numbered premise with `basis: "assumed"` and `#missing`.
- **Handback (shallow)**: Omit `{metadata}` blocks. Quote a short deciding value inline when it is part of the claim itself; put a separate asserted statement, quoted rule, or shared evidence on an indented `+ [Evidence]: text` line. Attach inline locators (`(@[file]:10-20)`) and name the source for relayed findings per `crew:premise-check`.

## Tags

Tags go before `{metadata}` (if any):

- **Standalone diagnostic tags**: `#missing` (unstated premise/warrant/bridge), `#needs-evidence` (unsupported load-bearing premise), `#scope-drift` (conclusion wider than premises), `#method-gap` (instrument cannot observe claimed construct), `#unanswered` (unmet objection or rival), `#conflict` (contradiction joined by `><`), `#format` (breaks this standard).
- **Verdict tags**: `#accepted`, `#defeats`, `#weakens`.

## Granularity

`level` sets how deep the document goes; `floor` is one sentence naming what counts as a leaf (which carries its evidence/metadata and gets no sub-argument):

- `macro`: whole work (thesis, part/chapter claims; default floor: chapter-level findings and cited theories).
- `meso` (default): paper, chapter, or section (down to primary findings, method bounds, and warrants; default floor: individual cited sources, summary statistics, uncontested definitions).
- `micro`: one to three load-bearing inferences (down to operational definitions, sampling bounds, warrant backing; default floor: raw observations with verbatim pointers).
- `shallow` (handbacks): `Ask:` (concise restatement of exact instructions received, plus verbatim `Acceptance:` when available), `[Main conclusion]`, and only the grounds for the agent's final answer at the level it stands behind (omitting internal review procedure).

## Worked Examples

### Standalone `.argdown` Document

```argdown
===
title: Work or question, part covered
granularity:
  level: meso
  floor: "One sentence naming what counts as a leaf."
model:
  mode: strict
===

# Main Conclusion

[Main Claim]: The claim the document establishes. {basis: "stated", pointer: "...", source: "..."}
  <+ [Section Claim]: The claim this chain supports.

# Arguments

<Line of Support>: How this chain supports the main claim.

(1) [Finding]
(2) [Bound]
-- Method Warrant: Why the method captures the pattern. Unless: sampling bias or instrument drift; not observed. {uses: [1, 2], basis: "stated", pointer: "..."} --
(3) [Pattern]
(4) [Condition]
-- Mechanism Warrant: The rule that turns the pattern into the claim. Unless: competing mechanism explains the pattern; ruled out by (2). {uses: [3, 4], basis: "theory", pointer: "..."} --
(5) [Section Claim]

[Finding]: What was observed. {basis: "observed", pointer: "...", source: "..."}

[Bound]: The scope of the method or sample. {basis: "method-bounded", pointer: "...", source: "..."}

[Pattern]: The pattern the data establish.

[Condition]: A further condition the next step needs. {basis: "observed", pointer: "...", source: "..."}
```

### Shallow Handback (`crew:premise-check`)

```argdown
Ask: (task-42) Diagnose the p95 latency jump in the notification worker after deploy c81f4a2.
Acceptance: Identify the root cause of the p95 jump from production traces and the deploy diff, citing exact lines.

[429 retries caused p95 spike]: The p95 jump (420 ms to 4,850 ms) is isolated to HTTP 429 retries triggered by raising concurrency (4 to 16) in (@[worker/pool.py]:34-48).
  <+ [Spike isolated to 429 retries]: Raising concurrency without jittered backoff caused synchronized 429 retries under an unchanged 60/min quota.

# Latency Diagnosis

<Latency diagnosis>

(1) [Slow spans hit HTTP 429]
(2) [Concurrency raised in pool diff]
(3) [Service SLA limits concurrency]
-- Quadrupling concurrency without jitter under an unchanged 60/min quota creates retry storms; flat non-429 latency rules out general network degradation. --
(4) [Spike isolated to 429 retries]

[Slow spans hit HTTP 429]: Production traces for 2026-10-12 (n = 1,420, commit c81f4a2) show 100% of spans > 1,500 ms (n = 89) hit HTTP 429 (p95 4,850 ms vs. 420 ms baseline), while non-429 spans held p95 at 210 ms.

[Concurrency raised in pool diff]: git diff 9d0e11b..c81f4a2 changed concurrency from 4 to 16 and replaced jittered backoff with fixed 0.5s sleeps (@[worker/pool.py]:34-48).

[Service SLA limits concurrency]: The service SLA requires jittered backoff and concurrency <= 8 without a token bucket.
  + [Worker SLA policy]: "p95 < 500 ms; jittered backoff on 429; concurrency <= 8 without client token bucket" (@[docs/worker-sla.md]:14).
```

## Parser Compliance (Standalone `.argdown` Files Only)

These mechanical constraints apply strictly to standalone `.argdown` files validated by `@argdown/cli` (`argument-extraction`, `argument-audit`, `argument-map`), never to inter-agent `premise-check` messages:

- Statement text is clear, direct, modern prose; put verbatim original wording in `source`, not in the statement.
- Keep each statement (`[Title]: text #tag {metadata}`) on one line, or put `{metadata}` alone on an indented continuation line (the parser rejects a tag after `{metadata}`).
- Write inference-bar text without commas, because the parser splits bar text on commas into separate rules.
- Escape literal underscores in statement text as `\_`, and keep unescaped `[` `]` `<` `>` out of statement prose (escapes do not apply inside quoted `source` strings).
- Validate standalone files with the installed `argdown` CLI: `argdown json --logParserErrors --throwExceptions <file>.argdown <outdir>`. If `argdown` is not on `PATH`, halt and report that (never install it in the session). On a syntax error, fix it from the parser message and retry at most 3 times; if it still fails, halt and report the error.
- Read the emitted JSON and confirm every argument appears with its premises and reaches the main conclusion, through `<+` / `+>` relations or conclusion-title reuse.
