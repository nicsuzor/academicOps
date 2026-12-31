---
status: accepted
date: 2026-12-31
decision-makers: framework maintainers
---

# Two-Ida Receipt Checking, Face Ida Summary Authoring, and 4-Lens Summary Verification

## Context and Problem Statement

Every agent-to-agent hand-off and every user-facing summary on interactive surfaces shares one failure class: an author certifying its own work misses unsupported claims, dropped constraints, bloat, and cold-reader gaps. The rule stops at tool-call results (tools do not testify, so the calling agent ends the chain) and at single-agent base-layer sessions that do not invoke the two-Ida Serious persona (which rely on the base layer's outbound hook and single-agent claim checks rather than twin delegation).

Previously, `academicOps` split this architecture across four universal plugins (`crew`, `ida`, `ida-hooks`, `tools`) and maintained a separate read-only `ida:summary-checker` subagent on console surfaces to check face Ida's **Summary** after the twin returned its **Argument**. Maintaining four plugins created install and cross-plugin coupling friction, while spawning `summary-checker` on every console reply added an extra subagent hop and duplicated the claim-checking service's own `summary` evaluation lens.

On 2026-12-31, the owner directed collapsing `academicOps` v3 into one universal `plugins/ida` plugin (always-on base layer plus additive `agents/ida.md` Serious persona, keeping Claude-only channel plugins separate) and retiring `agents/summary-checker.{md,agy.yaml}` in favor of 4-lens `hearsay_verify_claims` on console/non-Telegram surfaces while keeping `ida-telegram:telegram-ida` on Telegram.

### Goal, Principles, and Classification

- **Goal**: Ship one universal `plugins/ida` plugin whose additive `agents/ida.md` Serious persona runs the two-Ida receipt-checking chain (twin returns cited **Argument** only; face Ida checks it on receipt and authors **Summary** under `ida:rewrite`) and verifies **Summary** before delivery through an independent non-author check: 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` citing `(hearsay-<8hex>)` on console/non-Telegram surfaces, and `ida-telegram:telegram-ida` on Telegram.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- updates the Serious-persona verification chain, retires `agents/summary-checker.{md,agy.yaml}`, and consolidates base-layer and Serious-persona instructions into `plugins/ida`. No universal axiom text is modified.
- **Enforcement review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md))**:
  - **Trigger**: Agent-to-agent hand-offs inside `agents/ida.md` (Ida -> twin, subagent -> twin, twin -> Ida), user-facing **Summary** delivery on console and Telegram, and `/nope` redos.
  - **Surface**: `plugins/ida/agents/ida.md`, `plugins/ida/skills/{rewrite,nope}/SKILL.md`, and `plugins/ida-telegram/agents/telegram-ida.md`.
  - **Scope**: Serious-persona interactive sessions (`agents/ida.md`), `/nope` callers, and Telegram channel delivery; tool-call results (including a sender's post acknowledgement) are excluded.
  - **Lightest-first justification**: The two-Ida chain and 4-lens summary check stay instruction-driven in `plugins/ida/agents/ida.md` and `plugins/ida/skills/nope/SKILL.md` (with zero hook-side prose parsing); mechanical outbound fallback enforcement lives in `plugins/ida`'s root-only hooks ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)), which fast-path past turns already verified by a clean 4-lens `verify_claims`.

## Considered Options

- **Option 1: Change nothing** -- Keeps four separate universal plugins (`crew`, `ida`, `ida-hooks`, `tools`) and the extra `ida:summary-checker` subagent hop on every console reply.
- **Option 2: Clarify or cut existing text only** -- Slims `summary-checker.md` and `ida.md` prompts without eliminating the redundant console subagent hop or plugin fragmentation.
- **Option 3: Retire both `summary-checker` and `ida-telegram:telegram-ida` in favor of 4-lens `hearsay_verify_claims` everywhere** -- Wider rule, rejected because `telegram-ida` enforces Telegram-specific single-sender isolation, send authorization, and collapsed `<details>` formatting/routing that the claim-checking service does not own.
- **Option 4: Consolidate into single `plugins/ida` (base layer + additive `agents/ida.md`), retire `summary-checker` for 4-lens `hearsay_verify_claims` on console, and keep `telegram-ida` on Telegram (chosen)** -- Removes an extra console subagent hop and three redundant plugin boundaries while keeping independent non-author summary verification on every surface.

## Decision Outcome

Chosen option: **Option 4**.

### Plugin Architecture (Base Layer vs Serious Persona)

- **`plugins/ida`** is the single universal framework plugin (built for Claude Code, Cowork, `agy`, and OpenClaw). It ships the always-on base layer (universal axioms under `plugins/ida/rules/`, trimmed `CORE.md`, all 27 skills, user-facing reply rules per [ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md), and root-only hooks per [ADR 0027](0027-ida-hooks-outbound-claim-check.md)) alongside the additive `plugins/ida/agents/ida.md` Serious persona (opt-in per session via `--agent ida:ida` on Claude Code or `--agent ida` on `agy`).
- **Channel plugins stay separate**: Claude-only `plugins/ida-telegram` and `plugins/telegram-group-channel` remain standalone plugins.
- **`agents/summary-checker.{md,agy.yaml}` is retired**: deleted from `plugins/ida/agents/`.

### Going Down

- Face Ida runs `/reify` for multi-step, recurring, or tracked work (always including the pre-flight fact check before costly or irreversible runs; skipping composition for single lookups, specific directed actions, or urgent in-session requests) and sends `Twin hand-off from Ida:` with task requirements and acceptance criteria (explicitly noting anything left out and why, plus read-only count/scope checks before bulk permanent deletions per [ADR 0023](0023-isolated-test-kb-and-bulk-delete-confirmation.md)) and the user's verbatim request attached strictly as _evidence_.
- One twin per message or subject ([ADR 0013](0013-parallel-topic-grouped-delegation-fan-out.md)); fresh twin on `mid-tier` (or `flagship` for hard judgment; never `fast` or `inherit`) for each new unrelated turn ([ADR 0019](0019-subagent-mid-tier-default.md)); same-subject follow-ups and rejected handbacks return to the holding twin; `/nope` spawns a fresh twin.
- The twin runs `hearsay_verify_claims(claims=...)` verbatim on Ida's hand-off on receipt before starting subject work, executes with native harness tools, built-in subagents, skills, and workflows from `plugins/ida/skills/` (fanning independent topics out concurrently and running dependent steps sequentially), and runs `hearsay_verify_claims(claims=...)` verbatim on every incoming subagent message on receipt ([ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md)).
- On every claim check, a checker has strictly three actions: **accept**, **reject** (send back naming the exact defect), or **fix an obvious uncontroversial error and re-check until clean**. Tool-call results -- including a channel sender's post acknowledgement -- are not agent messages and are never hearsay-checked.

### Coming Up and Summary Verification

1. **Twin returns `Argument` only**: after every in-session subagent passes verbatim receipt checking, the twin returns its full cited **Argument** (primary sources, plain-language names for every cited ID per [ADR 0024](0024-restore-self-contained-replies-in-ida-rewrite.md), checked queries and truncation bounds, unchecked sources, source-stated caveats, standing labels, exact actor attribution, requested verbatim review verdicts, clean `hearsay-<8hex>` handles, and session facts on `"Who you are"` turns). It drafts no **Summary**.
2. **Face Ida checks `Argument` on receipt**: runs `hearsay_verify_claims(claims=...)` verbatim (default modules, no `ask`) on the twin's **Argument**, rejecting incomplete, objected, or unresolved-handle handbacks back to the twin.
3. **Face Ida writes `Summary`**: reloads `ida:rewrite` fresh each round and writes the concise, bottom-line-first, cold-readable **Summary** herself, with citations below the fold ([ADR 0021](0021-ida-citations-below-the-fold.md)).
4. **Non-author summary check before delivery**:
   - **Console / non-Telegram surfaces**: face Ida runs 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` on the drafted **Summary** against the checked **Argument** and user ask, and cites the returned clean `(hearsay-<8hex>)` handle on the delivered reply. On root `Stop`, `plugins/ida`'s outbound hook detects this clean 4-lens result (with no subsequent tool call in the turn) and skips duplicate `/adjudicate` ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)).
   - **Telegram**: face Ida hands `ida-telegram:telegram-ida` the exact Telegram tool calls and arguments (**Summary** only, carrying face Ida's clean `hearsay-<8hex>` handle), the user's ask, and twin's checked **Argument**. `telegram-ida` checks send authorization, fairness, succinctness, cold-readability, and channel formatting/folds, then posts **only the message**, **only if it passes**.
5. **No loops and unchecked fallback**: on rejection, face Ida revises **Summary** against the checked **Argument** and resubmits. If the **Summary** keeps failing without converging, she stops looping and reports the exact unresolved defects verbatim with no clean handle (on Telegram, via `telegram-ida`). When `hearsay_verify_claims` cannot run (broken, unreachable, timed out, incomplete after one retry, or unavailable), the chain verifies by reading and delivers clearly marked unchecked with the verbatim error (or no-tool notice) and no clean handle.
6. **`/nope`** (`plugins/ida/skills/nope/SKILL.md`): routes redos through a fresh twin/worker returning a fresh cited **Argument**; the caller receipt-checks **Argument** via `hearsay_verify_claims`, writes **Summary** under `ida:rewrite`, and verifies **Summary** via 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` citing `(hearsay-<8hex>)` on console/non-Telegram surfaces or `ida-telegram:telegram-ida` on Telegram.

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Interactive Serious-persona sessions (`agents/ida.md`: face Ida and her twin), `/nope` callers, and Telegram sessions using `ida-telegram:telegram-ida`.
- **Delivery**:
  - Existing build adapters (`build/build.py`, `build/clients/{claude,agy,openclaw}.py`, `build/marketplace.py`, `read`) build `plugins/ida/agents/ida.md` and `plugins/ida/skills/{rewrite,nope}/SKILL.md` into `dist/ida-{claude,agy,openclaw}`, `dist/cowork/ida` (Claude), `dist/openclaw/ida` (OpenClaw), and `dist/plugins/ida` (Antigravity `agy` via `generate_agy_dist`; `agy` strips `ida:` prefixes); consolidated Wave 2 file layout and runtime loading are `inferred` until built and observed.
  - `plugins/ida-telegram/{instructions/instructions.md,agents/telegram-ida.md}` build for Claude Code only (`read`).
  - `agents/summary-checker.{md,agy.yaml}` is deleted so it ships to zero distributions (`inferred` until built and observed).
- **Leakage**: Sessions using the `plugins/ida` base layer without selecting `agents/ida.md` do not load the two-Ida Serious persona body (only its agent metadata/description is registered in the plugin; `read`). Subagents spawned by the twin do not load `agents/ida.md` unless explicitly spawned as `ida:ida`. `ida-telegram` ships only to Claude Code Telegram surfaces.
- **Placement**: Placing `agents/ida.md` as an additive persona inside the single universal `plugins/ida` plugin eliminates multi-plugin install skew while keeping base-layer sessions lightweight; replacing `summary-checker` with 4-lens `hearsay_verify_claims` removes an extra console subagent hop while keeping non-author verification in the claim-checking service (and retaining `telegram-ida` where channel send isolation is required).

### Consequences

- Good: users install one universal `plugins/ida` plugin and opt into the additive Serious persona per session without losing rules, skills, reply style, or hooks in base-layer sessions.
- Good: console summaries drop one subagent hop while gaining deterministic 4-lens (`logic`, `hearsay`, `axioms`, `summary`) verification with an auditable `(hearsay-<8hex>)` handle and zero duplicate `Stop` hook adjudication ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)).
- Good: `telegram-ida` remains the sole Telegram sender, never posts raw **Argument** or failing summaries, and persistent failures surface verbatim instead of looping.
- Bad: console summary verification now depends on the claim-checking service's `summary` module being reachable (falling back to read-checking marked unchecked on outage), and Serious-persona adherence remains voluntary where `agents/ida.md` is not selected.
- **What would show this decision wrong**: twins still drafting **Summary**; console Serious-persona replies delivered without a clean 4-lens `(hearsay-<8hex>)` handle (or unchecked notice on outage); Telegram sends bypassing `telegram-ida` or posting raw **Argument**; retired `summary-checker` still referenced or built; or repeated rejections looping.

## History

- **2026-12-25**: Replaced sender self-checks and the retired dual-mode plan with one mode-free two-Ida receipt-checking chain (`d6b8a1935` -> `7d40d1ffd`), removing hearsay exclusions from other agents, rewriting cross-plugin clauses functionally ([ADR 0015](0015-reference-instructions-by-function.md)), and adding downward `verify_claims`, three checker actions, per-turn twin concurrency, in-session subagent completion waits, and verbatim review-verdict exemptions.
- **2026-12-26**: Added prerequisite tool-lookup ordering, the two-step plain-prose ambiguity protocol, delegated-ask/role receipt fidelity, non-converging loop stops, `"Who you are"` twin routing, single-home `rewrite/SKILL.md` reply style, `/nope` fresh-twin redo routing with `agy` prefix stripping, and unchecked-warning delivery when `verify_claims` cannot run ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)).
- **2026-12-28**: Moved user-facing **Summary** authorship from the twin (which returned **Argument** only) to face Ida, added a separate summary check (`ida-telegram:telegram-ida` on Telegram; `ida:summary-checker` on console), aligned `/nope`, and required reporting persistent summary-check failures rather than looping.
- **2026-12-31**: Consolidated into one universal `plugins/ida` plugin (always-on base layer plus additive `agents/ida.md` Serious persona, keeping Claude-only channel plugins separate), retired `agents/summary-checker.{md,agy.yaml}` in favor of 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` citing `(hearsay-<8hex>)` on console/non-Telegram surfaces while keeping `ida-telegram:telegram-ida` on Telegram, and aligned `/nope`.
