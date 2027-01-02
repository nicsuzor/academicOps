---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Surface-Agnostic Executive Briefing Accommodations and Built-In Per-Client Fold Delivery

## Context and Problem Statement

User-facing replies, status updates, intake captures, and exploratory documents fail cold supervision across parallel agent sessions when five gaps coincide:

1. **Anti-summarization wording turning executive briefings into full `Argument` copies**: Opening `rewrite/SKILL.md` with `"Preserve every supported claim"` caused Face Ida to copy every leaf sub-claim, measurement, and inventory tally from Twin's checked **Argument** into user chat (~1,200-word walls of bold text that passed factual claim checks while overwhelming working memory).
2. **Client-specific fold markup mixed inside universal `rewrite/SKILL.md` or pushed out to manual user files**: Putting `<details>`, `---`, or `RequestFeedback: false` branches directly inside `rewrite/SKILL.md` mixes client markup into a universal skill, whereas pushing fold rules out to external user-managed files (`~/.claude/rules/formatting.md`, `~/.gemini/config/rules/formatting.md`) breaks out-of-the-box experience for standalone plugin installs without polecat/dotfiles scripting.
3. **Non-self-contained replies and missing AuDHD executive-function accommodations**: Without explicit AuDHD framing -- cold thread orientation across windows, 2 to 4 short (~15-25 word) bullets above the fold with one bold lead-in phrase per bullet, offloading plans/checklists over ~12 lines to `.md` documents/artifacts, hyperfocus and cognitive-energy pacing, frictionless `durable-capture` intake dropping accidental background talk, and one cold-ready decision at the end -- agents fall back to chatty or dense dumps.
4. **Cross-client delivery vs GUI-vs-terminal distinction (`Antigravity App` vs `agy` CLI vs `Claude Code` vs `Telegram`)**: Antigravity App/Web (`ArtifactMetadata` available) and Claude GUI/Telegram collapse `<details>` tags, whereas Claude Code terminal and `agy` CLI print raw `<details>` uncollapsed and require `---` dividers plus separate `.md` files. Meanwhile Claude Code loads `output-styles/talking-to-the-user.md` (`force-for-plugin: true`) on main sessions without subagent leakage, while `agy` and OpenClaw drop `output-styles/` and load `rules/talking-to-the-user.md`.
5. **Exploratory walkthroughs launching unapproved execution**: Over-broad reading of approval on an exploratory walkthrough (or `RequestFeedback: true` on Antigravity walkthrough artifacts) triggers unapproved implementation past the named action.

The governing class stops at outside-reader drafts (`Register 2`), internal worker briefs and subagent `Argument` handbacks, verbatim independent review verdicts, Ida's `"Who you are"` block, and explicit quoted literal specifications or accepted single proposals.

### Goal, Principles, and Classification

- **Goal**: Keep [`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md) (`Register 1: the user`) 100% surface-agnostic (**summarise rather than copy**, 2 to 4 short single-anchor bullets above the fold, >12-line `.md` offload), and ship each client's fold layout **out of the box** inside that client's existing build-time wrapper -- [`plugins/ida/output-styles/talking-to-the-user.md`](../../plugins/ida/output-styles/talking-to-the-user.md) for Claude (`---` + `.md` file in Claude Code terminal/IDE; Artifact + `<details>` in Claude GUI; channel rules on channel tools), [`plugins/ida/rules/talking-to-the-user.md`](../../plugins/ida/rules/talking-to-the-user.md) for `agy`/OpenClaw (`RequestFeedback: false` `.md` artifact + `<details>` when `ArtifactMetadata` is available in Antigravity App/Web; `---` + `.md` file in terminal `agy` CLI and plain Markdown), [`plugins/ida-telegram/instructions/instructions.md`](../../plugins/ida-telegram/instructions/instructions.md) for Telegram, and [`SURFACE-INIT.md`](../../SURFACE-INIT.md) for pluginless surfaces.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates non-axiom user-communication rules and their built-in per-client wrappers with zero universal axiom edits and zero prose-parsing hooks.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Authoring or verifying user-facing replies, decisions, `.md` artifacts, and incoming user dumps.
  - **Surface**: `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`), `plugins/ida/output-styles/talking-to-the-user.md` (Claude only), `plugins/ida/rules/talking-to-the-user.md` (`agy`/OpenClaw only), `plugins/ida-telegram/instructions/instructions.md` (Telegram only), `plugins/ida/agents/ida.md`, and `SURFACE-INIT.md`.
  - **Scope**: Main user-facing sessions across every supported client out of the box (with or without external container/dotfiles tooling); excluded from Claude Code subagents and `Register 2` outside-reader drafts.
  - **Lightest-first justification**: Using the per-client wrappers `build/clients/{claude,agy,openclaw}.py` already separate at build time keeps `rewrite/SKILL.md` completely free of client markup while delivering working GUI vs terminal fold formatting to every standalone plugin user with zero extra files.

## Considered Options

- **Option 1: Change nothing** -- Keeps `"Preserve every supported claim"` and mixed `<details>`/`---` layout clauses in `rewrite/SKILL.md`, preserving 1,000+ word chat dumps.
- **Option 2: Add separate Antigravity, Claude, and Telegram formatting branches inside `rewrite/SKILL.md`** -- Rejected on owner direction (`2027-01-02`) to keep `rewrite/SKILL.md` free of client-specific rules.
- **Option 3: Require external user-managed `~/.claude/rules/formatting.md` and `~/.gemini/config/rules/formatting.md` files outside the plugin** -- Rejected because standalone plugin users outside polecat/dotfiles setups lack fold formatting out of the box, and operators must maintain extra global symlinks.
- **Option 4: Surface-agnostic `skills/rewrite/SKILL.md` (`Register 1: the user`) appended at build time below built-in per-client fold headers in `output-styles/talking-to-the-user.md` (Claude) and `rules/talking-to-the-user.md` (`agy`/OpenClaw), plus `telegram://instructions` on Telegram and `SURFACE-INIT.md` on pluginless surfaces (chosen)** -- Works out of the box for every plugin user, distinguishes Antigravity App/Web (`ArtifactMetadata` + `<details>`) from terminal `agy` CLI and Claude Code terminal (`---` + `.md` file), and keeps `rewrite/SKILL.md` 100% surface-agnostic.
- **Option 5: Wider rule -- ship `rules/talking-to-the-user.md` into `dist/ida-claude/rules/`, promote style rules to universal axioms, or enforce brevity via hooks** -- Rejected because Claude `rules/` leaks into subagents, universal axioms bind worker-to-worker Argdown handbacks, and prose-parsing hooks violate `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 4**.

- **Canonical surface-agnostic content ([`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md), `Register 1: the user`)**:
  1. **Summarise rather than copy**: cut unasked working detail, sub-steps, and inventory tallies while preserving qualifications, uncertainty standing (`"not checked"`, `"most likely, not proven"`), and actor attributions that limit the headline or affect choices.
  2. **Cold executive summary above the fold**: orient thread and status; put **only** direct answers and actionable choices above the fold in 2 to 4 short bullets (~15-25 words each, **one bold lead-in phrase per bullet**, plain unbolded numbers and nouns) or a compact table; restate full referents in plain words and gloss every domain ID (anchored by one `WRONG`/`RIGHT` decision example).
  3. **Concise backing and >12-line offload**: keep below the fold strictly to one-clause evidence pointers, quantified risks, primary sources + clean `(hearsay-<8hex>)` handles, and required `honest-epistemics` search bounds when no handle is cited; offload plans, checklists, or analyses over ~12 lines to `.md` documents/artifacts (approval of an exploratory walkthrough authorizes only the named action).
  4. **Attention, energy, intake, and one decision**: speak only with finished answers, cold-ready decisions, or brief background-launch/empty-turn acknowledgements; pace heavy writing/conceptual pushes for high-energy windows; capture raw dumps under `durable-capture` while dropping accidental private background talk; park prior threads in one line on topic jumps; bring at most one cold-ready reserved decision or fresh question at the end.
- **Built-in per-client fold headers**:
  - **Claude (`plugins/ida/output-styles/talking-to-the-user.md`)**: `>` `#` headline blockquote; `.md` file offload + `---` divider in Claude Code terminal/IDE; Artifact + `<details>` in Claude GUI (Cowork, `claude.ai`); channel formatting rules when sending via a channel plugin.
  - **Antigravity & OpenClaw (`plugins/ida/rules/talking-to-the-user.md`)**: `>` `#` headline blockquote; `.md` artifact (`RequestFeedback: false` on exploratory walkthroughs) + `<details>` dropdown in Antigravity App/Web (`ArtifactMetadata` available); `.md` file + `---` divider in terminal `agy` CLI and plain-Markdown surfaces.
  - **Telegram (`plugins/ida-telegram/instructions/instructions.md`)**: Rich Markdown headline/bullets/table above the fold + closed `<details>` blocks below the fold.
  - **Pluginless surfaces (`SURFACE-INIT.md`)**: `>` `#` headline blockquote + `<details>` dropdown on GUI surfaces rendering `<details>` or `---` divider on plain terminal/Markdown surfaces.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Every user-facing session installing `ida` (or `ida-telegram`) on Claude Code, Cowork, Antigravity App/Web, `agy` CLI, OpenClaw, or pasting `SURFACE-INIT.md`, without requiring polecat containers or extra user-level rule files.
- **Delivery**:
  - `build/clients/claude.py` expands `append-section` into `dist/ida-claude/output-styles/talking-to-the-user.md` (pairing Claude's fold header with `Register 1`) and unlinks `talking-to-the-user.md` from `dist/ida-claude/rules/` (`observed`).
  - `build/clients/{agy,openclaw}.py` expand `append-section` into `dist/ida-{agy,openclaw}/rules/talking-to-the-user.md` (pairing Antigravity/CLI's fold header with `Register 1`) and delete `output-styles/` (`observed`).
  - `plugins/ida-telegram/instructions/instructions.md` delivers Telegram fold rules over MCP `initialize` / `telegram://instructions` (`observed`).
- **Leakage**: Zero Claude Code subagent leakage (`dist/ida-claude/rules/` exclusion) and zero cross-client markup leakage (`output-styles/` stripped on `agy`/OpenClaw; `rules/talking-to-the-user.md` unlinked on Claude; `rewrite/SKILL.md` free of client markup). `agy`/OpenClaw subagents inherit `rules/talking-to-the-user.md`, gated to root user-facing replies by its scope line.
- **Placement**: Placing each client's 3-bullet fold header in its own build-time `talking-to-the-user.md` wrapper gives every plugin user native GUI vs terminal fold behavior out of the box while keeping `rewrite/SKILL.md` universal.

### Consequences

- Good: standalone `ida` plugin users get proper fold formatting across Antigravity App, `agy` CLI, Claude Code terminal/IDE, Cowork, and Telegram with zero external rule files or polecat setup, and `rewrite/SKILL.md` stays 100% surface-agnostic.
- Bad: `agy`/OpenClaw customization-inheriting subagents still load `rules/talking-to-the-user.md` (scoped by its root-only header), and pluginless web chat surfaces (`claude.ai` without plugins, `gemini.google.com`) still paste `SURFACE-INIT.md`.
- **What would show this decision wrong**: `talking-to-the-user.md` leaking into `dist/ida-claude/rules/` or exceeding craft word/clause budgets; raw uncollapsed `<details>` appearing in Claude Code terminal or `agy` CLI; or multi-hundred-word dumps appearing in chat instead of `.md` artifacts/files.

## History

- **2026-08 to 2026-11-20**: Executive briefing / cold-reading rules lived in `ida.md` (`0dd3bacf6`, `bbb3db099`) before being trimmed (`3f0925367`, `25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-28**: `skills/rewrite/SKILL.md` became the single style home (`80a1abc97`), restored self-contained cold reading and `output-styles/talking-to-the-user.md` (`a204123ea`, PR `#3982`), and aligned summary verification ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
- **2026-12-31 to 2027-01-02 (earlier)**: Added `rules/talking-to-the-user.md` `append-section` expansion for `agy`/OpenClaw, replaced `"Preserve every supported claim"` with executive summarization (`0ac72bb3a`), and initially delegated fold markup to external user rule files.
- **2027-01-02**: Moved per-client GUI vs terminal fold headers directly into `plugins/ida/output-styles/talking-to-the-user.md` (Claude) and `plugins/ida/rules/talking-to-the-user.md` (`agy`/OpenClaw) so standalone plugin users get native fold formatting out of the box without external rule files.
