---
status: proposed
date: 2026-12-23
decision-makers: framework maintainers
supersedes:
  - 0006-telegram-claim-check-ask-resolution.md
---

# Align Telegram Claim-Check Adapter to the Claims-Only Contract

## Context and Problem Statement

Governing issues: [nicsuzor/academicOps#3951](https://github.com/nicsuzor/academicOps/issues/3951) and [nicsuzor/academicOps#3952](https://github.com/nicsuzor/academicOps/issues/3952). This record supersedes [0006-telegram-claim-check-ask-resolution.md](0006-telegram-claim-check-ask-resolution.md).

As a class, `plugins/ida-telegram`'s outbound claim-check adapter no longer matches the claim checker's caller contract ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`):

- **Wire-contract mismatch (`ask` + verdicts vs `claims` only)**: `plugins/ida-telegram/src/core/channel-core.ts:1306-1387` posts `{ ask, claims }` to `${HEARSAY_URL}/adjudicate` and requires a `PASS`/`REVISE`/`FAIL` verdict (throwing on any unrecognised response at `channel-core.ts:1386`), leaving `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts.json` machinery in place even though the checker contract is `claims`-only.
- **Silent skip when unconfigured**: `plugins/ida-telegram/src/core/channel-core.ts:1312` returns `null` when `HEARSAY_URL` is unset, silently skipping pre-send checking.
- **Unchecked edit path**: `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) modifies outbound Rich Messages without running the same pre-send check as `send_rich_message` (`channel-core.ts:1389-1450`).

How should `plugins/ida-telegram` align its outbound Rich Message checking with the claim checker's `claims`-only caller contract and remove obsolete `0006` machinery?

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida-telegram`'s `send_rich_message` and `edit_message` adapter to the claim checker's `claims`-only objections-and-reference contract, fail visibly when `HEARSAY_URL` is unset, and delete `0006`'s obsolete `ask`, `proactive`, and `inbound_prompts` machinery.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **Transport-adapter alignment (`rule`-level review)** -- removes a silent `HEARSAY_URL`-unset bypass and aligns `plugins/ida-telegram` to the `claims`-only contract while superseding `0006`. Zero universal axioms under `plugins/crew/rules/` are changed.

## Considered Options

- **Option 1: Change nothing** -- Leaves `plugins/ida-telegram` sending `ask` and throwing on non-verdict responses at `channel-core.ts:1386`, silently skipping checking when `HEARSAY_URL` is unset at `channel-core.ts:1312`, leaving `edit_message` unchecked, and retaining obsolete `0006` `ask`/`proactive`/`inbound_prompts` storage and tool parameters.
- **Option 2: Clarify or cut existing text only** -- Updates documentation without changing `plugins/ida-telegram` code, leaving runtime crashes, the silent `HEARSAY_URL`-unset skip, the unchecked `edit_message` path, and unused `0006` state and parameters in place.
- **Option 3: Align `plugins/ida-telegram` to the `claims`-only contract, check `edit_message`, fail visibly when `HEARSAY_URL` is unset, and delete `0006` machinery (chosen)** -- Removes `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts` code, aligns `send_rich_message` and `edit_message` to the checker's own caller contract, and fails visibly when `HEARSAY_URL` is unset, while leaving checker-down behaviour open for owner decision.

## Decision Outcome

Chosen option: **Option 3**.

### Adapter Contract (`plugins/ida-telegram`)

1. **Remove `0006` machinery**:
   - Delete `0006`'s `ask` and `proactive` parameters, `resolveClaimCheckAsk` (`plugins/ida-telegram/src/core/channel-core.ts:1253-1298`), and `inbound_prompts.json` / `inboundPrompt` persistence and indexing (`plugins/ida-telegram/src/store.ts:70,94,108-161`, `plugins/ida-telegram/src/mcp/server.ts:109-119`, `plugins/ida-telegram/src/mcp/tools.ts`, `plugins/ida-telegram/src/core/channel-core.ts`).
2. **Align `send_rich_message` and `edit_message` to the `claims`-only contract**:
   - Call the claim checker per its own caller contract ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`) instead of restating wire parameters or response formats in this repository.
   - Run the same pre-send check on `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) as on `send_rich_message` (`plugins/ida-telegram/src/core/channel-core.ts:1389-1450`), returning checker objections unsent when present.
3. **Fail visibly when `HEARSAY_URL` is unset**:
   - Remove the silent skip (`if (!base) return null;`) at `plugins/ida-telegram/src/core/channel-core.ts:1312` so an unconfigured `HEARSAY_URL` fails loudly rather than sending unchecked.

### Open Question Reserved for the Owner: Checker-Down Behaviour

When the claim checker is unreachable or times out, existing repository text disagrees:

- **Deliver labelled as unchecked**: current behaviour in `plugins/ida/agents/ida.md` (the twin labels unchecked parts with their standing) and the `ida` plugin bullet of `specs/enforcement/evidence-contract.md`.
- **Withhold / fail closed**: current behaviour of the Telegram `send_rich_message` gate in `specs/enforcement/evidence-contract.md` (an HTTP error, timeout, or reply with no verdict fails the tool call and nothing is sent).

**No option is chosen here.** What an interactive agent or adapter does when the claim checker is down is reserved for the owner. Existing wording on that point stays untouched until the owner decides.

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: `plugins/ida-telegram` outbound `send_rich_message` and `edit_message` tool calls.
- **Surface**: `plugins/ida-telegram/src/core/channel-core.ts`, `plugins/ida-telegram/src/store.ts`, `plugins/ida-telegram/src/mcp/server.ts`, `plugins/ida-telegram/src/mcp/tools.ts`, and matching adapter docs (`plugins/ida-telegram/README.md`, `specs/enforcement/evidence-contract.md`). Zero edits to `plugins/crew/rules/`.
- **Scope**: Transport-adapter wire alignment only; domain steps and checker semantics stay in the claim checker's specification.
- **Lightest-first justification**: Aligning existing adapter code and deleting obsolete `0006` machinery is the smallest change that fixes the observed wire-contract crash (`channel-core.ts:1386`), silent `HEARSAY_URL`-unset skip (`channel-core.ts:1312`), and unchecked `edit_message` path (`channel-core.ts:290-320`).
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Removes the silent `HEARSAY_URL`-unset skip so a missing canonical checker URL fails loudly.

### Delivery, Leakage, and Placement Review

- **Audience**: The primary Telegram channel sender invoking `send_rich_message` and `edit_message` inside `plugins/ida-telegram`.
- **Delivery**:
  - `plugins/ida-telegram/src/core/channel-core.ts:290-320,1253-1450`, `plugins/ida-telegram/src/store.ts:70,94,108-161`, `plugins/ida-telegram/src/mcp/server.ts:109-119,239,254` (`isPrimary` guard), and `plugins/ida-telegram/src/mcp/tools.ts`: `read` in this repository (runtime dispatch `inferred` on `clients = ["claude"]`, `build/marketplace.toml:23-29`).
- **Leakage**: Non-primary instances receive no Telegram tools (`server.ts:239,254`). No private repository names, hostnames, domains, or internal IDs appear in this record or in the adapter contract.
- **Placement**: Keeping the contract change inside `plugins/ida-telegram` (`channel-core.ts`, `store.ts`, `server.ts`, `tools.ts`) reaches every `send_rich_message` and `edit_message` call without widening `plugins/crew/rules/` or duplicating the claim checker's specification.
- **Other outbound Telegram tools**: `send_message_draft` (`tools.ts:764`), `ask_user` (`tools.ts:56`), `send_widget` (`tools.ts:855`), media captions (`tools.ts:495-637`), and `send_poll` (`tools.ts:910`) remain instruction-governed only (not transport-gated in `channel-core.ts`).

### Consequences

- Good, because `plugins/ida-telegram` aligns with the claim checker's `claims`-only caller contract and stops throwing on non-verdict responses.
- Good, because deleting `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts.json` machinery removes unused state and parameters.
- Good, because `edit_message` receives the same pre-send check as `send_rich_message`, and an unset `HEARSAY_URL` fails visibly instead of skipping silently.
- Good, because the checker-down behaviour stays explicitly open for the owner rather than being pre-decided in this record.
- Bad, because `send_rich_message` and `edit_message` fail whenever `HEARSAY_URL` is unset, trading silent bypass for visible failure.
- Bad, because checker-down behaviour remains inconsistent between the `ida` plugin and the Telegram gate (both in `specs/enforcement/evidence-contract.md`) until the owner rules.
- Bad, because other outbound Telegram tools (`send_message_draft`, `ask_user`, `send_widget`, media captions, `send_poll`) remain instruction-governed rather than transport-gated.

### What Would Show This Decision Wrong

- `plugins/ida-telegram` rejects a valid response from the `claims`-only checker contract, retains `0006`'s `ask`, `proactive`, or `inbound_prompts` machinery, leaves `edit_message` unchecked, or silently skips checking when `HEARSAY_URL` is unset.
- Implementation commits resolve the reserved checker-down open question without an owner ruling.

## History

- **2026-12-23 (Prior draft at `9404a28a0`)**: The first proposed draft also proposed superseding `0001-proven-hearsay-checks-on-handbacks.md`, picking fail-closed checker-down behaviour, adding a visible `Checked:` receipt, scoped 60s/90s timeouts, and an anti-loop exemption, injecting checks into interactive workflow templates, and introducing a two-layer worker handover check (`release_task(done)` plus mandatory review by deliverable class). **Evidence that moved it**: Issue `#3952` and PR `#3962` review narrowed this record strictly to the `plugins/ida-telegram` `claims`-only adapter contract superseding `0006` only, kept `0001` in force, dropped the unrequested mechanisms and handover/review layers, and reserved checker-down behaviour as the owner's open question.
- **2026-12-24 (re-review of the narrowed record at `943096fc`, step 6)**: A fresh read-only reviewer briefed with the earlier REVISE ruled all four of its points answered, and gave **REVISE** on two blocking items. First, item 2 defers to the claim checker's caller contract, whose specification has interactive callers halt and report a checker outage, so following it settles the checker-down question this record reserves; the record should carve checker-down and incomplete-check handling out of item 2 and list the checker's own text as a third existing position. Second, the delivery and leakage check omits `plugins/ida-telegram/agents/telegram-ida.md` (the sending agent's own instructions), `INSTALL.md`'s description of `HEARSAY_URL` as optional, and the `tools/list` delivery path. Non-blocking: the dropped `ask` changes one clause of `0001`; "objections" should read "a clean result"; the class is `rule`; some cited line ranges have moved; the file name describes the earlier draft. The full verdict is on PR #3962. The record stays `proposed`.
