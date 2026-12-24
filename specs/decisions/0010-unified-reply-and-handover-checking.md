---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
supersedes:
  - 0006-telegram-claim-check-ask-resolution.md
---

# Align Telegram Claim-Check Adapter to the Claims-Only Contract

## Context and Problem Statement

Governing issues: [nicsuzor/academicOps#3951](https://github.com/nicsuzor/academicOps/issues/3951) and [nicsuzor/academicOps#3952](https://github.com/nicsuzor/academicOps/issues/3952). This record supersedes [0006-telegram-claim-check-ask-resolution.md](0006-telegram-claim-check-ask-resolution.md).

As a class, `plugins/ida-telegram`'s outbound claim-check adapter had drifted from the claim checker's caller contract ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`):

- **Wire-contract mismatch (`ask` + verdicts vs `claims` only)**: prior to `25819dc13`, `plugins/ida-telegram`'s outbound claim-check adapter posted `{ ask, claims }` to `${HEARSAY_URL}/adjudicate` and required a `PASS`/`REVISE`/`FAIL` verdict (throwing on non-verdict responses), retaining `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts.json` machinery even though the checker contract is `claims`-only.
- **Silent skip when unconfigured**: prior to `25819dc13`, `checkClaimsBeforeSend` returned `null` when `HEARSAY_URL` was unset, silently skipping pre-send checking.
- **Unchecked edit path**: `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) modifies outbound Rich Messages without running the same pre-send check as `send_rich_message` (`plugins/ida-telegram/src/core/channel-core.ts:1373-1429`).

How should `plugins/ida-telegram` align its outbound Rich Message checking with the claim checker's `claims`-only caller contract and remove obsolete `0006` machinery?

**Implementation status**:

- **Built** (`25819dc13`, `4f4760b1f`, after Step 6 PASS at `7a97652c`; independent implementation review PASS on PR #3962 comment `8024714353`): `checkClaimsBeforeSend` (`plugins/ida-telegram/src/core/channel-core.ts:1259-1371`) and `sendRichMessage` (`plugins/ida-telegram/src/core/channel-core.ts:1373-1429`) post `{ claims: draft }` to `${HEARSAY_URL}/adjudicate`, send only on a clean result, fail visibly when `HEARSAY_URL` is unset (`channel-core.ts:1263-1268`, `plugins/ida-telegram/src/config.ts:208`), and have removed `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts` machinery.
- **Held**: pre-send checking on `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) remains unbuilt and unchecked by the adapter (and denied to `telegram-ida` at `plugins/ida-telegram/agents/telegram-ida.md:4`) until the owner rules on the reserved checker-down open question below.

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida-telegram`'s `send_rich_message` adapter (and `edit_message`, once checker-down behaviour is ruled) to the claim checker's `claims`-only objections-and-reference contract, fail visibly when `HEARSAY_URL` is unset, and delete `0006`'s obsolete `ask`, `proactive`, and `inbound_prompts` machinery.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- the pre-send check is a mechanism that holds the sending agent to the claim check; this record changes it by removing a silent `HEARSAY_URL`-unset bypass and aligning the adapter to the `claims`-only contract while superseding `0006`. Zero universal axioms under `plugins/crew/rules/` are changed.

## Considered Options

- **Option 1: Change nothing** -- Would have left `plugins/ida-telegram` sending `ask` and throwing on non-verdict responses, silently skipping checking when `HEARSAY_URL` is unset, leaving `edit_message` unchecked, and retaining obsolete `0006` `ask`/`proactive`/`inbound_prompts` storage and tool parameters.
- **Option 2: Clarify or cut existing text only** -- Would have updated documentation without changing `plugins/ida-telegram` code, leaving runtime crashes, the silent `HEARSAY_URL`-unset skip, the unchecked `edit_message` path, and unused `0006` state and parameters in place.
- **Option 3: Align `plugins/ida-telegram` to the `claims`-only contract, check `edit_message` once checker-down behaviour is ruled, fail visibly when `HEARSAY_URL` is unset, and delete `0006` machinery (chosen)** -- Removes `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts` code, aligns `send_rich_message` to the checker's own caller contract (except its handling of an outage or incomplete check), and fails visibly when `HEARSAY_URL` is unset (**built** in `25819dc13` / `4f4760b1f`), while holding the `edit_message` check until the owner rules and leaving checker-down behaviour open for owner decision (**held**).

## Decision Outcome

Chosen option: **Option 3**.

### Adapter Contract (`plugins/ida-telegram`)

1. **Remove `0006` machinery (built)**:
   - `0006`'s `ask` and `proactive` parameters, `resolveClaimCheckAsk`, and `inbound_prompts.json` / `inboundPrompt` persistence and indexing are removed from `plugins/ida-telegram/src/core/channel-core.ts`, `plugins/ida-telegram/src/store.ts`, `plugins/ida-telegram/src/mcp/server.ts`, `plugins/ida-telegram/src/mcp/tools.ts`, and their cases in `plugins/ida-telegram/test/claim-check.test.ts`.
   - For `ida-telegram` only, this replaces two parts of `0001`: its clause that the `send_rich_message` pre-send call passes the untruncated inbound prompt as `ask` (`0001-proven-hearsay-checks-on-handbacks.md:24,31`), and its scoping of that check to when the checker is enabled (`0001:48,54`), which item 3 removes. The rest of `0001` stays in force.
2. **Align `send_rich_message` to the `claims`-only contract (built); hold the `edit_message` check (held)**:
   - Form the request and read a clean result per the claim checker's own caller contract ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md) and MCP resource `hearsay://instructions`) instead of restating wire parameters or response formats in this repository.
   - `send_rich_message` (`plugins/ida-telegram/src/core/channel-core.ts:1373-1429`, calling `checkClaimsBeforeSend` at `plugins/ida-telegram/src/core/channel-core.ts:1259-1371`) sends only on a clean result; a result with gaps or objections, or rejected input, is returned to the agent unsent.
   - **Not taken from that contract**: what to do when the checker is unreachable, times out, or returns an incomplete check. That contract's own answer (below) is one of the positions in the open question, so this record does not adopt it. `send_rich_message` keeps its current handling for these cases (`channel-core.ts:1270-1299,1340-1347`), unchanged by this record, until the owner rules.
   - **`edit_message` is held until the owner rules.** It is unchecked today (`plugins/ida-telegram/src/core/channel-core.ts:290-320`), so no existing text says what a checked edit does when the checker is down, and choosing would answer the reserved question for that path. Running the same pre-send check on `edit_message` is built only after the ruling. Until then it stays as it is: unchecked by the adapter, and denied to the only agent instructed to call Telegram tools (`plugins/ida-telegram/agents/telegram-ida.md:4`, `plugins/ida-telegram/instructions/instructions.md:3`).
3. **Fail visibly when `HEARSAY_URL` is unset (built)**:
   - `checkClaimsBeforeSend` (`plugins/ida-telegram/src/core/channel-core.ts:1263-1268`, reading normalized `hearsayUrl` from `plugins/ida-telegram/src/config.ts:208`) throws visibly when `HEARSAY_URL` is unset or whitespace-only, removing the prior silent skip so an unconfigured `HEARSAY_URL` fails loudly rather than sending unchecked.
   - An unset `HEARSAY_URL` is a configuration error, separate from the reserved case of a configured checker that is down. Failing visibly on it follows `fail-fast` (`plugins/crew/rules/none/fail-fast.md`: no silent failures or fallbacks) and the governing issues' ask to fail visibly when the checker URL is unset.

### Open Question Reserved for the Owner: Checker-Down Behaviour

**This question is open and reserved for the owner: when the claim checker is down, should Ida send the answer marked unchecked, or send nothing?** This record does not answer it, directly or through the claim checker's caller contract.

Three existing texts give different answers when the checker is unreachable, times out, or returns an incomplete check:

- **Deliver labelled as unchecked**: `plugins/ida/agents/ida.md:57` (the twin delivers surviving clean components and labels unchecked parts with their standing) and the `ida` plugin bullet of `specs/enforcement/evidence-contract.md:27`.
- **Send nothing, as a failed tool call**: the Telegram `send_rich_message` gate, `specs/enforcement/evidence-contract.md:28`, `0001-proven-hearsay-checks-on-handbacks.md:48` ("failing loudly per `fail-fast` rather than silently bypassing") and `plugins/ida-telegram/src/core/channel-core.ts:1270-1299,1340-1347` (an HTTP error, a timeout, an incomplete check, or a reply it cannot read as a result fails the tool call and nothing is sent).
- **Halt and report the outage**: the claim checker's own caller contract ([hearsay specification](https://github.com/nicsuzor/hearsay/blob/main/docs/SPECIFICATION.md), "Incomplete Check" and "Unreachable Server"), under which interactive callers retry once, then halt and report the failure verbatim instead of sending an unchecked reply.

The same question decides what a checked `edit_message` does when the checker is down, which is why item 2 holds that check.

**What applies until the owner rules**: each surface keeps its current text and behaviour. The `ida` agent keeps `ida.md:57`. `send_rich_message` keeps failing the tool call and sending nothing. `edit_message` stays unchecked by the adapter and denied to `telegram-ida`. This record applies the claim checker's outage and incomplete-check text to neither the `ida` agent nor the Telegram adapter. The built implementation of this record changes none of these, and none of that wording is edited until the owner decides.

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: `plugins/ida-telegram` outbound `send_rich_message` tool calls (and `edit_message` calls once its check is built after the owner's ruling).
- **Surface**: `plugins/ida-telegram/src/core/channel-core.ts`, `plugins/ida-telegram/src/config.ts`, `plugins/ida-telegram/src/store.ts`, `plugins/ida-telegram/src/mcp/server.ts`, `plugins/ida-telegram/src/mcp/tools.ts`, `plugins/ida-telegram/test/claim-check.test.ts`, the sending agent's instructions (`plugins/ida-telegram/agents/telegram-ida.md`), and matching docs (`plugins/ida-telegram/README.md`, `INSTALL.md`, `README.md`, `specs/enforcement/evidence-contract.md`). Zero edits to `plugins/crew/rules/`.
- **Scope**: Transport-adapter wire alignment only; domain steps and checker semantics stay in the claim checker's specification.
- **Lightest-first justification**: Aligning existing adapter code and deleting obsolete `0006` machinery is the smallest change that fixes the prior wire-contract crash on non-verdict responses, the prior silent `HEARSAY_URL`-unset skip, and the unchecked `edit_message` path (`channel-core.ts:290-320`, built after the owner's ruling).
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Removes the silent `HEARSAY_URL`-unset skip so a missing canonical checker URL fails loudly.

### Delivery, Leakage, and Placement Review

- **Audience**: The primary Telegram channel sender (`telegram-ida`) invoking `send_rich_message` inside `plugins/ida-telegram` (`edit_message` is in its `disallowedTools`, `telegram-ida.md:4`), and the installers who set its environment.
- **Delivery**:
  - **Adapter code**: `plugins/ida-telegram/src/core/channel-core.ts:1259-1429` (and `:290-320` once the held `edit_message` check is built) and `plugins/ida-telegram/src/config.ts:208` (with `0006`'s `store.ts` / `server.ts` `inbound_prompts` code removed) run inside the `ida-telegram` MCP server: `read` in this repository; `observed` via `bun test` and live-checker verification with stubbed Bot API (PR #3962 comment `8024714353`); end-to-end Telegram runtime `inferred` on `clients = ["claude"]` (`build/marketplace.toml:23-29`).
  - **Tool descriptions** (`plugins/ida-telegram/src/mcp/tools.ts:787-843`, the `send_rich_message` description at `:789` with `ask` and `proactive` removed): reach a session only through MCP `tools/list` (`server.ts:214-227`), which returns the tools on the primary instance and an empty list on every other; `tools/call` refuses on a non-primary instance (`server.ts:229-236`). `read`.
  - **The sending agent's instructions** (`plugins/ida-telegram/agents/telegram-ida.md:12`, now reading `"return the result (message IDs and any claim-check reference and objections)"`): shipped as an agent of the `ida-telegram` plugin, which builds for Claude Code only (`build/marketplace.toml:23-29`; agents adapted by `build/clients/claude.py:133-194`), so it is offered in every Claude Code session that installs the plugin. `read`. Updated in `25819dc13` to replace the old verdict-ID wording.
  - **The channel instructions resource** (`telegram://instructions`, `plugins/ida-telegram/instructions/instructions.md:7`): names no wire field or verdict, and is unchanged. `read`.
  - **Installer docs**: `INSTALL.md:144`, `README.md:47,49`, and `plugins/ida-telegram/README.md:59,88` now document `HEARSAY_URL` as required for `send_rich_message` (failing visibly if unset, with no default), updated in `25819dc13` and `4f4760b1f`. These reach installers, not sessions. `read`.
- **Leakage**: Non-primary instances receive no Telegram tools (`server.ts:214-236`), so the tool descriptions reach only the primary. `telegram-ida.md` is offered in non-primary Claude Code sessions that install `ida-telegram`, but those sessions have no Telegram tools for it to call; the changed line names a returned field and gives no new instruction there. agy builds nothing from `ida-telegram`. No private repository names, hostnames, domains, or internal IDs appear in this record or in the adapter contract.
- **Placement**: Keeping the contract change inside `plugins/ida-telegram` (`channel-core.ts`, `config.ts`, `store.ts`, `server.ts`, `tools.ts`) reaches every `send_rich_message` call, and every `edit_message` call once its check is built, without widening `plugins/crew/rules/` or duplicating the claim checker's specification.
- **Other outbound Telegram tools**: `send_message_draft` (`tools.ts:764`), `ask_user` (`tools.ts:56`), `send_widget` (`tools.ts:845`), media captions (`tools.ts:495-637`), and `send_poll` (`tools.ts:900`) remain instruction-governed only (not transport-gated in `channel-core.ts`).

### Consequences

- Good, because `plugins/ida-telegram` aligns with the claim checker's `claims`-only caller contract and stops throwing on non-verdict responses.
- Good, because deleting `0006`'s `ask`, `proactive`, `resolveClaimCheckAsk`, and `inbound_prompts.json` machinery removes unused state and parameters.
- Good, because an unset `HEARSAY_URL` fails visibly instead of skipping silently.
- Good, because the checker-down behaviour stays explicitly open for the owner rather than being pre-decided in this record, directly or through the checker's caller contract.
- Bad, because `send_rich_message` fails whenever `HEARSAY_URL` is unset, trading silent bypass for visible failure; `HEARSAY_URL` is a required setting for the Telegram surface.
- Bad, because checker-down behaviour remains inconsistent between the `ida` plugin, the Telegram gate (both in `specs/enforcement/evidence-contract.md`) and the claim checker's caller contract until the owner rules.
- Bad, because `edit_message` stays unchecked by the adapter until the owner rules on checker-down behaviour; until then only its denial to `telegram-ida` and the channel instruction that only `telegram-ida` calls Telegram tools keep edits from going out unchecked.
- Bad, because removing `proactive` removes the adapter's former refusal of a proactive message that names no authorizing standing instruction (removed in `25819dc13`). The `claims`-only contract has no field to carry that instruction; what remains is `telegram-ida`'s own check that the main agent was asked to send the message (`telegram-ida.md:11`), an instruction rather than a mechanism.
- Bad, because other outbound Telegram tools (`send_message_draft`, `ask_user`, `send_widget`, media captions, `send_poll`) remain instruction-governed rather than transport-gated.

### What Would Show This Decision Wrong

- `plugins/ida-telegram` rejects a valid response from the `claims`-only checker contract, retains `0006`'s `ask`, `proactive`, or `inbound_prompts` machinery, leaves `edit_message` unchecked after the owner has ruled, or silently skips checking when `HEARSAY_URL` is unset.
- Implementation commits resolve the reserved checker-down open question without an owner ruling, including by adopting the claim checker's caller-contract handling of an outage or incomplete check.

## History

- **2026-12-23 (Prior draft at `9404a28a0`)**: The first proposed draft also proposed superseding `0001-proven-hearsay-checks-on-handbacks.md`, picking fail-closed checker-down behaviour, adding a visible `Checked:` receipt, scoped 60s/90s timeouts, and an anti-loop exemption, injecting checks into interactive workflow templates, and introducing a two-layer worker handover check (`release_task(done)` plus mandatory review by deliverable class). **Evidence that moved it**: Issue `#3952` and PR `#3962` review narrowed this record strictly to the `plugins/ida-telegram` `claims`-only adapter contract superseding `0006` only, kept `0001` in force, dropped the unrequested mechanisms and handover/review layers, and reserved checker-down behaviour as the owner's open question.
- **2026-12-24 (re-review of the narrowed record at `943096fc`, step 6)**: A fresh read-only reviewer briefed with the earlier REVISE ruled all four of its points answered, and gave **REVISE** on two blocking items. First, item 2 defers to the claim checker's caller contract, whose specification has interactive callers halt and report a checker outage, so following it settles the checker-down question this record reserves; the record should carve checker-down and incomplete-check handling out of item 2 and list the checker's own text as a third existing position. Second, the delivery and leakage check omits `plugins/ida-telegram/agents/telegram-ida.md` (the sending agent's own instructions), `INSTALL.md`'s description of `HEARSAY_URL` as optional, and the `tools/list` delivery path. Non-blocking: the dropped `ask` changes one clause of `0001`; "objections" should read "a clean result"; the class is `rule`; some cited line ranges have moved; the file name describes the earlier draft. The full verdict is on PR #3962. The record stays `proposed`.
- **2026-12-24 (revision at `477fc9f6`, re-review REVISE)**: The record was revised for both blocking items: item 2 took from the checker's contract only the request and the clean-result reading and carved out outage and incomplete-check handling; the open question stated plainly that it is open and reserved, listed the checker's own text as a third position, and said what applies until the owner rules; the delivery and leakage check added `telegram-ida.md`, `INSTALL.md` and the plugin README on `HEARSAY_URL`, the `tools/list` path, and the channel instructions resource. A fresh read-only reviewer (flagship tier) ruled both earlier items answered and gave **REVISE** on two new blocking items. First, checking `edit_message`, a path unchecked today, would apply "send nothing" there with no existing record behind it, so the interim position would settle the reserved question for edits; and the record missed that `telegram-ida` is denied `edit_message` (`telegram-ida.md:4`). Second, "the claim checker's contract governs only what it says of its own callers" could be read as applying fail-closed to both surfaces, since the specification names both as its callers. Non-blocking: `0001`'s "when enabled" scoping, the unset-URL case as a configuration error, and the removal of the `proactive` refusal as a cost.
- **2026-12-24 (revision at `7a97652c`, re-review PASS)**: The `edit_message` check is held until the owner rules and named in the open question; the interim paragraph says the record applies the checker's outage and incomplete-check text to neither surface; the non-blocking notes were taken, except the file name, kept as the narrowing brief asked. The reviewer who gave the REVISE, briefed with it, ruled both items answered and gave **PASS** on step 6: within the ask, serving the goal and principles, general, simplest, no axiom breached, class `rule`, delivery and leakage complete for what changes now. Its remaining wording notes (goal line, item 2 heading, trigger line and adapter-code delivery line still describing `edit_message` as changing now) were applied in the commit that records this entry. `specs/FRAMEWORK-CHANGE.md` sets no step at which a record's status changes, so the record stays `proposed`; the checker-down question in it remains the owner's.
- **2026-12-24 (implementation of `send_rich_message` scope in `25819dc13` / `4f4760b1f` and record sync)**: `25819dc13` (and `4f4760b1f` for `README.md`) implemented the `send_rich_message` `claims`-only alignment, removed `0006`'s `ask`/`proactive`/`resolveClaimCheckAsk`/`inbound_prompts` machinery, and replaced the silent `HEARSAY_URL`-unset skip with a visible throw (independent review **PASS**, PR #3962 comment `8024714353`; `bun test` 268 pass, 0 fail; live-checker verification with stubbed Bot API). `edit_message` stays held and unchecked by the adapter (and denied to `telegram-ida`) and checker-down behaviour stays open and reserved for the owner. This record is updated to `status: accepted` for its built scope with current line citations and `specs/README.md:21` and `specs/enforcement/evidence-contract.md:6` aligned.
