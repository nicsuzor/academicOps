---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Single `ida` Plugin and Unified Two-Ida Receipt-Checking Chain Across Surfaces

## Context and Problem Statement

Every agent-to-agent hand-off and user-facing summary on interactive surfaces shares one failure class: an author certifying its own work misses unsupported claims, dropped constraints, bloat, and cold-reader gaps. In addition, callers running a 4-lens summary check (`logic`, `hearsay`, `axioms`, `summary`) over `hearsay_verify_claims`'s single-string `claims` contract fail in two ways when the input contract is underspecified:

1. **Missing-handle absence bloat**: Passing a concise **Summary** without citing Step 8's clean `hearsay-<8hex>` receipt handle causes `logic`, `hearsay`, and `axioms` to reject absence/audit conclusions under `honest-epistemics`, forcing multi-round rewrites that inline raw search commands and untouched inventories above the fold.
2. **Bundled-Argdown layout rejections and chat bloat**: Prepending the user ask, workflow, and unfolded **Argument** above **Summary** inside `claims` (or telling single-agent sessions to include **Argument** inside their user-facing response) exposes raw internal sections directly to `summary` and leaks full arguments into user chat.

Maintaining a separate `telegram-ida` sender subagent on Telegram duplicated summary checking and required a divergent hand-off contract (`Summary` tool calls + ask + `Argument`) when `ida-telegram` already supplies Telegram formatting rules via `telegram://instructions` and `plugins/ida/hooks/hearsay_gate.py` enforces outbound `PreToolUse` on channel send tools ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)). The governing class stops at tool-call results (tools do not testify, including channel send acknowledgements) and at single-agent turns without a prior receipt handle (which place required search evidence below the fold per [ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)).

### Goal, Principles, and Classification

- **Goal**: Ship one universal `plugins/ida` plugin (always-on base layer plus additive [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md) Serious persona) running the unified two-Ida chain across every surface (retiring `telegram-ida`): twin opens **Argument** with what was asked and returns cited **Argument** only; face Ida receipt-checks it, drafts the concise executive **Summary** under `ida:rewrite` and the active surface's fold rule citing Step 8's clean `(hearsay-<8hex>)` handle, and verifies **only `Summary`** via 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (retaining both handles on delivery across console, GUI, and Telegram, with [`SURFACE-INIT.md`](../../SURFACE-INIT.md) acting as a strict subset of `ida.md`).
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates Serious-persona, `/nope`, `ida-telegram` instructions, and `SURFACE-INIT.md` verification contracts, retires `agents/summary-checker.{md,agy.yaml}` and `plugins/ida-telegram/agents/telegram-ida.md`, and consolidates `plugins/ida`. Zero universal axiom edits and zero hook changes.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Agent hand-offs in `agents/ida.md`, user-facing **Summary** delivery (console, GUI, Telegram, `"Who you are"`), `/nope` redos, and `SURFACE-INIT.md` 4-lens checks.
  - **Surface**: `plugins/ida/agents/ida.md`, `plugins/ida/skills/{rewrite,nope}/SKILL.md`, `plugins/ida-telegram/instructions/instructions.md`, and `SURFACE-INIT.md`.
  - **Scope**: Serious-persona sessions, `/nope`, `SURFACE-INIT.md` callers, and Telegram sends; tool-call results excluded.
  - **Lightest-first justification**: Retiring `telegram-ida` eliminates an extra subagent hop and unifies every surface on Summary-only 4-lens `hearsay_verify_claims` citing Step 8's RAM handle, backed mechanically by `plugins/ida`'s `PreToolUse` and root `Stop` hooks ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)).

## Considered Options

- **Option 1: Change nothing** -- Keeps a separate `telegram-ida` subagent path and leaves bundled `Summary + Argument` instructions causing user-reply bloat.
- **Option 2: Clarify or cut without citing Step 8's handle inside `Summary`** -- Drops unfolded **Argument** from `claims`, while concise absence summaries still fail `honest-epistemics` without raw search scope above the fold.
- **Option 3: Add multi-field wire parameters or keep `telegram-ida` solely for `<details>` fold checks** -- Rejected because `hearsay_verify_claims` resolves cited `(hearsay-<8hex>)` handles from RAM and `telegram://instructions` delivers Telegram's `<details>` formatting rules directly to Telegram sessions.
- **Option 4: Single `plugins/ida` plugin, ask-opening `Argument`, unified Summary-only 4-lens `hearsay_verify_claims` citing Step 8's `(hearsay-<8hex>)` handle across all surfaces (retiring `telegram-ida`), and `SURFACE-INIT.md` as a strict subset of `ida.md` (chosen)** -- Passes round 1 cleanly via RAM handle resolution with zero extra subagent hops on any surface.

## Decision Outcome

Chosen option: **Option 4**.

1. **Downward delegation & receipt checks ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md))**: Face Ida never answers directly; invokes `ida:reify` (applying its direct-execution exceptions for bare read-only questions and straightforward urgent in-session tasks, while always composing costly/irreversible runs per [ADR 0028](0028-pre-flight-fact-check-before-costly-runs.md) and count/scope checks before bulk deletes per [ADR 0023](0023-isolated-test-kb-and-bulk-delete-confirmation.md)); spawns an `ida:ida` twin asynchronously on a model suited to task complexity ([ADR 0013](0013-parallel-topic-grouped-delegation-fan-out.md), [ADR 0019](0019-subagent-mid-tier-default.md)) with task criteria (+ omissions and why) plus the verbatim ask as _evidence_; and sends a brief acknowledgement so the user stays unblocked. Both Idas run `hearsay_verify_claims(claims=...)` verbatim on every incoming agent message (**accept**, **reject** naming the defect, or **fix an obvious uncontroversial error and re-check**; tool-call results and send acknowledgements excluded).
2. **Unified upward `Argument` and `Summary` verification across every surface**:
   - Twin rejects non-Face-Ida requests, checks Ida's brief and every helper subagent return via `hearsay_verify_claims`, and returns cited **Argument** only -- opening with what was asked and its conclusion (`CORE.md`), plain-English domain ID glosses, and `{environment}`, `{version}`, `{repo}` on `"Who you are"` turns.
   - Face Ida receipt-checks **Argument**, drafts the concise executive **Summary** under `ida:rewrite` ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)) and the active surface's built-in fold wrapper (`telegram://instructions` on Telegram; `talking-to-the-user.md` on Claude and `agy`/OpenClaw) citing relied-on sources plus Step 8's clean `(hearsay-<8hex>)` handle below the fold ([ADR 0021](0021-ida-citations-below-the-fold.md); or inline under a length limit), passes **only `Summary`** to 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (refreshing Step 8 once if expired), and delivers verbatim retaining both `(hearsay-<8hex>)` handles (calling channel send tools directly on Telegram).
   - **Strict-subset floor (`SURFACE-INIT.md`)**: Single-agent sessions check incoming subagent messages with 3-lens `hearsay_verify_claims`, verify multi-step supporting **Argument** via 3-lens `hearsay_verify_claims` first to keep **Argument** out of chat, and run 4-lens `hearsay_verify_claims` on **only the user-facing `Summary`** (subagents return cited **Argument** only).
   - **Stops, outages, `/nope`, and `"Who you are"`**: Non-converging rejections stop cycling and report verbatim unresolved defects marked unchecked with no clean handle; outages after retry delegate face-value checking to a fresh `ida:hearsay` subagent (or in-session `hearsay` skill under `SURFACE-INIT.md`) marked unchecked with the verbatim error ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)). [`nope/SKILL.md`](../../plugins/ida/skills/nope/SKILL.md) and `"Who you are"` follow the same unified check.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Serious-persona sessions (`agents/ida.md`), `/nope` callers, Telegram sessions (`plugins/ida-telegram/instructions/instructions.md`), and `SURFACE-INIT.md` callers.
- **Delivery**: `build/build.py` and `build/clients/{claude,agy,openclaw}.py` build `agents/ida.md` and `skills/{rewrite,nope}/SKILL.md` into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`observed` via `make build`). `ida-telegram` serves `instructions/instructions.md` at MCP `initialize` and `telegram://instructions` (`observed` via `bun test`); `SURFACE-INIT.md` delivers on manual paste (`inferred`).
- **Leakage**: Base-layer sessions without `--agent ida:ida` / `--agent ida` and non-`ida:ida` subagents do not load `agents/ida.md`'s body (`read`); `SURFACE-INIT.md` explicitly scopes 4-lens `Summary` drafting to the root user-facing agent so subagents return **Argument** only.
- **Placement**: Keeping the two-Ida workflow in `agents/ida.md`, surface-agnostic executive briefing in `rewrite/SKILL.md`, Telegram fold rules in `plugins/ida-telegram/instructions/instructions.md`, and the strict-subset single-agent floor in `SURFACE-INIT.md` eliminates `telegram-ida` without cross-surface duplication.

### Consequences

- Good: every surface shares one Summary-only 4-lens verification flow with zero extra `telegram-ida` subagent hop, full **Argument** stays out of user chat, and `SURFACE-INIT.md` composes cleanly under `agents/ida.md`.
- Bad: expired short-TTL Step-8 handles require one Step-8 refresh before Step 10, ask-coverage relies on twin's stated ask inside **Argument**, and Telegram `<details>` formatting relies on the root agent following `telegram://instructions` rather than a separate sender subagent.
- **What would show this decision wrong**: Step 10 calls omitting Step 8's handle or prepending unfolded **Argument** into `claims`, single-agent replies dumping full **Argument** into chat, Telegram sends omitting closed `<details>` folds or leaking Telegram IDs into prose, or repeated rejection loops failing to terminate.

## History

- **2026-12-25 to 2026-12-28**: Established the mode-free two-Ida receipt-checking chain (`d6b8a1935`, `7d40d1ffd`), loop stops, `"Who you are"` routing, `/nope` fresh-twin redos, outage warnings ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)), and face-Ida **Summary** authorship with non-author checking.
- **2026-12-31**: Consolidated into single `plugins/ida` plugin and retired `summary-checker` for console 4-lens `hearsay_verify_claims` while keeping `telegram-ida` on Telegram.
- **2027-01-02 (earlier)**: Specified ask-opening **Argument** and Summary-only console 4-lens checks citing Step 2's handle.
- **2027-01-02**: Retired `telegram-ida`, unified Summary-only 4-lens `hearsay_verify_claims` across console, GUI, and Telegram (moving Telegram fold rules to `telegram://instructions`), added async twin acknowledgement, and aligned `SURFACE-INIT.md` as a strict subset of `agents/ida.md`.
