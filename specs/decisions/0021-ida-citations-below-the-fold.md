---
status: accepted
date: 2026-12-26
decision-makers: framework maintainers
---

# Include Source Citations Below the Fold in Ida's Replies

**Implementation status**: **Accepted and built**. The first version (`121ae48f3`) was returned `REVISE` by the independent [`FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 6 review (PR #3962 `#issuecomment-8078479956`); the revision (`16206d659`) answered its four required changes (see [Answers to the Step 6 Review](#answers-to-the-step-6-review)) and passed re-review (`#issuecomment-8078605575`). After the 2026-12-26 reply-style clean-up removed the conflicting dumps/evidence restatements from `plugins/ida/agents/ida.md`, the citations-below-the-fold rule now lives solely in `plugins/ida/skills/rewrite/SKILL.md:33-36` with no conflict-removing clause needed in `ida.md` (`ida.md:64` delegates presentation judging directly to freshly loaded `ida:rewrite`, and `ida.md:127-128` delegates authoring and channel layout directly to it). It awaits the step 10 review and a live check. Merging PR #3962 into `dev` is reserved to the owner.

## Context and Problem Statement

On 2026-12-24 the owner directed that answers come with citations below the fold, so that the user does not have to ask a follow-up question such as which file states a rule. The same request also asked that face Ida answer some questions herself. The owner's 2026-12-25 decision, quoted in [ADR 0017](0017-two-ida-receipt-checking-chain.md), superseded that half: every message relayed to the user goes through more than one Ida. This record covers the citations half only.

As a class, a reply that rests on sources can reach the user without them. The instructions at `4f32e8ae9` cause this:

- **`plugins/ida/agents/ida.md:108`** tells the twin to leave `"evidence"` in **Argument**. On collapsible-fold channels such as Telegram, it folds that detail at the end of **Summary**. On non-fold text/CLI channels, it stays in **Argument**.
- **`plugins/ida/agents/ida.md:60`** has face Ida relay **Summary** without `"the unrequested **Argument** on non-fold channels"`. Citations left there never reach the user.
- **`plugins/ida/agents/ida.md:56,58`** have face Ida reject `"checked-query or ID dumps"` and `"multi-section expansions"` below `---` on a non-fold channel. A list of sources could be mistaken for either.
- **`plugins/ida/skills/rewrite/SKILL.md:19`** keeps every citation, but nothing says where it goes. `:32` ends a non-fold reply with no trailing divider `"when nothing actionable sits below the fold"`, which leaves no place for a citations list.

ADR 0017 left the placement of citations open for this decision (`:325`, `:372`). No earlier record or build has tried this rule in `plugins/ida/`.

Where should the citations rule live, and what is the least text that puts a reply's sources below the fold on both kinds of channel?

### Goal, Principles, and Classification

- **Goal**: every reply to the user that rests on identifiable sources lists them below the fold, on collapsible-fold and non-fold channels alike, while the part above the fold stays short.
- **Principles served ([`specs/VISION.md`](../VISION.md))**:
  - `Simple wins` and `Subtract before adding`: one rule in one place, and only the edits elsewhere that remove a conflict with it.
  - `General, never specific`: covers every kind of source and channel, not only questions about rules and files.
  - `Agents judge; mechanisms deliver`: which sources an answer rests on is an agent's judgment, never a parser's.
  - `Authority is what was asked`: covers the live half of the ask and nothing else.
- **Axioms**: `single-source-of-truth` and `proportionate` decide the placement. `cite-sources` requires attribution; this record decides only where attribution appears in Ida's replies, so it does not restate it. No axiom is changed.
- **Classification**: **`rule`**. It changes what face Ida holds a reply to. No axiom file changes, so step 7 does not apply.
- **Authority**: the owner's 2026-12-24 instruction. `plugins/ida-telegram/` is out of scope under the owner's 2026-12-25 ruling.

## Considered Options

- **Option 1: Change nothing.** Citations stay in the withheld **Argument** on non-fold channels, and nothing requires them on collapsible-fold channels. Rejected: it does not carry out the instruction.
- **Option 2: Clarify or cut existing text only.** Cutting `"evidence"` from `ida.md:108` would stop citations being sent to **Argument**, but would not say where they go. They would clutter the short summary or be rejected as a dump below `---`. Rejected.
- **Option 3: Collapsible-fold channels only.** Rejected: terminal users would still have to ask for sources.
- **Option 4: Inline citations on non-fold channels.** Rejected: paths and URLs lengthen and clutter the summary, and the owner asked for them below the fold.
- **Option 5: The full rule in both `rewrite/SKILL.md` and `ida.md`** (chosen in the first version). It wrote the rule in the skill and again in four places in `ida.md`. Rejected: both Idas load the skill fresh every round (`ida.md:49`, `:104`), so the copies add nothing but text that can drift. That breaches `single-source-of-truth` and `proportionate`.
- **Option 6 (chosen): The rule once in `rewrite/SKILL.md`, and in `ida.md` only the edits that remove a conflict with it.**

## Decision Outcome

Choose **Option 6**. [`plugins/ida/README.md:56`](../../plugins/ida/README.md) calls the skill `"the one place for how Ida talks"`. Existing text already does the work the first version's copies in `ida.md` were meant to do:

- **The twin writes the list**: she authors **Summary** to the skill's Register 1 (`ida.md:106`), loaded fresh each round (`:104`).
- **Face Ida rejects a missing list**: she judges **Summary** against the freshly loaded skill (`ida.md:56`) and rejects whatever fails it (`:58`).
- **Sources are real**: she already rejects any source absent from **Argument** (`ida.md:54`).
- **User format and length limits win**: the skill already puts them above any fold layout and folds a needed citation inline (`rewrite/SKILL.md:29`).

### Wording

1. **`plugins/ida/skills/rewrite/SKILL.md`, Register 1, "Shape"**:
   - Add after `:32`:

     ```markdown
     - **Citations below the fold**: When a reply to the user rests on identifiable sources, end it with a short list of them below the fold.
       - List only the sources the answer relies on, without commentary or checked queries. Make each exact enough to open: the file path and line of a rule or passage, a record's plain name and ID, an issue, a pull request, a commit or a URL.
       - Put the list in a collapsed section on collapsible-fold channels, or in plain Markdown under a `---` divider on non-fold channels, following **Fold the rest** for spacing and layout.
       - A reply that rests on no such source ends without a list. An independent review verdict relayed verbatim needs no list, and none is added to it.
     ```

   - In `:32`, change `"when nothing actionable sits below the fold"` to `"when no source citations and nothing actionable sit below the fold"`. The rest of `:32` stays, including where it sends evidence: its `"in the **Argument** or below the fold"` already allows the list.

2. **`plugins/ida/agents/ida.md`**, two edits within existing sentences:
   - In `:108`, change `"evidence, method, and background"` to ``"evidence other than the citations `ida:rewrite` puts below the fold, method, and background"``.
   - In `:56`, change `"no numeric quota and no mechanical check"` to `"no numeric quota and no mechanical check; the skill's citations list is neither a dump nor an expansion"`.

`ida.md:58` stays as it is. It rejects what fails the judgment made at `:56`, so the clarification there carries over, and its exemption for verbatim review verdicts keeps its present scope.

3. **Specs and READMEs**: change only statements the build makes false.
   - [ADR 0017](0017-two-ida-receipt-checking-chain.md)`:101` says evidence stays in **Argument**: add the same exception, pointing here. Correct its references, and those in [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md), to `rewrite/SKILL.md` lines that the new bullet moves, where they describe current text.
   - This record's status and its entry in [`specs/README.md`](../README.md) change to built.
   - [`evidence-contract.md`](../enforcement/evidence-contract.md)`:12,29-30`, [`plugins/ida/README.md`](../../plugins/ida/README.md)`:5,7` and the top-level [`README.md`](../../README.md) stay as they are. They place supporting caveats and query details, and bar multi-section dumps, all of which stays true.

### Enforcement Check ([`enforcement-changes.md`](../../.agents/rules/enforcement-changes.md), Step 4)

- **Trigger**: a reply to the user that rests on identifiable sources.
- **Surface**: one new bullet and one changed condition in `rewrite/SKILL.md`; two clauses in `ida.md`. No hook, code or axiom file.
- **Scope**: how a reply is presented, never the substance of the work.
- **Kind**: instructions, the lightest kind, so no pattern of failures has to be shown. Nothing removed is brought back, and no fallback route is added.
- **[ADR 0015](0015-reference-instructions-by-function.md)**: the wording gives directions; its limits (`"only"`, `"without"`, `"none is added"`) clarify those directions and are not standalone prohibitions. `ida:rewrite` is the plugin's own skill, so there is no cross-plugin or MCP reference.

### Delivery, Leakage, and Placement (Step 5)

- **Enforcement map**: this repository has no separate deployment enforcement map, and no coordinator, thread or owner rule file is changed. A deployment whose own text-layout rule limits what may follow `---` should confirm that it allows a citations list.
- **Audience**: face Ida, her twin, and anyone running `/rewrite`, when the text is a reply to the user.
- **Delivery**: both files ship in the `ida` plugin (`build/marketplace.toml:39-43`), staged by `build/build.py:117` for every client:
  - **Claude Code** (`dist/ida-claude/`) and **Cowork** (`dist/cowork/ida/`), copied from the Claude Code build: `read`.
  - **Antigravity** (`dist/ida-agy/`, packaged to `dist/plugins/ida/`), where `ida.agy.yaml` grants `read_file` so that Ida can load the skill: `read`.
  - **OpenClaw** (`dist/ida-openclaw/`, packaged to `dist/openclaw/ida/`): `read`.
  - **At run time**, `ida.md` loads as the agent definition, and the skill loads by tool on every receipt and revision round (`ida.md:49,104`) or when the user runs `/rewrite`: `inferred` until a live session on the build shows it.
- **Leakage**:
  - **Drafts for outside readers**: **Summary** can carry one (`ida.md:106`), and `/rewrite` can write one. Such a draft follows the skill's Register 2. The new bullet sits under Register 1 and names `"a reply to the user"`, so it puts no list of internal paths or record IDs into a letter or email. The `ida.md:108` clause only points to what the skill puts below the fold, so it adds none either.
  - **Verbatim review verdicts**: reached through **Summary**, and exempted in the bullet itself.
  - **Standalone `/rewrite` for the user**: within the audience. `rewrite/SKILL.md:19` adds no source the text lacks, so text without sources gets no list.
  - **Telegram**: the list goes inside the collapsed section that `plugins/ida-telegram/instructions/instructions.md:6` already requires for detail. That plugin is unchanged.
  - **Sessions without the `ida` plugin**: none. Neither file loads there.
- **Placement**: the skill reaches both Idas and `/rewrite` callers on every client. The other places lose:
  - _The skill alone_: `ida.md:108` would still send citations to **Argument**, and `ida.md:56` could be read as rejecting the list.
  - _`ida.md` alone_: misses `/rewrite` callers and conflicts with `rewrite/SKILL.md:32`.
  - _`cite-sources` or `plugins/crew/CORE.md`_: would reach sessions that never reply to the user. The axiom is also reserved to the owner, and `CORE.md` does not reach the twin.
  - _`plugins/ida-telegram/`_: out of scope, and misses every other channel.

### Consequences

- **Good**: the user sees which file, rule or record backs an answer without asking, on both kinds of channel.
- **Good**: the rule has one home, so a later change to it is one edit.
- **Bad**: replies on non-fold channels that rest on sources gain a divider and a few visible lines.
- **Bad**: telling an answer's sources from a query dump is a judgment, and a wrong call costs a round of revision.
- **Bad**: the requirement reaches face Ida only through the skill. If she judges a **Summary** without following the skill, a missing list passes.
- **What would show it wrong**, in real sessions:
  - Replies that rest on sources still arrive without them. If face Ida had the skill loaded and passed them, the single placement is not enough, and a line in `ida.md` is then justified.
  - Lists grow into query dumps or commentary, or face Ida rejects sound lists as dumps.
  - A list appears in an outside-reader draft, is added to a verbatim verdict, or breaks a length limit the user set.
  - Replies with no sources end in an empty fold or a stray divider.

## Answers to the Step 6 Review

All four required changes are accepted; none is disputed.

1. **Repeated rule, missing option**: Option 6 is added and chosen. The four restatements in `ida.md` are dropped, leaving one clause each at `:56` and `:108`. `:58` needs no edit. The spec and README updates are cut to statements the build makes false.
2. **Verbatim verdicts**: the skill's bullet exempts them in its own words. The new rejection clauses are gone, and the `ida.md:58` exemption is untouched.
3. **Outside-reader drafts**: the rule is limited to replies to the user, sits under Register 1 only, and the path is recorded under leakage.
4. **Loosened limit**: the condition in `rewrite/SKILL.md:32` keeps `"nothing actionable"` and only adds source citations. The first version's `"extended evidence"` and `"extended detail"` edits are dropped.

The review's non-blocking note on the long bullet is also taken: the bullet is split into sub-bullets.

## History

- **2026-12-26**: Proposed at `121ae48f3`; step 6 review returned `REVISE`. Revised in place to answer it, with no instruction or code change.
- **2026-12-26**: Re-review of `16206d659` returned `PASS`. Built with its two notes for the builder applied: the last sub-bullet drops `"or divider"`, because `rewrite/SKILL.md:32` already governs the divider, and ADR 0012's moved line references are corrected.
- **2026-12-26 (reply-style clean-up)**: The owner-directed reply-style clean-up moved all reply-style wording exclusively into `plugins/ida/skills/rewrite/SKILL.md` and shortened `plugins/ida/agents/ida.md:63-64,127-128` to point straight to the freshly loaded skill. The earlier conflict-removing clauses in `ida.md` (dumps/expansions and `evidence other than citations`) are no longer needed and are removed; citations below the fold lives solely in `plugins/ida/skills/rewrite/SKILL.md:33-36` (with `ida.md:64` judging against the freshly loaded skill and `ida.md:127-128` authoring and laying out with it).
