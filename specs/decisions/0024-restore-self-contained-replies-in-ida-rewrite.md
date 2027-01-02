---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Built-In AuDHD and Executive-Summary Accommodations, Single-Source Cross-Client Delivery, and Exploratory-Artifact Holds

## Context and Problem Statement

User-facing replies, status updates, intake captures, and exploratory documents fail cold supervision across parallel agent sessions when four gaps coincide:

1. **Genericized reply rules omitting explicit AuDHD executive-function accommodations**: supervising asynchronous, multi-window agents taxes working memory, hyperfocus, context-switching, and cognitive energy for every human supervisor. Without explicit AuDHD framing and positive accommodations -- cold thread orientation across parallel windows, hyperfocus protection (speaking only with finished answers or ready decisions), cognitive-energy pacing (saving unasked heavy writing or conceptual pushes for high-energy windows when late or fatigued), frictionless `durable-capture` intake dropping accidental private background talk, topic-jump parking, and wins before backlog -- agents fall back to chatty narration.
2. **Non-self-contained replies and above-the-fold report dumps**: replies pass factual claim checks while shrinking worker audit layouts, dumping untouched inventories and search queries above the fold, leaving domain IDs or shortened back-references unexplained, or asking for decisions without cold stakes, options, and a recommendation.
3. **Cross-client duplication vs Claude subagent leakage**: Claude Code loads `output-styles/talking-to-the-user.md` (`force-for-plugin: true`) on main sessions without leaking to subagents, whereas `agy` and OpenClaw drop `output-styles/` and load `rules/talking-to-the-user.md`. Hand-maintaining two separate rule files drifts immediately, while shipping `rules/talking-to-the-user.md` into `dist/ida-claude/rules/` leaks user-reply style rules into Claude Code subagents via `~/.claude/rules/` sync scripts.
4. **Exploratory walkthroughs launching unapproved execution**: walkthrough artifacts with `RequestFeedback: true` or over-broad approval reading trigger unapproved implementation past the named action.

The governing class stops at outside-reader drafts (`Register 2`), internal worker briefs and non-intake tool-only turns, verbatim independent review verdicts, Ida's `"Who you are"` block, and explicit quoted literal specifications or accepted single proposals.

### Goal, Principles, and Classification

- **Goal**: Author concise, outcomes-only AuDHD executive-function accommodations and executive-summary rules **once** in [`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md) (`Register 1: the user`) -- stating each rule once without duplicating axioms or tool mechanics -- and expand `Register 1` at build time via `append-section` into both `output-styles/talking-to-the-user.md` (Claude Code) and `rules/talking-to-the-user.md` (`agy`/OpenClaw, excluded from `dist/ida-claude/rules/`).
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates non-axiom user-communication rules and shares `expand_append_sections` in `build/tree.py` across `build/clients/{claude,agy,openclaw}.py`. Zero universal axiom edits (`rules/talking-to-the-user.md` sits outside the five universal axiom tiers per [`specs/enforcement/axioms-ownership.md`](../enforcement/axioms-ownership.md)) and zero prose-parsing hooks.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Authoring or verifying user-facing replies, decisions, `.md` artifacts, and incoming user dumps.
  - **Surface**: `plugins/ida/skills/rewrite/SKILL.md` (`Register 1`), `plugins/ida/{output-styles,rules}/talking-to-the-user.md`, `plugins/ida/agents/ida.md`, `plugins/ida-telegram/agents/telegram-ida.md`, `SURFACE-INIT.md`, `build/tree.py`, and `build/clients/{claude,agy,openclaw}.py`.
  - **Scope**: Main user-facing sessions across Claude Code, `agy`, OpenClaw, and pasted `SURFACE-INIT.md` surfaces; excluded from Claude Code subagents and `Register 2` outside-reader drafts.
  - **Lightest-first justification**: Observed `PR #3982` bare-file decision failures and 2027-01-01 36-line above-the-fold audit dumps required explicit cold-reading + above-the-fold actionability rules (with a single `WRONG`/`RIGHT` contrast pair), delivered deterministically via build-time `append-section` with zero hook-side prose parsing.

## Considered Options

- **Option 1: Change nothing** -- Leaves `rewrite/SKILL.md` without explicit AuDHD accommodations and leaves `rules/talking-to-the-user.md` as a drifted hand-written summary.
- **Option 2: Clarify or cut existing text without adding AuDHD accommodations** -- Slims existing bullets while omitting owner-directed hyperfocus, cognitive-energy, multi-window orientation, and background-talk intake hygiene.
- **Option 3: Keep AuDHD accommodations in private overlays only** -- Rejected on owner direction (`2027-01-01`) to ship explicit curb-cut AuDHD accommodations built in for all users.
- **Option 4: Hand-mirror prose across `rewrite/SKILL.md` and `rules/talking-to-the-user.md`** -- Rejected under `Subtract before adding` because duplicated normative prose drifts on every edit.
- **Option 5: Author concise, non-duplicative AuDHD and executive-summary rules once in `skills/rewrite/SKILL.md` (`Register 1: the user`) and expand `append-section` at build time into `output-styles/talking-to-the-user.md` (Claude Code) and `rules/talking-to-the-user.md` (`agy`/OpenClaw, excluded from `dist/ida-claude/rules/`), with callers referencing `ida:rewrite` rather than re-summarizing it (chosen)** -- Eliminates cross-file drift while keeping compiled always-on `talking-to-the-user.md` compact (`686-697 words`, down 57% from `v3`'s compiled Claude output style).
- **Option 6: Wider rule -- ship `rules/talking-to-the-user.md` into `dist/ida-claude/rules/`, promote style rules to universal axioms, or enforce brevity via hooks** -- Rejected because Claude `rules/` leaks into subagents, universal axioms bind worker-to-worker Argdown handbacks, and prose-parsing hooks violate `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 5**.

- **Canonical single source ([`plugins/ida/skills/rewrite/SKILL.md`](../../plugins/ida/skills/rewrite/SKILL.md), `Register 1: the user`)**: States each AuDHD executive-function accommodation and executive-summary rule once in positive [ADR 0015](0015-reference-instructions-by-function.md) form without re-enumerating universal axioms (`honest-epistemics`, `cite-sources`, `exercise-authority`, `durable-capture`):
  1. **Cold executive summary above the fold**: orient thread/workstream and status; put **only** direct answers and actionable choices above the fold reshaped fresh from the user's side (wins before backlog; unwired gaps framed as `"not yet"`, leaving ungrounded estimates and filler to universal rules like `honest-epistemics` and `human-readability-first`); restate full referents and gloss every domain ID in plain English (standalone `(hearsay-<8hex>)` handles stand on their own; spoken text stays in words), anchored by one `WRONG`/`RIGHT` decision example.
  2. **Fold, artifacts, and overrides**: one-clause evidence behind pointers; risks with probability and severity; supporting search queries/inventories/caveats stay in the cited `hearsay-<8hex>` **Argument** or go below the fold when no handle is cited; relied-on sources + clean handles sit below the fold ([ADR 0021](0021-ida-citations-below-the-fold.md)); long analyses offload to linked `.md` artifacts (`RequestFeedback: false` on exploratory walkthroughs, approval scoped to the named action; quoted literal specs and accepted single proposals execute directly); explicit user length/format limits and verbatim review/`"Who you are"` exemptions honored.
  3. **Attention, energy, intake, and one decision**: speak only with finished answers or ready decisions (varied few-word ack on empty completed turns); hold unasked heavy writing/conceptual pushes when late or fatigued; capture raw dumps immediately under `durable-capture` while discarding accidental private background talk; park prior threads in one line on topic jumps (user closes conversations); settle axioms/rulings and run checks first, bringing at most one cold-ready reserved decision or one question at the very end.
- **Callers reference `ida:rewrite` instead of re-listing its rules**: `plugins/ida/{output-styles,rules}/talking-to-the-user.md` carry only a one-sentence output-vs-intake scope header above `append-section`; `plugins/ida/agents/ida.md`, `plugins/ida/skills/nope/SKILL.md`, and `plugins/ida-telegram/agents/telegram-ida.md` invoke `ida:rewrite` directly without duplicating its checklist; only non-plugin [`SURFACE-INIT.md`](../../SURFACE-INIT.md) carries a single condensed paste bullet.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Main sessions interacting with the user across Claude Code, `agy`, OpenClaw, and pasted `SURFACE-INIT.md` surfaces, plus `agents/ida.md`, `telegram-ida`, `/nope`, and `/rewrite` callers.
- **Delivery**:
  - `build/build.py` copies `plugins/ida/skills/rewrite/SKILL.md` across `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`observed` via `make build`); external claim-checker deployments sync `skills/rewrite/SKILL.md` directly (`inferred`).
  - `build/clients/claude.py` expands `append-section` into `dist/ida-claude/output-styles/talking-to-the-user.md` (`dist/cowork/ida/output-styles/`) and unlinks `talking-to-the-user.md` from `dist/ida-claude/rules/` (`observed`; Claude Code 2.1.358 delivery `observed`, Cowork `inferred`).
  - `build/clients/agy.py` (after `_adapt_skills` strips `ida:`/`crew:` prefixes and `flatten_rules` validates frontmatter) and `build/clients/openclaw.py` (after `flatten_rules`) expand `append-section` into `dist/ida-{agy,openclaw}/rules/talking-to-the-user.md` (`observed`; `agy` startup loading `read` per [`axioms-ownership.md`](../enforcement/axioms-ownership.md); OpenClaw `inferred`).
  - `telegram-ida.md` builds for Claude Code (`observed`); `SURFACE-INIT.md` delivers on manual paste (`inferred`).
- **Leakage**: Zero Claude Code subagent leakage (`dist/ida-claude/rules/` exclusion). `agy`/OpenClaw customization-inheriting subagents load the compiled `rules/talking-to-the-user.md` (`686 words`), gated by its opening user-facing output vs intake-dump scope header. `Register 2`, verbatim review verdicts, and `"Who you are"` remain exempt.
- **Placement**: Single authoring in `skills/rewrite/SKILL.md` (`Register 1`) with build-time `append-section` expansion reaches every client and summary checker with zero prose drift and zero Claude subagent leakage.

### Consequences

- Good: explicit AuDHD accommodations, cold-readable executive summaries, single-agent below-the-fold search evidence, and `RequestFeedback: false` walkthrough holds ship across every client from one `636-word` positive-only `Register 1` source (`686-697 words` compiled; full `rewrite/SKILL.md` `800 words`, down 61% from `v3`'s `2,068 words`), eliminating cross-file duplication across callers.
- Bad: `agy`/OpenClaw subagents still inherit the `686-word` `rules/talking-to-the-user.md` file (scoped to user-facing outputs and intake dumps by its header; larger than `v3`'s partial `485-word` hand-maintained summary because it now carries the full `Register 1`), unbuilt raw checkouts of `rules/talking-to-the-user.md` show the `append-section` pointer until `make build`, and external claim-checker `summary`-lens prompts require their own repo sync (#4032).
- **What would show this decision wrong**: `talking-to-the-user.md` leaking into `dist/ida-claude/rules/` or failing to expand in `dist/ida-{agy,openclaw}/rules/`; worker audit dumps, shortened back-references, or unglossed domain IDs reaching the user above the fold; single-agent absence claims dropping required `honest-epistemics` search evidence; or literal specs halting on the walkthrough hold.

## History

- **2026-08 to 2026-11-20**: ADHD cold-reading rules lived in `ida.md` (`0dd3bacf6`, `bbb3db099`) before being trimmed (`3f0925367`, `25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-28**: `skills/rewrite/SKILL.md` became the single style home (`80a1abc97`), restored self-contained cold reading and `output-styles/talking-to-the-user.md` (`a204123ea`, PR `#3982`), and aligned summary verification ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
- **2026-12-31**: Added `rules/talking-to-the-user.md` for `agy`/OpenClaw (excluded on Claude), added `RequestFeedback: false` walkthrough holds, and retired `summary-checker` for console 4-lens `hearsay_verify_claims`.
- **2027-01-01 to 2027-01-02**: Built explicit AuDHD executive-function accommodations into `rewrite/SKILL.md` (`Register 1`), extended build-time `append-section` to `rules/talking-to-the-user.md`, reconciled below-the-fold search evidence when no receipt handle is cited, and slimmed `Register 1` and all callers to state each outcome once without cross-file re-summarization.
