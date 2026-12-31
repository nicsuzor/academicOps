---
status: accepted
date: 2026-12-31
decision-makers: framework maintainers
---

# Cold-Readable User Replies, Cross-Client Base-Layer Delivery, and Exploratory-Artifact Holds

## Context and Problem Statement

Three recurring failures in user-facing communication belong to one governing class: replies and exploratory documents delivered to the user without the self-contained context and authority boundaries required for cold reading and deliberate sign-off.

1. **Non-self-contained replies**: A reply can pass a factual claim check and still fail a user returning hours later with only that message -- leaving bare IDs or shorthand unexplained, citing file lines without stating what they do, or asking for a decision without stating trade-offs.
2. **Uneven client delivery and Claude subagent leakage**: On Claude Code, `output-styles/talking-to-the-user.md` (`force-for-plugin: true`) reaches every main session without leaking to subagents, but `agy` and OpenClaw drop `output-styles/` at build time, leaving non-Ida sessions on those clients without the user-reply register. Conversely, shipping `rules/talking-to-the-user.md` directly into `dist/ida-claude/rules/` would cause external `~/.claude/rules/` sync scripts to copy user-reply prose rules into every Claude Code subagent.
3. **Exploratory/walkthrough artifacts triggering unapproved execution**: Exploratory documents and walkthrough artifacts were presented with execute/proceed feedback controls enabled (`RequestFeedback: true`), and user approval of an exploratory walkthrough was over-read as authorization to launch unapproved implementation rather than stopping at the named action.

The governing class stops where the user gives a literal, detailed direction to execute or accepts a single proposed next step -- carved out under `Literal specs` and `Propose once` so directed execution under `exercise-authority` is never slowed by extra gates.

### Goal, Principles, and Classification

- **Goal**: Deliver the cold-readable user-reply standard (`Register 1`) and exploratory-artifact hold to every main user-facing session across Claude Code, `agy`, and OpenClaw without leaking user-reply rules into Claude subagents, align console summary verification to 4-lens `hearsay_verify_claims`, and bind `/pull` to an explicit walkthrough/pre-direction hold under `exercise-authority` Exception 4.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates user-reply rules (`skills/rewrite/SKILL.md`, `rules/talking-to-the-user.md`), task-execution hold rules (`skills/pull/SKILL.md`), and Claude build-time rule exclusion (`build/clients/claude.py`). Zero hooks and zero universal axiom edits.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Authoring user-facing replies, decision requests, or exploratory/walkthrough artifacts, verifying summaries, and starting work via `/pull`.
  - **Surface**: `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`), `plugins/ida/output-styles/talking-to-the-user.md`, `plugins/ida/rules/talking-to-the-user.md`, `plugins/ida/skills/pull/SKILL.md`, `plugins/ida/agents/ida.md`, `plugins/ida-telegram/agents/telegram-ida.md`, and `build/clients/claude.py`.
  - **Scope**: Main user-facing sessions across Claude Code, `agy`, and OpenClaw; excluded from Claude Code subagents (`dist/ida-claude/rules/` exclusion) and outside-reader drafts (`Register 2`).
  - **Lightest-first justification**: Instructions carry the cold-readability standard and walkthrough/exploratory-artifact hold; `build/clients/claude.py` uses a deterministic filename exclusion solely to prevent external rule-sync leakage, with zero hook-side prose parsing or mutable agent-name matching.

## Considered Options

- **Option 1: Change nothing** -- Leaves `agy` and OpenClaw non-Ida sessions without the user register, allows exploratory walkthrough artifacts to enable execute/proceed controls and trigger unapproved implementation, and keeps references to the retired `summary-checker`.
- **Option 2: Clarify or cut existing text only** -- Tweaking `rewrite/SKILL.md` alone leaves `agy`/OpenClaw main sessions without always-on delivery and leaves `/pull` without an explicit walkthrough/pre-direction hold.
- **Option 3: Ship `rules/talking-to-the-user.md` into `dist/ida-claude/rules/` as well, or enforce exploratory-artifact holds via a universal axiom or `PreToolUse` hook** -- Wider rule, rejected because shipping `talking-to-the-user.md` into `dist/ida-claude/rules/` leaks user-reply style rules into every Claude Code subagent via `~/.claude/rules/` sync scripts; universal axioms are owner-reserved and reach non-user workers; and a hook cannot distinguish exploratory walkthroughs from executable plans without free-text prose parsing (barred by [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md)).
- **Option 4: Split base-layer delivery by client (`output-styles/` on Claude Code; `rules/talking-to-the-user.md` on `agy`/OpenClaw excluded from `dist/ida-claude/rules/`), add the walkthrough/exploratory-artifact hold to `rewrite`, `talking-to-the-user`, and `pull`, and align console summary checks to 4-lens `hearsay_verify_claims` (chosen)**.

## Decision Outcome

Chosen option: **Option 4**.

### Base Layer vs Additive Serious Persona

- **Claude Code base layer**: `plugins/ida/output-styles/talking-to-the-user.md` carries `force-for-plugin: true` and `keep-coding-instructions: true`, and `build/clients/claude.py` appends `plugins/ida/skills/rewrite/SKILL.md#Register 1: the user` (failing closed if missing). It reaches every main Claude Code session with `plugins/ida` enabled while leaving subagents untouched.
- **`agy` and OpenClaw base layer**: `plugins/ida/rules/talking-to-the-user.md` delivers the user-reply register and exploratory-artifact hold as an always-on rule on `agy` and OpenClaw (whose adapters drop `output-styles/`). `build/clients/claude.py` explicitly excludes `talking-to-the-user.md` from `dist/ida-claude/rules/` (and it sits outside the four `auto-mode.json` classifier buckets) so external `~/.claude/rules/` sync scripts never leak it into Claude Code subagents.
- **Additive Serious persona**: `plugins/ida/agents/ida.md` layers the two-Ida receipt-checking chain on top of this base layer when invoked, reloading `ida:rewrite` fresh each round when face Ida drafts **Summary** from twin's checked **Argument** ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).

### Cold-Readable Replies and Walkthrough / Exploratory-Artifact Hold

- **Self-contained standard (`plugins/ida/skills/rewrite/SKILL.md`, `Register 1`)**: Retains the **Self-contained** section with its WRONG/RIGHT worked decision-request example ("One message answers the whole request, with no back-references. Say in plain words what each thing is and what it does; if you don't know, find out before you send"), **Name things** requiring plain-language names for every ID "(looked up, never guessed)", **Keep the hedges** preserving load-bearing qualifiers, and **One decision at a time** stating trade-offs, consequences, and a recommendation.
- **Walkthrough and exploratory-artifact hold (`plugins/ida/skills/rewrite/SKILL.md` `Register 1` and `plugins/ida/rules/talking-to-the-user.md`)**:
  - Require `RequestFeedback: false` (keeping execute/proceed feedback controls disabled) on exploratory or walkthrough artifacts.
  - State explicitly that approving an exploratory or walkthrough document authorizes only the named action, never unapproved implementation.
  - Preserve explicit carve-outs on **Propose once** (proposing an obvious next step once in the same message) and **Literal specs** (executing explicit, detailed user directions verbatim, then stopping).
- **Task-entry walkthrough/pre-direction hold (`plugins/ida/skills/pull/SKILL.md`)**: Add an explicit walkthrough/pre-direction hold citing `exercise-authority` Exception 4 (user-directed holds or choices reserved to the user) so `/pull` halts before implementing when the governing record or user request is an exploratory walkthrough or awaits user direction.

### Summary Verification Alignment

- **Console / non-Telegram**: Retires `summary-checker`; console Serious-persona summaries are checked via 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` citing `(hearsay-<8hex>)` ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
- **Telegram**: Keeps `plugins/ida-telegram/agents/telegram-ida.md`, which reads the **Summary** cold ("as the user will: later, with nothing but this message") and rejects any summary that fails materially, including being too long or not self-contained.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Every main session that writes to the user or presents exploratory artifacts across Claude Code (local, cloud, Projects, Duet, Cowork), `agy`, and OpenClaw, plus Serious-persona `agents/ida.md`, `telegram-ida`, `/nope`, `/rewrite`, and `/pull` callers.
- **Delivery**:
  - Existing build adapters (`build/build.py`, `build/clients/{claude,agy,openclaw}.py`, `build/marketplace.py`, `read`) build `plugins/ida/skills/rewrite/SKILL.md` and `plugins/ida/skills/pull/SKILL.md` into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida` (Claude), `dist/openclaw/ida` (OpenClaw), and `dist/plugins/ida` (Antigravity `agy` via `generate_agy_dist`); consolidated Wave 2 skill placement and runtime loading are `inferred` until built and observed.
  - `plugins/ida/output-styles/talking-to-the-user.md` (with `Register 1` appended by `build/clients/claude.py`, `read`) builds into `dist/ida-claude/output-styles/` and `dist/cowork/ida/output-styles/` (`observed` reaching Claude Code 2.1.358 main sessions with default, appended, replaced prompts, and `--agent ida:ida`; Cowork application `inferred`).
  - `plugins/ida/rules/talking-to-the-user.md` flattens into `dist/ida-agy/rules/` and `dist/ida-openclaw/rules/` (`read`: `build/clients/{agy,openclaw}.py`; `agy` loads plugin `rules/*.md` at startup per [`specs/enforcement/axioms-ownership.md`](../enforcement/axioms-ownership.md), `read`; OpenClaw loading `inferred`) and is explicitly excluded from `dist/ida-claude/rules/` by `build/clients/claude.py` (planned Wave 2 exclusion, `inferred` until built and observed).
  - `plugins/ida-telegram/agents/telegram-ida.md` builds for Claude Code only (`read`).
- **Leakage**:
  - On Claude Code, main headless sessions with `plugins/ida` enabled load the output style (~2,000 tokens, scoped by its first line to text the user will read); face Ida holds `Register 1` in both the output style and reloaded `/rewrite`; Claude Code subagents receive zero leakage because `talking-to-the-user.md` is excluded from `dist/ida-claude/rules/`.
  - On `agy` and OpenClaw, `rules/talking-to-the-user.md` ships in `rules/`, so customization-inheriting subagents also receive it (its opening line restricts it to text the user will read); `agy` has no separate main-session-only output-style channel.
  - `Register 2` (outside-reader drafts), verbatim review verdicts, and the `"Who you are"` block remain exempt.
- **Placement**: `skills/rewrite/SKILL.md` remains the single authoring source for `Register 1`; client-specific base-layer delivery (`output-styles/` on Claude Code; `rules/` on `agy`/OpenClaw with Claude-side exclusion) reaches every supported client's main sessions with the least possible subagent leakage, while `skills/pull/SKILL.md` places the walkthrough/pre-direction hold directly at task entry.

### Consequences

- Good: main sessions across Claude Code, `agy`, and OpenClaw receive cold-readable reply rules and exploratory-artifact holds out of the box without leaking `talking-to-the-user.md` into Claude Code subagents via `~/.claude/rules/` sync scripts.
- Good: exploratory walkthroughs no longer present execute/proceed controls (`RequestFeedback: false`) or trigger unapproved implementation while literal specs and single next-step proposals stay unblocked.
- Good: console summary checks align to 4-lens `hearsay_verify_claims` citing `(hearsay-<8hex>)`, removing `summary-checker` duplication.
- Bad: `agy`/OpenClaw customization-inheriting subagents still see `rules/talking-to-the-user.md` (mitigated by its user-text scope line), Claude Code's forced output style replaces any user-selected style while `plugins/ida` is enabled, and the walkthrough hold remains instruction-enforced rather than mechanical.
- **What would show this decision wrong**: `talking-to-the-user.md` appearing in `dist/ida-claude/rules/` or leaking into Claude subagents; exploratory/walkthrough artifacts written with `RequestFeedback: true` or triggering unapproved implementation; bare IDs or missing trade-offs passing 4-lens `summary` checks or `telegram-ida`; or directed literal specs halting needlessly on the walkthrough hold.

## History

- **2026-08 to 2026-09**: `ida.md` carried the standard, finally worded "He may read your reply hours later, having forgotten what he asked. No back-references." (`0dd3bacf6`).
- **2026-10-10 to 2026-11-20**: Cut to "Usable cold without back-references" (`3f0925367`), then removed during instruction slimming (`25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-25**: The reply-rewriting skill became the one home for style (`80a1abc97`) and told writers to cut restated context; ID naming was later limited to "where the source gives one".
- **2026-12-27**: Proposed and built (`a204123ea`, PR `#3982`), targeting `dev` because the branch first directed had already been merged and deleted.
- **2026-12-28**: Extended from sessions that call the skill to every main Claude Code session with the plugin through an output style built from the skill, and aligned summary authoring (face Ida) and cold-reader checking (`summary-checker` / `telegram-ida`) with [ADR 0017](0017-two-ida-receipt-checking-chain.md).
- **2026-12-31**: Added `rules/talking-to-the-user.md` for `agy`/OpenClaw while excluding it from `dist/ida-claude/rules/` in `build/clients/claude.py` to stop `~/.claude/rules/` subagent leakage, added the exploratory/walkthrough artifact hold (`RequestFeedback: false`, approval scoped to the named action, carve-outs on `Propose once` and `Literal specs`) to `skills/rewrite/SKILL.md` and `rules/talking-to-the-user.md` plus the walkthrough/pre-direction hold in `skills/pull/SKILL.md` citing `exercise-authority` Exception 4, and aligned console summary checks to 4-lens `hearsay_verify_claims` (retiring `summary-checker`).
