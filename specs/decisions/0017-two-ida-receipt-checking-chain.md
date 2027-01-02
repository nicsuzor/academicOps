---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Single `ida` Plugin and Unified Two-Ida Receipt-Checking Chain Across Surfaces

## Context and Problem Statement

Every agent-to-agent hand-off and user-facing summary on interactive surfaces shares one failure class: an author certifying its own work misses unsupported claims, dropped constraints, bloat, and cold-reader gaps. In addition, interactive delegation and single-string `hearsay_verify_claims(claims=...)` summary verification fail in three ways when ordering and input contracts are underspecified:

1. **Missing-handle absence bloat**: Passing a concise **Summary** without citing Step 8's clean `hearsay-<8hex>` receipt handle causes `logic`, `hearsay`, and `axioms` to reject absence/audit conclusions under `honest-epistemics`, forcing multi-round rewrites that inline raw search commands and untouched inventories above the fold.
2. **Bundled-Argdown layout rejections and chat bloat**: Prepending the user ask, workflow, and unfolded **Argument** above **Summary** inside `claims` (or telling single-agent sessions to include **Argument** inside their user-facing response) exposes raw internal sections directly to `summary` and leaks full arguments into user chat.
3. **Foreground delegation stalls on interactive turns**: Observed in 2027-01-02 multi-turn OpenTelemetry traces across Claude Code and `agy` Serious-persona sessions, placing `ida:reify` inside Face Ida before spawning twin blocked interactive user turns for 60-105s before delegation began (combining 45-60s of sequential workflow-store reads with subject lookups), and checking or gating bare launch acknowledgments stalled turn release even though bare acknowledgments advance no conclusion or claim.

Maintaining a separate `telegram-ida` sender subagent on Telegram or a duplicate HTTP `hearsay_gate.py` hook ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)) added redundant checking paths when `ida-telegram` already supplies Telegram formatting rules via `telegram://instructions` and every surface calls `hearsay_verify_claims` via MCP.

### Goal, Principles, and Classification

- **Goal**: Ship one universal `plugins/ida` plugin (always-on base layer plus additive [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md) Serious persona) running the unified, non-blocking two-Ida MCP checking chain across every surface (retiring `telegram-ida` and `hearsay_gate.py`): Face Ida delegates immediately in the background as her first action without pre-handoff lookups, gives a bare acknowledgment (offering no conclusion or claim, which needs no `hearsay_verify_claims` check), and yields the turn immediately; twin verifies the hand-off, runs `ida:reify` before subject work, and returns cited **Argument** only (opening with what was asked and its conclusion); Face Ida receipt-checks **Argument**, drafts the concise executive **Summary** under `ida:rewrite` and the active surface's fold rule citing Step 8's clean `(hearsay-<8hex>)` handle, and verifies **only `Summary`** via 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (with [`SURFACE-INIT.md`](../../SURFACE-INIT.md) acting as a strict subset of `ida.md`).
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates Serious-persona delegation/composition ordering, bare-acknowledgment carve-out across `hearsay/SKILL.md`, `ida.md`, and `SURFACE-INIT.md`, `/nope`, and `ida-telegram` instructions, retires `agents/summary-checker.{md,agy.yaml}` and `plugins/ida-telegram/agents/telegram-ida.md`, and pairs with [ADR 0027](0027-ida-hooks-outbound-claim-check.md)'s retirement of `hearsay_gate.py`.

## Considered Options

- **Option 1: Change nothing** -- Keeps a separate `telegram-ida` subagent path, duplicate `hearsay_gate.py` hook adjudication, bundled `Summary + Argument` bloat, and 60-105s pre-delegation stalls while Face Ida enumerates workflows before spawning twin.
- **Option 2: Keep `ida:reify` in Face Ida** -- Any multi-step ask still blocks Face Ida for 45-60s of sequential workflow-store reads before twin launches in the background.
- **Option 3: Add harness-specific parameter instructions or hook-level skip heuristics** -- Couples universal persona instructions to individual harness tool schemas and keeps redundant HTTP hook machinery ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)).
- **Option 4: Single `plugins/ida` plugin, immediate first-action background delegation with `ida:reify` moved to twin, bare-acknowledgment carve-out matching `hearsay/SKILL.md` (offering no conclusion or claim), unified Summary-only 4-lens MCP `hearsay_verify_claims` citing Step 8's `(hearsay-<8hex>)` handle across all surfaces, and `SURFACE-INIT.md` as a strict subset of `ida.md` (chosen)** -- Frees the user's turn immediately in harness-agnostic language while keeping workflow composition before execution and MCP verification on every claim-bearing message.

## Decision Outcome

Chosen option: **Option 4**.

1. **Immediate non-blocking downward delegation & bare-acknowledgment exception ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md), [`plugins/ida/skills/hearsay/SKILL.md`](../../plugins/ida/skills/hearsay/SKILL.md))**: Face Ida never answers directly and makes spawning (or messaging) twin asynchronously in the background her first action without looking anything up first, passing task context/scope (+ quoted user approvals/limits and omissions with reasons) plus the verbatim ask as _evidence_. As soon as the background launch or message call returns, Face Ida gives a bare acknowledgment (offering no conclusion or justification -- stating only what she herself just received or handed off) and ends her turn without waiting. Both Idas run `hearsay_verify_claims(claims=...)` verbatim on every incoming agent message (**accept**, **reject** naming the defect, or **fix an obvious uncontroversial error and re-check**); tool-call results (including send acknowledgements) and bare acknowledgments that offer no conclusion or claim need no check.
2. **Twin workflow composition and unified upward `Argument` / `Summary` verification across every surface**:
   - Twin rejects non-Face-Ida requests, checks Ida's brief and attached verbatim ask via `hearsay_verify_claims`, runs `ida:reify` to compose workflow steps and acceptance criteria before executing subject work (applying `ida:reify`'s direct-execution exceptions for bare read-only questions and straightforward urgent in-session requests, while always composing costly, irreversible, or bulk-delete operations), checks every helper subagent return verbatim via `hearsay_verify_claims`, and returns cited **Argument** only -- opening with what was asked and its conclusion (`CORE.md`), plain-English domain ID glosses, and `{environment}`, `{version}`, `{repo}` on `"Who you are"` turns.
   - Face Ida receipt-checks **Argument** (requiring clean support, what was asked, plain-English domain ID glosses, and full ask coverage; sending back on any gap), drafts the concise executive **Summary** under `ida:rewrite` ([ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md)) and the active surface's built-in fold wrapper (`telegram://instructions` on Telegram; `talking-to-the-user.md` on Claude and `agy`/OpenClaw) citing relied-on sources plus Step 8's clean `(hearsay-<8hex>)` handle below the fold ([ADR 0021](0021-ida-citations-below-the-fold.md); or inline under a length limit), passes **only `Summary`** to 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (refreshing Step 8 once if expired), and delivers verbatim retaining both `(hearsay-<8hex>)` handles (calling channel send tools directly on Telegram).
   - **Strict-subset floor (`SURFACE-INIT.md`)**: Single-agent sessions check incoming subagent messages with 3-lens `hearsay_verify_claims`, skip tool-call results and bare acknowledgments offering no conclusion or claim, verify multi-step supporting **Argument** via 3-lens `hearsay_verify_claims` first to keep **Argument** out of chat, and run 4-lens `hearsay_verify_claims` on **only the user-facing `Summary`** (subagents return cited **Argument** only).
   - **Stops, outages, `/nope`, and `"Who you are"`**: Non-converging rejections stop cycling and report verbatim unresolved defects marked unchecked with no clean handle; outages after retry delegate face-value checking to a fresh `ida:hearsay` subagent (or in-session `hearsay` skill under `SURFACE-INIT.md`) marked unchecked with the verbatim error ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)). [`nope/SKILL.md`](../../plugins/ida/skills/nope/SKILL.md) and `"Who you are"` follow the same unified check.

### Delivery, Leakage, and Placement

- **Audience & delivery**: `build/build.py` and `build/clients/{claude,agy,openclaw}.py` build `agents/ida.md` and `skills/{hearsay,rewrite,nope}/SKILL.md` into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`observed`). `ida-telegram` serves `instructions/instructions.md` at MCP `initialize` and `telegram://instructions` (`observed`); `SURFACE-INIT.md` delivers on manual paste (`inferred`).
- **Leakage & placement**: Base-layer sessions without `--agent ida:ida` / `--agent ida` and non-`ida:ida` subagents do not load `agents/ida.md`'s body; `SURFACE-INIT.md` scopes 4-lens `Summary` drafting to the root user-facing agent.

### Consequences

- Good: Face Ida delegates immediately in the background without pre-handoff lookups, bare launch acknowledgments return immediately with zero MCP or hook check latency, every surface shares one Summary-only 4-lens MCP verification flow, and instructions stay completely harness-agnostic.
- Bad: workflow composition runs inside twin rather than before twin spawns, and expired short-TTL Step-8 handles require one Step-8 refresh before Step 10.
- **What would show this decision wrong**: Face Ida blocking on lookups or foreground twin execution before yielding the turn, bare acknowledgments smuggling unchecked factual claims, twin skipping `ida:reify` on multi-step or costly asks, or Step 10 calls omitting Step 8's handle.

## History

- **2026-12-25 to 2026-12-28**: Established the mode-free two-Ida receipt-checking chain (`d6b8a1935`, `7d40d1ffd`), loop stops, `"Who you are"` routing, `/nope` fresh-twin redos, outage warnings ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)), and face-Ida **Summary** authorship with non-author checking.
- **2026-12-31**: Consolidated into single `plugins/ida` plugin and retired `summary-checker` for console 4-lens `hearsay_verify_claims` while keeping `telegram-ida` on Telegram.
- **2027-01-02**: Retired `telegram-ida` and `hearsay_gate.py` ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)), unified Summary-only 4-lens MCP `hearsay_verify_claims` across console, GUI, and Telegram, moved `ida:reify` back to twin so Face Ida delegates immediately in the background, exempted bare acknowledgments offering no conclusion or claim, and aligned `SURFACE-INIT.md` as a strict subset of `agents/ida.md`.
