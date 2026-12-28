---
status: accepted
date: 2026-12-26
decision-makers: framework maintainers
---

# Include Source Citations Below the Fold in Ida's Replies

## Context and Problem Statement

On 2026-12-24, the owner directed that Ida's answers include source citations below the fold so the user does not need a follow-up turn to ask which file or record backs an answer (the other half of that 2026-12-24 request -- face Ida answering some questions directly -- was superseded on 2026-12-25 by [ADR 0017](0017-two-ida-receipt-checking-chain.md)'s rule that every user reply passes through two Idas). Prior to this decision, `plugins/ida/skills/rewrite/SKILL.md` preserved citations without saying where to place them and ended non-fold CLI replies without a trailing divider `"when nothing actionable sits below the fold"`, while `plugins/ida/agents/ida.md` routed evidence to **Argument**, which face Ida omits on non-fold channels. Where should the citations-below-the-fold rule live, and how should it present sources across collapsible-fold and non-fold channels while keeping the summary above the fold short?

### Goal, Principles, and Classification

- **Goal**: Ensure every reply to the user that rests on identifiable sources lists those sources concisely below the fold on both collapsible-fold and non-fold channels, from a single canonical rule in `plugins/ida/skills/rewrite/SKILL.md`.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `Single source of truth`, `Proportion`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- updates what `ida:rewrite` and the separate summary check hold user-facing replies to, using positive instructions with clarifying bounds ([ADR 0015](0015-reference-instructions-by-function.md)), zero hooks, zero code, zero edits to `plugins/crew/rules/`, and zero edits to out-of-scope `plugins/ida-telegram/` (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves citations inside withheld **Argument** on non-fold CLI channels and unrequired on collapsible-fold channels.
- **Option 2: Cut `"evidence"` routing from `ida.md` without specifying citation placement** -- Clutters the short summary above the fold or risks rejection as an unrequested multi-section dump below `---`.
- **Option 3: Put citations below the fold on collapsible-fold channels only, or inline in the short summary on non-fold channels** -- Collapsible-only leaves terminal users asking for sources; inline paths and URLs clutter the short summary contrary to the owner's below-the-fold instruction.
- **Option 4: Duplicate the citations rule across both `rewrite/SKILL.md` and multiple places in `ida.md`** -- Breaches `single-source-of-truth` and `proportionate` because face Ida and the summary checker already reload `ida:rewrite` fresh on every round (`ida.md`, `summary-checker.md`).
- **Option 5: State the citations-below-the-fold rule once in `plugins/ida/skills/rewrite/SKILL.md` Register 1, with `ida.md` and the summary checker delegating authoring and evaluation directly to the freshly loaded skill (chosen)** -- Reaches face Ida drafting, separate summary-check evaluation, and standalone `/rewrite` callers from the single canonical reply-style file with zero cross-file drift.

## Decision Outcome

Chosen option: **Option 5**.

### Citations-Below-the-Fold Contract (`plugins/ida/skills/rewrite/SKILL.md`)

Under `## Register 1: the user` (`Shape`), `plugins/ida/skills/rewrite/SKILL.md` is the sole home of the rule (paired with `Fold the rest` ending non-fold replies cleanly `"when no source citations and nothing actionable sit below the fold"`):

```markdown
- **Citations below the fold**: When a reply to the user rests on identifiable sources, end it with a short list of them below the fold.
  - List only the sources the answer relies on, without commentary or checked queries. Make each exact enough to open: the file path and line of a rule or passage, a record's plain name and ID, an issue, a pull request, a commit or a URL.
  - Put the list in a collapsed section on collapsible-fold channels, or in plain Markdown under a `---` divider on non-fold channels, following **Fold the rest** for spacing and layout.
  - A reply that rests on no such source ends without a list. An independent review verdict relayed verbatim needs no list, and none is added to it.
```

`plugins/ida/agents/ida.md` loads `ida:rewrite` fresh whenever face Ida authors or revises a **Summary** from her twin's checked **Argument**, and the separate summary check (`ida-telegram:telegram-ida` on Telegram or `ida:summary-checker` on console surfaces) evaluates **Summary** against `ida:rewrite` and **Argument** so every listed citation must be backed in **Argument** ([ADR 0017](0017-two-ida-receipt-checking-chain.md)). Explicit user format or length limits (`rewrite/SKILL.md` `Bottom line first`) still override fold layout across the whole reply.

### Delivery, Leakage, and Placement

- **Audience**: Face Ida, the summary checker (`summary-checker` / `telegram-ida`), and standalone `/rewrite` callers when formatting or checking a reply to the user across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery**: `plugins/ida/skills/rewrite/SKILL.md` and `plugins/ida/agents/{ida,summary-checker}.md` build into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`read`: `build/build.py`, `build/marketplace.toml`); loaded fresh via tool on every face Ida summary draft and summary check or direct `/rewrite` call (`read` in `ida.md` and `summary-checker.md`, including `read_file` in `{ida,summary-checker}.agy.yaml`; live runtime compliance `inferred`).
- **Leakage**: Outside-reader drafts (`for <audience>` / `as me`) use Register 2 and receive no internal path or ID list because the bullet sits under Register 1 and specifies `"a reply to the user"`; verbatim independent review verdicts and sourceless replies are explicitly exempted; non-`ida` sessions load neither file.
- **Placement**: `plugins/ida/skills/rewrite/SKILL.md` is the single canonical home for how Ida talks (`plugins/ida/README.md`). Placing the rule in `cite-sources` or `plugins/crew/CORE.md` would miss subagents or leak into non-user-facing sessions, and duplicating conflict-carve-out clauses in `ida.md` became unnecessary once [ADR 0017](0017-two-ida-receipt-checking-chain.md)'s reply-style clean-up removed `ida.md`'s inline style/dump checklists in favour of pointing straight to `ida:rewrite`.

### Consequences

- Good, because users see exact backing files, rules, or records below the fold on both collapsible-fold and terminal channels without cluttering the short summary or asking follow-up questions, maintained in one file.
- Bad, because source-backed replies on non-fold CLI channels gain a `---` divider and a short trailing list, distinguishing relied-on sources from query dumps remains an agent judgment, and enforcement depends on face Ida and the summary checker loading `ida:rewrite` fresh each round.
- **What would show this decision wrong**: Source-backed replies still reaching the user without citations below the fold, citation lists ballooning into query dumps or being rejected as dumps, citation lists leaking into Register 2 outside-reader drafts or verbatim review verdicts, or sourceless replies ending with an empty fold or stray divider.

## History

- **2026-12-26 (initial build)**: Proposed (`121ae48f3`), narrowed to state the rule once in `rewrite/SKILL.md` Register 1 (protecting Register 2 outside-reader drafts and verbatim review verdicts) with two short conflict-removing clauses in `ida.md` (`16206d659`).
- **2026-12-26 (single-home reply-style clean-up)**: When [ADR 0017](0017-two-ida-receipt-checking-chain.md)'s owner-directed reply-style clean-up (`c71d0af7d`) removed duplicated style and dump lists from `plugins/ida/agents/ida.md`, the two conflict-removing clauses in `ida.md` were removed as well, leaving `plugins/ida/skills/rewrite/SKILL.md` as the sole home of the rule.
- **2026-12-28**: Aligned authoring and evaluation roles with [ADR 0017](0017-two-ida-receipt-checking-chain.md) (face Ida drafts **Summary** from **Argument**; `telegram-ida` or `summary-checker` evaluates **Summary**).
