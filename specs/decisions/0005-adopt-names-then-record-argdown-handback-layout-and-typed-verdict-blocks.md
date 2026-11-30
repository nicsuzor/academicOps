---
status: "accepted"
date: 2026-11-30
decision-makers: ["user"]
---

# Adopt Names-Then-Record Argdown Handback Layout and Typed Verdict Blocks

## Context and Problem Statement

[ADR-0003](0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md) made every inter-agent handback human-readable Argdown prose, read by the user as well as by checking agents. In use the layout was too dense to scan: each numbered premise carried its full claim and its citations inline, conclusions were restated, and the text was Argdown in name only, so it could not be parsed or drawn as a map. Verdict reasons were free prose with a "Relayable checked conclusions" part, so nobody could read off which claims were accepted, hedged or rejected. Which layout lets a reader scan an argument, skip citations once they are trusted, audit exactly which claims were made and what happened to each, and still be real Argdown?

Decision drivers: the most abstract conclusion the agent stands behind sits at the very top; Argdown's own structure is preferred over home-made devices; evidence stays close to its claim without cluttering the argument; the handback and the verdict have different authors and are different documents (the hearsay rule); every example parses and draws with `@argdown/cli` 2.0.0.

## Considered Options

Handback layout:

- Full claims with inline citations inside each block (the previous layout)
- The rule on the same line as each claim
- The conclusion restated after every claim
- Claims in full inside the block, each with its evidence on the next line
- Footnote-style evidence markers, with the evidence listed at the foot of the block
- A separate evidence list whose entries point at claims with support arrows
- Names then record: the block shows claim names, the rule and the conclusion's name, and the record under it gives each claim in full with named evidence indented beneath

Verdict format:

- Free-prose reasons with a "Relayable checked conclusions" part (the previous format)
- One unified block in which the checker rewrites the handback and marks its amendments
- A short separate block of typed objections plus a list of accepted claims, stored on the handback it judges

## Decision Outcome

Chosen options: "Names then record" for every handback, from worker to final, and "A short separate block of typed objections", because together they read as a short argument first and an auditable record second, and remain parseable Argdown. Strong runner-up, kept for future experimentation: "Claims in full inside the block, each with its evidence on the next line", which keeps claim and evidence together at the cost of a denser block.

1. **Conclusion first:** `Ask:`, then the main conclusion as a named statement, then the roll-up indented under it, stating each block's conclusion once in full (`<+ [Name]: text`).
2. **Blocks carry names only:** a `#` heading, the argument (`<Name>`), numbered claim names, the rule on a line of its own (`-- rule --`), and the conclusion by name.
3. **The record sits under its block:** each claim in full, with each piece of named evidence indented under the claim it supports (`+ [Name]: text`) and reusable by name.
4. **A node asserts something:** a claim, another agent's or person's statement, or a quoted rule or value gets a line. A bare location (file and lines, a command) only says where the agent looked, so it rides inside the claim sentence (`(@[file]:10-20)`), which parses as a mention and creates no node. This is the agents' reading of the hearsay rule; the user expressed no firm view.
5. **Verdict:** `Verdict: PASS|AMENDED|REVISE|FAIL`, then each objection as a named statement with its fix, pointing at a claim (`-> [Claim]`) or at the step from premises to conclusion (`_> <Argument>`) and tagged `#defeats` where its target falls or `#weakens` where it stands as hedged, with the accepted wording; then every other claim by name with `#accepted`. It repeats none of the handback's text, carries nothing from upstream, and has no relayable-conclusions part: the checker's own upstream handback is the relayable wording and carries outcomes, never the review history.

Why the others lost: rules sharing a line with claims and a conclusion after every claim were ruled out by the user as too dense and too repetitive; inline citations bury the claims a scanning reader wants; footnote markers link to their footnotes by convention only and drift far from the claim; a separate evidence list turns every location into a node and the map into a sprawl; a unified rewritten block has the checker rewriting the sender's first-hand testimony, so authorship of each claim is lost.

Canonical grammar and worked examples: [`argdown-toulmin`](../../plugins/ida/skills/argdown-toulmin/SKILL.md); hearsay rule and review: [`premise-check`](../../plugins/ida/skills/premise-check/SKILL.md) and its [`critique-guide`](../../plugins/ida/skills/premise-check/references/critique-guide.md); contract: [evidence-contract.md](../enforcement/evidence-contract.md).

### Consequences

- Good, because a reader gets the conclusion, then each block as a few names and one rule, and reads claims or evidence only where they choose to.
- Good, because the same text draws as an argument map: sections as groups, named evidence under its claims, objections as attack arrows on claims and undercut arrows on arguments.
- Good, because a verdict accounts for every claim by name, so a skipped claim never looks the same as an accepted one.
- Bad, because a claim's name appears twice (in its block and in its record) and names must stay unique and descriptive.
- Bad, because the parser needs a blank line between consecutive top-level statements, including consecutive `[Name] #accepted` lines, and relation lines must stay indented under their statement.
- Bad, because documentation examples must sit in `argdown` code fences: the Markdown formatter rewrites `markdown` fences, stripping relation indents and turning `+` (support) into `-` (attack).
- Bad, because `#accepted`, `#defeats` and `#weakens` are our own labels (Argdown tags only colour map nodes; the `->` and `_>` relations carry the meaning), and the `Verdict:` line is plain text that a map does not draw.
- Untested: whether typed objections draw better fixes from agents than untyped ones.
- Out of scope: prose characters that break the parser, and pinning the parser version. (Bringing the standalone map grammar onto this layout was resolved by the 2026-11-30 amendment below.)

## Amendment (2026-11-30): unify Argdown grammar in `argdown-toulmin`

Having two separate Argdown dialects -- `argdown-toulmin` for standalone `.argdown` files and a second layout and template in `premise-check` for handbacks -- forced writers and readers to learn two house styles that disagreed on opening, section titles, claim names, evidence form, rule lines, block linking, fault names, and parser rules.

**Decision:** Define the single Argdown grammar once in [`argdown-toulmin`](../../plugins/ida/skills/argdown-toulmin/SKILL.md) using names-then-record layout (`+ [Evidence]` lines at every level), and retire the separate handback dialect and template in [`premise-check`](../../plugins/ida/skills/premise-check/SKILL.md). `premise-check` keeps only the hearsay rule, administrative-law review, and verdict recording, pointing to `argdown-toulmin` for how to write. A handback is the same grammar at `shallow` depth (omitting `===` frontmatter, `{metadata}`, and mechanical CLI checks, and leading with `Ask:` + `[Main conclusion]` + `<+` roll-up, or a single named claim for routine actions).

**Settlement of prior disagreements:**

- **Unified in `argdown-toulmin`**: names-then-record blocks with `+ [Evidence]` lines at every level; `<+` roll-up under `[Main conclusion]` alongside `+>` and conclusion-title reuse; `#` headings and `<Argument>` titles; `->`, `_>`, `><` relations (including typed verdict blocks).
- **Scaled by depth (`shallow` handbacks vs standalone `.argdown`)**: `Ask:` + `[Main conclusion]` (handbacks) vs `===` frontmatter with `granularity` and `model: mode: strict` (standalone); inline locators `(@[file]:10-20)` and plain-prose `-- ... --` bars (handbacks) vs `{basis, pointer, source, reason}` metadata, `-- Name: ... {uses, basis, pointer} --`, and `@argdown/cli` validation (standalone, per ADR-0003).
- **Kept distinct by role**: the 7 standalone diagnostic tags (`#missing`, `#needs-evidence`, `#scope-drift`, `#method-gap`, `#unanswered`, `#conflict`, `#format`) mark nodes in `.argdown` maps; `argument-audit`'s 5 checks are the audit procedure that emits those tagged nodes; `premise-check`'s 15 defect classes cover inter-agent hearsay/procedural defects alongside inferential ones; `#accepted`, `#defeats`, and `#weakens` mark verdict blocks.

- Good, because one grammar serves standalone maps, audits, extractions, and inter-agent handbacks without conflicting house styles.
- Good, because `premise-check` carries only the hearsay rule and judicial review.
- Bad, because standalone `.argdown` authors must follow names-then-record separation between the `(1)` block and the `[Title]: text {metadata}` record beneath it.
