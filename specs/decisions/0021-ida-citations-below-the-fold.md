---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Include Source Citations Below the Fold in Ida's Replies

## Context and Problem Statement

User-facing answers resting on identifiable files, rules, or records need source citations accessible without a follow-up turn while keeping the executive summary above the fold uncluttered. Placing paths and record IDs inline above the fold clutters the summary, leaving citations solely inside Twin's withheld **Argument** hides them from the user, and hardcoding client-specific `<details>` vs `---` fold syntax inside `plugins/ida/skills/rewrite/SKILL.md` collides with surface-specific formatting rules across GUI, terminal, web, and Telegram surfaces.

### Goal, Principles, and Classification

- **Goal**: Require every user-facing reply resting on identifiable sources to list relied-on primary sources (plus any clean `(hearsay-<8hex>)` receipt handles) concisely below the fold, stated surface-agnostically once in [`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md) (`Register 1: the user`), while delegating how the fold renders to each surface's own formatting rule.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`) and aligns built-in per-client fold wrappers (`plugins/ida-telegram/instructions/instructions.md` on Telegram; `plugins/ida/output-styles/talking-to-the-user.md` on Claude; `plugins/ida/rules/talking-to-the-user.md` on `agy`/OpenClaw; `SURFACE-INIT.md` on pluginless surfaces). Zero hooks, zero code, and zero universal axiom edits.

## Considered Options

- **Option 1: Change nothing** -- Leaves citations withheld inside **Argument** or placed inconsistently across surfaces.
- **Option 2: Inline citations inside the above-the-fold summary** -- Clutters the short executive summary with file paths, URLs, and record IDs.
- **Option 3: Hardcode `<details>` vs `---` client branching inside `rewrite/SKILL.md`** -- Rejected on owner direction (`2027-01-02`) so `rewrite/SKILL.md` stays surface-agnostic and each surface's built-in wrapper owns its fold rendering.
- **Option 4: Duplicate the citations rule across `rewrite/SKILL.md` and `agents/ida.md`** -- Rejected because `rewrite/SKILL.md` (`Register 1`) is already expanded at build time into `talking-to-the-user.md` and loaded by Face Ida.
- **Option 5: State the citations-below-the-fold content rule once in `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`) and pair it with each client's built-in fold wrapper (chosen)** -- Reaches every surface out of the box with zero cross-file duplication and zero client-markup collisions.

## Decision Outcome

Chosen option: **Option 5**.

- **Content rule ([`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md), `Register 1`)**: List relied-on primary sources (`file:line`, glossed record ID, issue/PR/commit, or URL) plus clean `(hearsay-<8hex>)` receipt handles concisely below the fold without checked-query dumps, omitting the below-the-fold section altogether when no citations or supporting notes are needed. Explicit user length limits inline required citations/handles on the same sentence, and verbatim independent review verdicts carry no added citation list.
- **Surface fold rendering**: Telegram sessions wrap below-the-fold citations inside closed `<details>` blocks per [`plugins/ida-telegram/instructions/instructions.md`](../../plugins/ida-telegram/instructions/instructions.md); Claude (`output-styles/talking-to-the-user.md`), Antigravity/OpenClaw (`rules/talking-to-the-user.md`), and pluginless surfaces (`SURFACE-INIT.md`) apply their built-in GUI `<details>` vs terminal `---` fold wrappers ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)).
- **Verification**: Unified Summary-only 4-lens `hearsay_verify_claims` checks that every cited source and `(hearsay-<8hex>)` handle backs the summary ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).

### Delivery, Leakage, and Placement

- **Audience**: Root user-facing sessions across Claude Code, `agy`, OpenClaw, Telegram, and pasted `SURFACE-INIT.md` surfaces, plus `agents/ida.md`, `/nope`, and `/rewrite` callers.
- **Delivery**: Built from `plugins/ida/skills/rewrite/SKILL.md` into `dist/ida-*/skills/rewrite/SKILL.md`, `dist/ida-claude/output-styles/talking-to-the-user.md`, and `dist/ida-{agy,openclaw}/rules/talking-to-the-user.md` alongside each client's built-in fold header (`observed` via `make build`), `telegram://instructions` on Telegram (`observed`), and `SURFACE-INIT.md` on pluginless paste (`inferred`).
- **Leakage**: Excluded from `Register 2` outside-reader drafts, Claude Code subagents (`dist/ida-claude/rules/` exclusion), sourceless replies, and verbatim independent review verdicts.
- **Placement**: `plugins/ida/skills/rewrite/SKILL.md` owns what belongs below the fold while each client's built-in wrapper owns how the fold renders.

### Consequences

- Good: users always have exact backing pointers and `(hearsay-<8hex>)` handles below the fold without cluttering the short summary or entangling `rewrite/SKILL.md` in client markup.
- Bad: distinguishing relied-on primary sources from working search logs remains an agent judgment.
- **What would show this decision wrong**: Source-backed replies reaching the user without citations below the fold, citation lists ballooning into query dumps, citations leaking into `Register 2` drafts, or sourceless replies emitting empty folds.

## History

- **2026-12-26**: Stated citations-below-the-fold solely in `plugins/ida/skills/rewrite/SKILL.md` (`121ae48f3`, `16206d659`, `c71d0af7d`).
- **2026-12-28**: Aligned authoring and evaluation roles with [ADR 0017](0017-two-ida-receipt-checking-chain.md).
- **2027-01-02**: Made `rewrite/SKILL.md`'s citations-below-the-fold rule surface-agnostic (delegating fold markup to `telegram://instructions` and per-surface formatting rules) and aligned verification with unified 4-lens `hearsay_verify_claims`.
