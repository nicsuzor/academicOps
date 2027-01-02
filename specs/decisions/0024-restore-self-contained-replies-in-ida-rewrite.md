---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Surface-Agnostic Executive Briefing Accommodations, Single-Source Cross-Client Delivery, and Exploratory-Artifact Holds

## Context and Problem Statement

User-facing replies, status updates, intake captures, and exploratory documents fail cold supervision across parallel agent sessions when five gaps coincide:

1. **Anti-summarization wording turning executive briefings into full `Argument` copies**: Opening `rewrite/SKILL.md` with `"Preserve every supported claim"` caused Face Ida to copy every leaf sub-claim, measurement, and inventory tally from Twin's checked **Argument** into user chat (~1,200-word walls of bold text that passed factual claim checks while overwhelming working memory).
2. **Client-specific fold markup embedded inside universal `rewrite/SKILL.md`**: Hardcoding `<details>` vs `---` rules inside `rewrite/SKILL.md` conflicted with surface-specific formatting rules across Antigravity GUI, Claude Code terminal, Claude web/Duet, Gemini web, and Telegram.
3. **Non-self-contained replies and missing AuDHD executive-function accommodations**: Without explicit AuDHD framing -- cold thread orientation across windows, 2 to 4 short (~15-25 word) bullets above the fold with one bold lead-in phrase per bullet, offloading plans/checklists over ~12 lines to `.md` documents/artifacts, hyperfocus and cognitive-energy pacing, frictionless `durable-capture` intake dropping accidental background talk, and one cold-ready decision at the end -- agents fall back to chatty or dense dumps.
4. **Cross-client duplication vs Claude subagent leakage**: Claude Code loads `output-styles/talking-to-the-user.md` (`force-for-plugin: true`) on main sessions without leaking to subagents, whereas `agy` and OpenClaw drop `output-styles/` and load `rules/talking-to-the-user.md`.
5. **Exploratory walkthroughs launching unapproved execution**: Over-broad reading of approval on an exploratory walkthrough triggers unapproved implementation past the named action.

The governing class stops at outside-reader drafts (`Register 2`), internal worker briefs and subagent `Argument` handbacks, verbatim independent review verdicts, Ida's `"Who you are"` block, and explicit quoted literal specifications or accepted single proposals.

### Goal, Principles, and Classification

- **Goal**: Author surface-agnostic AuDHD executive-briefing accommodations **once** in [`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md) (`Register 1: the user`) -- directing agents to **summarise rather than copy**, put only direct answers and actionable choices above the fold in short single-anchor bullets, offload detail over ~12 lines to `.md` documents/artifacts, and defer visual fold rendering to each surface's formatting rule -- and expand `Register 1` at build time via `append-section` into `output-styles/talking-to-the-user.md` (Claude Code) and `rules/talking-to-the-user.md` (`agy`/OpenClaw, excluded from `dist/ida-claude/rules/`).
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates non-axiom user-communication rules while delegating fold markup to surface formatting rules (`telegram://instructions` on Telegram; user/global surface rules on Claude, Antigravity, and Gemini). Zero universal axiom edits and zero prose-parsing hooks.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Authoring or verifying user-facing replies, decisions, `.md` artifacts, and incoming user dumps.
  - **Surface**: `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`), `plugins/ida/{output-styles,rules}/talking-to-the-user.md`, `plugins/ida/agents/ida.md`, `plugins/ida-telegram/instructions/instructions.md`, and `SURFACE-INIT.md`.
  - **Scope**: Main user-facing sessions across Claude Code, `agy`, OpenClaw, Telegram, and pasted `SURFACE-INIT.md` surfaces; excluded from Claude Code subagents and `Register 2` outside-reader drafts.
  - **Lightest-first justification**: Observed 2027-01-02 ~1,200-word summary dumps traced directly to `"Preserve every supported claim"` in `rewrite/SKILL.md` combined with client-layout mismatches; replacing copy-preservation with executive summarization and per-surface fold rules fixes the root cause in instructions with zero new hooks.

## Considered Options

- **Option 1: Change nothing** -- Keeps `"Preserve every supported claim"` and mixed `<details>`/`---` layout clauses in `rewrite/SKILL.md`, preserving 1,000+ word chat dumps.
- **Option 2: Clarify bullet counts without changing `"Preserve every supported claim"`** -- Forces models to stuff 70-85 words of bolded measurements into 3 mega-bullets.
- **Option 3: Add separate Antigravity, Claude, and Telegram formatting branches inside `rewrite/SKILL.md`** -- Rejected on owner direction (`2027-01-02`) to keep `rewrite/SKILL.md` surface-agnostic and place fold mechanics in each surface's own formatting rule.
- **Option 4: Hand-mirror prose across `rewrite/SKILL.md` and `rules/talking-to-the-user.md`** -- Rejected under `Subtract before adding` because duplicated normative prose drifts on every edit.
- **Option 5: Surface-agnostic executive-briefing rules in `skills/rewrite/SKILL.md` (`Register 1: the user`) expanded via `append-section` into `output-styles/talking-to-the-user.md` (Claude) and `rules/talking-to-the-user.md` (`agy`/OpenClaw), with visual fold rendering owned by per-surface formatting rules (chosen)** -- Eliminates anti-summary bloat, bold spam, and cross-surface markup collisions.
- **Option 6: Wider rule -- ship `rules/talking-to-the-user.md` into `dist/ida-claude/rules/`, promote style rules to universal axioms, or enforce brevity via hooks** -- Rejected because Claude `rules/` leaks into subagents, universal axioms bind worker-to-worker Argdown handbacks, and prose-parsing hooks violate `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 5**.

- **Canonical single source ([`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md), `Register 1: the user`)**:
  1. **Summarise rather than copy**: cut unasked working detail, sub-steps, and inventory tallies while preserving qualifications, uncertainty standing (`"not checked"`, `"most likely, not proven"`), and actor attributions that limit the headline or affect user decisions.
  2. **Cold executive summary above the fold**: orient thread/workstream and status; put **only** direct answers and actionable choices above the fold in 2 to 4 short bullets (~15-25 words each, **one bold lead-in phrase per bullet**, plain unbolded numbers and nouns) or a compact table; restate full referents in plain words and gloss every domain ID (anchored by one `WRONG`/`RIGHT` decision example).
  3. **Below the fold, long documents, and surface-specific fold layout**: separate tiers using the active surface's formatting rule (`telegram://instructions` on Telegram; user/global formatting rules on Claude, Antigravity, and Gemini); keep below the fold strictly to one-clause evidence pointers, quantified risks, relied-on primary sources + clean `(hearsay-<8hex>)` handles, and required `honest-epistemics` search bounds when no handle is cited; offload plans, checklists, or analyses over ~12 lines to `.md` documents/artifacts (approval of an exploratory walkthrough authorizes only the named action).
  4. **Attention, energy, intake, and one decision**: speak only with finished answers, cold-ready decisions, or brief background-launch/empty-turn acknowledgements; pace heavy writing/conceptual pushes for high-energy windows; capture raw dumps under `durable-capture` while dropping accidental private background talk; park prior threads in one line on topic jumps; bring at most one cold-ready reserved decision or fresh question at the end.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Main sessions interacting with the user across Claude Code, `agy`, OpenClaw, Telegram, and pasted `SURFACE-INIT.md` surfaces, plus `agents/ida.md`, `/nope`, and `/rewrite` callers.
- **Delivery**:
  - `build/build.py` copies `plugins/ida/skills/rewrite/SKILL.md` across `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`observed` via `make build`).
  - `build/clients/claude.py` expands `append-section` into `dist/ida-claude/output-styles/talking-to-the-user.md` and unlinks `talking-to-the-user.md` from `dist/ida-claude/rules/` (`observed`).
  - `build/clients/{agy,openclaw}.py` expand `append-section` into `dist/ida-{agy,openclaw}/rules/talking-to-the-user.md` (`observed`).
  - Per-surface fold layout delivers via `plugins/ida-telegram/instructions/instructions.md` on Telegram (`observed`) and user/global surface rules or pasted startup instructions elsewhere (`inferred`).
- **Leakage**: Zero Claude Code subagent leakage (`dist/ida-claude/rules/` exclusion). `agy`/OpenClaw customization-inheriting subagents load `rules/talking-to-the-user.md`, gated by its user-facing output vs intake-dump scope header. `Register 2`, verbatim review verdicts, and `"Who you are"` remain exempt.
- **Placement**: Keeping content/accommodation tiers in `rewrite/SKILL.md` and fold rendering in each surface's own formatting rule prevents cross-surface markup collisions while keeping one canonical executive-briefing standard.

### Consequences

- Good: summaries genuinely summarize instead of copying every sub-claim from **Argument**, bullets stay ~15-25 words with a single bold scan anchor, >12-line checklists move to `.md` artifacts/documents, and `rewrite/SKILL.md` contains zero client-specific markup.
- Bad: `agy`/OpenClaw subagents still inherit the compiled `rules/talking-to-the-user.md` file (scoped by its header), and non-Telegram clients rely on the user's global surface formatting rule (or sensible Markdown defaults when none is installed) for fold rendering.
- **What would show this decision wrong**: `talking-to-the-user.md` leaking into `dist/ida-claude/rules/` or failing to expand in `dist/ida-{agy,openclaw}/rules/`; multi-hundred-word checklists or bold-spammed 70-word bullets still appearing in chat instead of `.md` artifacts/folds; or headline claims dropping load-bearing caveats that change the user's decision.

## History

- **2026-08 to 2026-11-20**: Executive briefing / cold-reading rules lived in `ida.md` (`0dd3bacf6`, `bbb3db099`) before being trimmed (`3f0925367`, `25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-28**: `skills/rewrite/SKILL.md` became the single style home (`80a1abc97`), restored self-contained cold reading and `output-styles/talking-to-the-user.md` (`a204123ea`, PR `#3982`), and aligned summary verification ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
- **2026-12-31 to 2027-01-02 (earlier)**: Added `rules/talking-to-the-user.md` `append-section` expansion for `agy`/OpenClaw, explicit AuDHD accommodations, and exploratory-walkthrough approval holds.
- **2027-01-02**: Replaced `"Preserve every supported claim"` with executive summarization (~15-25 word single-anchor bullets + >12-line artifact offload) and moved client-specific markup and artifact flags out of `rewrite/SKILL.md` into per-surface formatting rules.
