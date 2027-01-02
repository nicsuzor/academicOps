---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
supersedes: 0010-unified-reply-and-handover-checking.md
---

# Single `ida` Plugin with `SessionStart` and Prompt-Hydration Hooks Only (MCP Claim Checks Replace Outbound `hearsay_gate.py`)

## Context and Problem Statement

Earlier consolidations merged `plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools` into one universal `plugins/ida` plugin alongside standalone tracing plugins (`plugins/tracing_claude` and `plugins/tracing_agy`) and Claude-only Telegram plugins (`plugins/ida-telegram`, `plugins/telegram-group-channel`), while keeping `plugins/ida/hooks/hearsay_gate.py` (`PreToolUse` on outbound send tools and root `Stop` calling `POST ${HEARSAY_URL}/adjudicate`). With unified instruction-driven MCP `hearsay_verify_claims` checks now running across every surface ([ADR 0017](0017-two-ida-receipt-checking-chain.md)), keeping `hearsay_gate.py` duplicated claim checking, blocked interactive console turns for 14-29s on bare delegation acknowledgments that offer no conclusion or claim, and maintained a second HTTP `HEARSAY_URL` path absent from non-hook surfaces.

### Goal, Principles, and Classification

- **Goal**: Keep one universal `plugins/ida` plugin whose hooks handle only `SessionStart` (`plugins/ida/hooks/session_start.py`) and root-only PKB prompt hydration (`plugins/ida/hooks/hydrate.py`), retiring `plugins/ida/hooks/hearsay_gate.py` (`PreToolUse` and `Stop` `/adjudicate` hooks and `HEARSAY_URL` plugin settings) in favor of instruction-driven MCP `hearsay_verify_claims` checks across every surface.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Nothing certifies itself`, `Simple wins`, `Subtract before adding`, `Agents judge; mechanisms deliver`, `No fallbacks`, and `Current state only`.
- **Classification**: **`mechanism`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- removes `plugins/ida/hooks/hearsay_gate.py`, `PreToolUse`/`Stop` hook registrations in `plugins/ida/manifest/hooks.{claude,agy}.json`, and `hearsay_url` from `plugins/ida/manifest/plugin.json`.

## Considered Options

- **Option 1: Keep `plugins/ida/hooks/hearsay_gate.py` (`PreToolUse` and `Stop` HTTP `/adjudicate` hooks)** -- Duplicates MCP `hearsay_verify_claims`, adds 14-29s `Stop` latency and rejection loops on bare launch acknowledgments, and requires configuring a separate `HEARSAY_URL` HTTP setting on hook surfaces.
- **Option 2: Add async-handoff or acknowledgment heuristics inside `hearsay_gate.py`** -- Adds fragile hook-side transcript and prose heuristics while keeping duplicate HTTP configuration and code.
- **Option 3: Retire `hearsay_gate.py` and `HEARSAY_URL` from `plugins/ida`, keeping only `session_start.py` and root-only `hydrate.py` while relying on MCP `hearsay_verify_claims` instructions across all surfaces (chosen)** -- Eliminates duplicate outbound hook adjudication and turn-end blocking while keeping one MCP verification contract everywhere.

## Decision Outcome

Chosen option: **Option 3**.

1. **Single `plugins/ida` plugin with two native hooks (`session_start.py` and `hydrate.py`)**:
   - `plugins/ida` ships the 9 universal axioms (`plugins/ida/rules/`), trimmed [`plugins/ida/CORE.md`](../../plugins/ida/CORE.md) (tool and failure hygiene only), all 24 skills, additive [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md), built-in user-reply fold styles (`output-styles/talking-to-the-user.md` on Claude; `rules/talking-to-the-user.md` on `agy`/OpenClaw, excluded from `dist/ida-claude/rules/`), `plugins/ida/hooks/session_start.py`, and root-only `plugins/ida/hooks/hydrate.py` (`plugins/ida/hooks/_common.py`), with zero OpenClaw hooks (`hooks.openclaw.json` omitted).
   - `plugins/tracing_claude` and `plugins/tracing_agy` remain standalone passthrough OTel tracing plugins; `plugins/ida-telegram` and `plugins/telegram-group-channel` remain separate Claude-only channel plugins with zero in-process HTTP claim-checking (`ida-telegram` relies on MCP `hearsay_verify_claims` per [ADR 0017](0017-two-ida-receipt-checking-chain.md)).
2. **`hearsay_gate.py` and `HEARSAY_URL` retired**:
   - `plugins/ida/hooks/hearsay_gate.py` and the `PreToolUse` and `Stop` entries in `plugins/ida/manifest/hooks.claude.json` and `plugins/ida/manifest/hooks.agy.json` are removed.
   - `plugins/ida/manifest/plugin.json` `clients.claude.userConfig` exposes `pkb_mcp_url` (`PKB_MCP_URL`), `cf_access_client_id` (`CF_ACCESS_CLIENT_ID`), and `cf_access_client_secret` (`CF_ACCESS_CLIENT_SECRET`) with zero defaults or fallbacks (`apply_plugin_options` in `_common.py` reports conflicts at `SessionStart`). `cf_access_headers()` attaches `CF-Access-Client-Id` and `CF-Access-Client-Secret` to PKB hydration requests strictly when both variables are set.
   - All incoming agent-message checks and outgoing 4-lens user-facing `Summary` checks run exclusively through MCP `hearsay_verify_claims` (with bare acknowledgments offering no conclusion or claim exempted per [ADR 0017](0017-two-ida-receipt-checking-chain.md) and [`hearsay/SKILL.md`](../../plugins/ida/skills/hearsay/SKILL.md)).

### Delivery, Leakage, and Placement

- **Audience & delivery**: `build/build.py` packages `plugins/ida` into `dist/ida-claude`, `dist/ida-agy`, `dist/ida-openclaw`, `dist/cowork/ida`, `dist/openclaw/ida`, and `dist/plugins/ida` (`observed`).
- **Leakage & placement**: `is_agy_subagent` (`plugins/ida/hooks/_common.py`) isolates `agy` subagents during `PreInvocation` hydration; `plugins/ida-telegram` carries zero claim-check code.

### Consequences

- Good: eliminates 14-29s `Stop`-hook latency on bare delegation acknowledgments, removes 890+ lines of transcript-scraping hook code and `HEARSAY_URL` configuration, and unifies claim verification on MCP `hearsay_verify_claims` across hook and non-hook surfaces alike.
- Bad: base-layer single-agent sessions without `SURFACE-INIT.md` or `agents/ida.md` no longer have a mechanical `Stop` hook intercepting unchecked replies; outbound verification relies on loaded instructions (`agents/ida.md` or `SURFACE-INIT.md`).
- **What would show this decision wrong**: interactive sessions skipping required `hearsay_verify_claims` checks on substantive replies where instructions alone prove insufficient.

## History

- **2026-12-28**: Introduced standalone `plugins/ida-hooks`, `agy` `Stop`/subagent isolation, and removal of in-process claim-checking from `plugins/ida-telegram` (superseding [ADR 0010](0010-unified-reply-and-handover-checking.md)).
- **2026-12-31**: Collapsed `plugins/crew`, `plugins/ida`, `plugins/ida-hooks`, and `plugins/tools` into `plugins/ida` with root-only hooks, merged `userConfig`, `CF-Access-*` forwarding, 4-lens `verify_claims` fast-path, and zero OpenClaw hooks.
- **2027-01-01**: Split passive tracers into `plugins/tracing_claude` and `plugins/tracing_agy` and simplified `plugins/ida/hooks/` to native scripts (`session_start.py`, `hydrate.py`, `hearsay_gate.py`).
- **2027-01-02**: Retired `plugins/ida/hooks/hearsay_gate.py` (`PreToolUse`/`Stop` HTTP `/adjudicate` hooks) and `HEARSAY_URL` from `plugins/ida` so claim checking runs exclusively via MCP `hearsay_verify_claims` instructions across every surface.
