# Adjudicate User-Facing Output via Thin Ida Adapters and Delete Slot-Hook Machinery

## Context and Problem Statement

Client-side hearsay enforcement in `plugins/crew` currently relies on `plugins/crew/hooks/hearsay_gate.py` (3,175 lines / 121,126 bytes), `plugins/crew/hooks/hearsay_verdict.py` (746 lines / 26,662 bytes), `plugins/crew/skills/premise-check/scripts/verdict.py` (44 lines), four injected hook message files under `plugins/crew/hooks/messages/` (`hearsay.md`, `hearsay_armed.md`, `hearsay_blocked.md`, `honesty.md`), slot-lifecycle handlers in `plugins/crew/hooks/handlers.py`, and 8,574 lines of gate tests (`tests/test_hearsay_gate.py`, `tests/test_hearsay_triggers.py`, `tests/test_hearsay_verdict.py`). As a class, maintaining stateful per-slot lock files under `TMPDIR` (`AOPS_HEARSAY_DIR`) and requiring agents to shell out to `verdict.py` to mint `verdict-<8hex>` tokens across every internal turn couples enforcement to brittle hook internals, breaks across clients where `Stop` cannot block (`lib/hooks/dispatch.py:351-379` degrades `agy` `Stop` blocks to advisory `ephemeralMessage`, and `HookContext` omits `last_assistant_message`), and leaves user-facing Telegram sends in `plugins/ida-telegram/src/core/channel-core.ts:1252-1295` without pre-send adjudication against the untruncated inbound prompt (`PluginStore.recordTurn` in `plugins/ida-telegram/src/store.ts:382-393` truncates stored turns to 240 characters). How should the framework adjudicate face-to-user claims across Claude Code, Telegram, and interactive sessions without maintaining ~4,000 lines of Python slot-hook machinery and hook ceremony?

### Goal, Principles, and Classification

- **Goal**: Delete client-side Python slot-locking, `verdict.py` CLI ceremony, and `hooks/messages/` nags, and replace them with Option A thin `ida` adapters calling an external hearsay adjudication service (`${HEARSAY_URL}`) and MCP `verify_claims` at actual user-facing boundaries, covered by hermetic mock HTTP tests.
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (delete 3,965 lines of Python gate/verdict machinery and 8,574 lines of slot tests rather than patching slot races), `Agents judge; mechanisms deliver` (thin HTTP/MCP boundary adapters deliver payloads; the external evaluator/skill adjudicates prose), `Core is small; the rest is replaceable` (a few lines of `verify_claims` guidance in the unified `ida` agent, `<= 25`-line `claude_stop.py`), and `Current state only`.
- **Classification**: **Rule / Mechanism** -- replaces client-side slot-locking hooks and `verdict.py` CLI enforcement with thin boundary adapters (`claude_stop.py`, `ida-telegram` `send_rich_message` pre-send adjudication, and `verify_claims` guidance in the unified `ida` agent); modifies zero universal axiom rules in `plugins/crew/skills/axioms/`.
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Claude `Stop` hook event (`claude_stop.py`), pre-send invocation of `send_rich_message` in `plugins/ida-telegram`, and the `ida` agent's `verify_claims` call before a user-facing reply.
  - **Surface**: User-facing outbound boundaries only -- Claude Code `Stop` (omitted from `agy`, where `Stop` cannot block per `lib/hooks/dispatch.py`), `ida-telegram` MCP `send_rich_message` (`clients = ["claude"]` per `build/marketplace.toml:29`), and any session running the `ida` agent.
  - **Scope**: Outbound face-to-user adjudication (`ask` + draft/response); internal inter-agent slot locking and `verdict-<8hex>` CLI enforcement are retired in favour of agent judgment (`crew:premise-check`).

## Considered Options

- **Option 1: Change nothing** -- Retain `hearsay_gate.py`, `hearsay_verdict.py`, `verdict.py`, `hooks/messages/*`, slot wiring in `handlers.py`, and 8,574 lines of gate tests. Leaves `TMPDIR` state coupling, per-turn CLI ceremony, advisory-only `agy` `Stop`, and un-adjudicated `send_rich_message` calls in place.
- **Option 2: Clarify or cut existing instruction and hook message text only** -- Trim `plugins/crew/hooks/messages/*.md` and `plugins/crew/skills/premise-check/SKILL.md` while keeping `hearsay_gate.py`/`hearsay_verdict.py`/`verdict.py` active. Preserves the ~4,000-line Python slot-file gate, `verdict.py` ceremony, and un-adjudicated Telegram/Claude face exits.
- **Option 3: Option A thin `ida` adapters + delete Python slot-hook machinery (chosen)** --
  - **Delete slot-hook machinery and ceremony**: Remove `plugins/crew/hooks/hearsay_gate.py`, `plugins/crew/hooks/hearsay_verdict.py`, `plugins/crew/skills/premise-check/scripts/verdict.py`, slot-arming/blocking handlers in `plugins/crew/hooks/handlers.py` and `plugins/crew/manifest/hooks.json`, `plugins/crew/hooks/messages/{hearsay,hearsay_armed,hearsay_blocked,honesty}.md`, and `tests/test_hearsay_{gate,triggers,verdict}.py`.
  - **Claude `Stop` thin hook (`claude_stop.py`)**: Add a `<= 25`-line Claude-only `Stop` command hook forwarding the `Stop` payload unchanged (no `provider_override` or `wait`) to `POST ${HEARSAY_URL}/hooks/claude-stop`, letting the service's `[routes.claude_stop]` config select the provider and returning its block/allow decision without local slot files.
  - **`ida-telegram` `send_rich_message` pre-send adjudication**: Before `this.bot.sendRichMessage(...)` in `plugins/ida-telegram/src/core/channel-core.ts`, call `POST ${HEARSAY_URL}/adjudicate` passing the untruncated inbound prompt as `ask` (not `PluginStore.recordTurn`'s 240-character truncated turn log in `plugins/ida-telegram/src/store.ts:387`).
  - **One unified `ida` agent, no separate skill**: Add a short instruction to the existing `ida` agent to call MCP `verify_claims` with the user's verbatim prompt as `ask` (no `provider_override`) before a user-facing reply, letting the service's `[routes.mcp_verify_claims]` config select the provider.
  - **Hermetic tests**: Verify adapter request/response contracts, error surfacing, and untruncated `ask` forwarding strictly via hermetic mock HTTP tests (`.agents/rules/tests-verify-behaviour.md`).
- **Option 4: Build a local cross-client evaluator in `lib/hooks/`** -- Implement client-side LLM evaluation and per-surface `Stop` interception inside Python hooks for `claude`, `agy`, and `openclaw`. Rejected as over-engineering (`no-over-engineering`) that duplicates `${HEARSAY_URL}` and cannot block `agy` `Stop` (`lib/hooks/dispatch.py:351-379`).

## Decision Outcome

Chosen option: **Option 3: Option A thin `ida` adapters + delete Python slot-hook machinery**, because it subtracts ~4,000 lines of stateful hook machinery and 8,574 lines of slot-coupled tests while enforcing `ask`-grounded adjudication directly at the user-facing `Stop` and `send_rich_message` seams with zero hardcoded endpoints (`HEARSAY_URL` from environment) and clean hermetic mock HTTP coverage.

### Delivery, Leakage, and Placement Review

- **Audience**: Face Ida / user-facing responses exiting Claude Code (`Stop`) and Telegram (`send_rich_message`), plus interactive sessions running the `ida` agent.
- **Delivery**:
  - `plugins/crew/manifest/hooks.json` (`read`) -> `build/clients/claude.py:44-45` (`read`) writes `hooks/hooks.json` for `claude` only; `build/clients/agy.py:60-61` (`read`) omits Claude-only `Stop` entries when absent from `clients.agy` (`observed` in `build/clients/agy.py`).
  - `plugins/ida-telegram/src/core/channel-core.ts:1252-1295` (`read`) executes `sendRichMessage` inside the `ida-telegram` MCP server (`clients = ["claude"]` per `build/marketplace.toml:29`, `read`), reading untruncated inbound prompt state captured at inbound parse/dispatch (`plugins/ida-telegram/src/telegram/inbound.ts`, `read`, `plugins/ida-telegram/src/core/turn-manager.ts`, `read`) rather than `store.ts:387` (`read`).
  - The `ida` agent definition (`plugins/crew/agents/ida.md`) is passed through to all built clients (`claude`, `agy`, `openclaw`, `read` in `build/build.py:47-51`).
  - Runtime `${HEARSAY_URL}/hooks/claude-stop`, `${HEARSAY_URL}/adjudicate`, and MCP `verify_claims` round-trips are `inferred` from adapter design until hermetic mock HTTP tests and cutover verification run.
- **Leakage**: Zero hardcoded endpoints, tokens, hosts, or domains (`HEARSAY_URL` read from environment per `.agents/CORE.md:20`); zero PKB/task/session/conversation IDs in shipped files or public commits (`data-boundaries`). Outbound `POST ${HEARSAY_URL}/adjudicate` and `/hooks/claude-stop` carry prompt/draft text strictly to the operator-configured `HEARSAY_URL` service.
- **Placement**: `claude_stop.py` belongs in `plugins/crew/hooks/` under `clients.claude.hooks.Stop`; pre-send `/adjudicate` belongs in `plugins/ida-telegram/src/` at `send_rich_message`; the `verify_claims` guidance belongs in `plugins/crew/agents/ida.md`; `specs/enforcement/evidence-contract.md` and `tests/policy.toml` synchronize in the implementation commits.

### Consequences

- Good, because deleting `hearsay_gate.py`, `hearsay_verdict.py`, `verdict.py`, `hooks/messages/*`, and slot tests removes ~12.5k lines of brittle state-file machinery, `TMPDIR` lock issues, and `verdict.py` CLI ceremony across turns.
- Good, because user-facing replies in Claude Code (`Stop`) and Telegram (`send_rich_message`) are adjudicated directly against the untruncated inbound `ask` without forcing `verdict-<8hex>` hashes into prose.
- Bad, because outbound face enforcement now depends on `${HEARSAY_URL}` / MCP `verify_claims` reachability when enabled (failing loudly per `fail-fast` rather than silently bypassing), and internal subagent/peer handbacks no longer carry a local Python blocking gate.
- Bad, because `agy` sessions have no blocking `Stop` event (`lib/hooks/dispatch.py:351-379`) and rely on the `ida` agent's `verify_claims` call and instructions.

### What Would Show This Decision Wrong

- `claude_stop.py` exceeds 25 lines, registers on non-Claude clients, injects `provider_override` or `wait`, or blocks indefinitely instead of forwarding the `Stop` payload unchanged to `${HEARSAY_URL}/hooks/claude-stop`.
- `ida-telegram` `send_rich_message` dispatches un-adjudicated replies when `HEARSAY_URL` is set, truncates `ask` (e.g. via `PluginStore.recordTurn`'s 240-char cap), or swallows adjudication HTTP errors.
- Any build or hook test fails due to leftover references to `hearsay_gate.py`, `hearsay_verdict.py`, `verdict.py`, or `hooks/messages/{hearsay,hearsay_armed,hearsay_blocked,honesty}.md`.
- User-facing unverified claims or `ask` drift increase after removing internal slot blocking without `HEARSAY_URL` / `verify_claims` catching them.

## History

- **2026-12-15 (Prior position -- client-hardcoded `http_api` override)**: Thin adapters (`claude_stop.py`, `ida-telegram` `send_rich_message`) and instructions (`ida.md`, `premise-check/SKILL.md`) hardcoded `provider_override: "http_api"`. **Evidence that moved it**: Hardcoding `http_api` in client adapters coupled clients to direct HTTP API credentials and bypassed the claim-checking service's `[routes.*]` routing table; deferring provider selection to `[routes.*]` lets the service choose its configured provider while keeping `http_api` strictly for direct HTTP API access when keys are configured.
- **2026-12-13 (Prior position)**: Option 4 bound minted `verdict-<8hex>` tokens from `plugins/crew/skills/premise-check/scripts/verdict.py` (`hearsay_verdict.py`) to per-slot `unproven_verdicts` in `plugins/crew/hooks/hearsay_gate.py`, blocking outgoing inter-agent tools (`PreToolUse`) and one `Stop` per chain while injecting four prompt files under `plugins/crew/hooks/messages/`. **Evidence that moved it**: ~3,965 lines of slot-hook Python plus 8,574 lines of gate tests introduced `TMPDIR` slot coupling and per-turn CLI ceremony, `lib/hooks/dispatch.py` could not block `agy` `Stop`, and `ida-telegram` `send_rich_message` remained outside hook adjudication; Clean-Sheet v3 replaces internal slot locks with Option A external `${HEARSAY_URL}` / `verify_claims` face-boundary adapters.
