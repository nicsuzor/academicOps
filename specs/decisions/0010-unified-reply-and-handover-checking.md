---
status: superseded
date: 2026-12-24
decision-makers: framework maintainers
superseded-by:
  - 0027-ida-hooks-outbound-claim-check.md
supersedes:
  - 0006-telegram-claim-check-ask-resolution.md
---

# Align Telegram Claim-Check Adapter to the Claims-Only Contract

## Context and Problem Statement

`plugins/ida-telegram`'s outbound Rich Message check had drifted from the claim checker's `claims`-only caller contract ([nicsuzor/academicOps#3951](https://github.com/nicsuzor/academicOps/issues/3951), [nicsuzor/academicOps#3952](https://github.com/nicsuzor/academicOps/issues/3952)): `checkClaimsBeforeSend` posted `{ ask, claims }` to `${HEARSAY_URL}/adjudicate` and threw on non-verdict responses, retained [ADR 0006](0006-telegram-claim-check-ask-resolution.md)'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts.json` machinery, and returned `null` when `HEARSAY_URL` was unset so unconfigured instances skipped pre-send checking silently. Meanwhile, `edit_message` modified outbound Rich Messages without running a pre-send check. How should `plugins/ida-telegram` align its outbound Rich Message check with the claim checker's `claims`-only contract and eliminate silent unconfigured skips?

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida-telegram`'s `send_rich_message` pre-send gate to the claim checker's `claims`-only contract, fail visibly when `HEARSAY_URL` is unset, and delete `0006`'s obsolete `ask`, `proactive`, and `inbound_prompts` machinery.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- updates the pre-send transport mechanism holding `send_rich_message` to the claim check and supersedes [ADR 0006](0006-telegram-claim-check-ask-resolution.md), with zero edits to universal axioms under `plugins/crew/rules/`. Aligning existing adapter code and removing dead state is the lightest change that closes the wire crash and silent-skip bypass without adding hooks or fallback routes (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves `send_rich_message` posting `ask` and crashing on `claims`-only responses, skipping checks silently when `HEARSAY_URL` is unset, and carrying dead `0006` state and parameters.
- **Option 2: Clarify or cut documentation text only** -- Updates docs without fixing `plugins/ida-telegram` code, leaving runtime crashes, silent skips, and unused `0006` storage intact.
- **Option 3: Align `send_rich_message` to the `claims`-only contract, fail visibly when `HEARSAY_URL` is unset, and remove `0006` machinery (chosen)** -- Deletes `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts` code, checks `{ claims: draft }` against `${HEARSAY_URL}/adjudicate`, throws visibly when `HEARSAY_URL` is unset, and leaves further `plugins/ida-telegram` work (`edit_message` and Telegram outage routing) out of scope under the owner's 2026-12-25 ruling.

## Decision Outcome

Chosen option: **Option 3**, because it restores wire compatibility with the claim checker by subtraction and replaces a silent unconfigured bypass with an explicit configuration error.

### Adapter Contract and Scope Boundaries

1. **Remove `0006` machinery**: `ask` and `proactive` parameters, `resolveClaimCheckAsk`, and `inbound_prompts.json` / `inboundPrompt` persistence are removed from `plugins/ida-telegram/src/core/channel-core.ts`, `plugins/ida-telegram/src/store.ts`, `plugins/ida-telegram/src/mcp/server.ts`, `plugins/ida-telegram/src/mcp/tools.ts`, and `plugins/ida-telegram/test/claim-check.test.ts`. For `ida-telegram`, this replaces [ADR 0001](0001-proven-hearsay-checks-on-handbacks.md)'s clauses passing the inbound prompt as `ask` and gating the check on `"when enabled"`; the rest of `0001` remains in force where not superseded by [ADR 0017](0017-two-ida-receipt-checking-chain.md).
2. **`claims`-only `send_rich_message` gate**: `sendRichMessage` and `checkClaimsBeforeSend` (`plugins/ida-telegram/src/core/channel-core.ts`) post `{ claims: draft }` (extracting full Rich Message text including collapsed `<details>` sections) to `${HEARSAY_URL}/adjudicate` per the claim checker's caller contract. Only a clean result (`clean: true`, `incomplete: false`, zero module objections) sends; gaps, objections, or rejected input return unsent; HTTP errors, timeouts, incomplete checks, or unrecognised responses throw and send nothing.
3. **Fail visibly when `HEARSAY_URL` is unset**: `checkClaimsBeforeSend` throws an explicit configuration error when normalized `hearsayUrl` (`plugins/ida-telegram/src/config.ts`) is unset or whitespace-only, documented in `INSTALL.md`, `README.md`, and `plugins/ida-telegram/README.md`.
4. **Telegram scope freeze and non-Telegram outage boundary**: Under the owner's 2026-12-25 ruling scoping `plugins/ida-telegram` out of further work, `edit_message` stays as built on `dev` (unchecked by `channel-core.ts`, and denied in `plugins/ida-telegram/agents/telegram-ida.md`), and `send_rich_message`'s fail-closed outage handling stays unchanged. Non-Telegram `ida` and `/nope` follow the owner's 2026-12-26 ruling in [ADR 0017](0017-two-ida-receipt-checking-chain.md): when the claim check cannot run, deliver the answer clearly marked unchecked with the tool's verbatim error or a no-tool statement and no clean handle ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) subsequently narrowed `plugins/crew/rules/none/halt-on-failure.md` to check, guard, or permission refusals).

### Delivery, Leakage, and Placement

- **Audience**: The primary Telegram sender (`telegram-ida`) invoking `send_rich_message` on Claude Code (`clients = ["claude"]` in `build/marketplace.toml`) and operators configuring `HEARSAY_URL`.
- **Delivery**: Adapter code in `plugins/ida-telegram/src/` (`read`; `observed` in unit tests and stubbed Bot API verification; live Telegram runtime `inferred`); MCP `tools/list` exposes tools only on the primary instance and refuses `tools/call` elsewhere (`read`: `plugins/ida-telegram/src/mcp/server.ts`); `plugins/ida-telegram/agents/telegram-ida.md` ships in `ida-telegram-claude` (`read`: `build/clients/claude.py`); `INSTALL.md`, `README.md`, and `plugins/ida-telegram/README.md` document `HEARSAY_URL` for installers (`read`).
- **Leakage**: Non-primary Claude Code instances receive zero Telegram tools (`telegram-ida.md` is inert without them), and `agy` and OpenClaw build nothing from `ida-telegram`.
- **Placement**: Keeping the contract change inside `plugins/ida-telegram` reaches every `send_rich_message` call without touching `plugins/crew/rules/` or duplicating the claim checker's specification. Other outbound Telegram tools (`send_message_draft`, `ask_user`, `send_widget`, media captions, `send_poll`) remain instruction-governed rather than transport-gated.

### Consequences

- Good, because `send_rich_message` matches the claim checker's `claims`-only response shape, deletes unused `0006` state and parameters, and fails visibly instead of skipping silently when `HEARSAY_URL` is unset.
- Bad, because `HEARSAY_URL` is mandatory for every `send_rich_message` call, and removing `0006`'s `proactive` parameter drops the adapter's mechanical refusal of proactive sends lacking a named standing instruction (leaving `telegram-ida`'s instruction check in `plugins/ida-telegram/agents/telegram-ida.md`).
- Bad, because `edit_message`, Telegram outage-report routing, and non-`send_rich_message` outbound Telegram tools remain outside transport gating while `plugins/ida-telegram` is scoped out of further work.
- **What would show this decision wrong**: `send_rich_message` rejecting valid `claims`-only responses, silently sending when `HEARSAY_URL` is unset, or retaining `0006`'s `ask`, `proactive`, or `inbound_prompts` machinery.

## History

- **2026-12-23**: Initial wider draft (`9404a28a0`, source of the retained filename) proposed superseding `0001`, adding `Checked:` receipts, and defining a two-layer worker handover check; narrowed per `#3952` strictly to `plugins/ida-telegram`'s `claims`-only adapter superseding `0006`.
- **2026-12-24**: Built `send_rich_message` `claims`-only alignment, `0006` removal, and visible `HEARSAY_URL`-unset failure (`25819dc13`, `4f4760b1f`), holding `edit_message`.
- **2026-12-25**: Removed the mistaken owner-reservation label on checker-down handling ([ADR 0008](0008-reserved-decisions-reach-the-user-once.md)) and recorded the owner's ruling scoping `plugins/ida-telegram` out of further changes.
- **2026-12-26**: Recorded the owner's superseding non-Telegram `ida` and `/nope` checker-unavailable ruling (unchecked delivery with verbatim error or no-tool statement and no clean handle, governed by [ADR 0017](0017-two-ida-receipt-checking-chain.md); `halt-on-failure` later narrowed by [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)).
