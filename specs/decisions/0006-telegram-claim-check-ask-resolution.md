---
status: accepted
date: 2026-12-20
decision-makers: framework maintainers
---

# Resolve `send_rich_message` Claim-Check `ask` from Reply Target, Explicit Ask, or Thread and Add Proactive Route

## Context and Problem Statement

Before dispatching a Rich Message on Telegram when `HEARSAY_URL` is configured, `plugins/ida-telegram` runs a pre-send claim check by posting `{ ask, claims }` to `POST ${HEARSAY_URL}/adjudicate` (established in [0001-proven-hearsay-checks-on-handbacks.md](0001-proven-hearsay-checks-on-handbacks.md)). Today, the `ask` sent to `/adjudicate` is wrong whenever a reply targets an earlier message, a different thread, or a standing instruction:

1. `plugins/ida-telegram/src/store.ts:69,384-386` keeps a single global in-memory `lastInboundPrompt = ""` overwritten on every `recordTurn("in", text)` call. It is not indexed by `chat_id`, `message_id`, or `message_thread_id`, and is not persisted across restarts.
2. `plugins/ida-telegram/src/mcp/server.ts:93-94` calls `this.store.recordTurn("in", String(content))` inside `emitChannelNotification`, discarding `meta.chat_id`, `meta.message_id`, and `meta.message_thread_id`. System-only channel notices (`poller_collision`, `question_delivery_failed`, `question_closed`, `stopped_message_generation`) also overwrite `lastInboundPrompt`.
3. `plugins/ida-telegram/src/core/channel-core.ts:1259-1276,1342-1364` parses `reply_to` (lines 1355-1356) for Telegram delivery, but `checkClaimsBeforeSend(draft)` receives only `extractRichMessageText(richMessage)` and posts `{ ask: this.store.lastInboundPrompt, claims: draft }`. Neither `reply_to`, `message_thread_id`, nor `chat_id` is consulted, and `send_rich_message` exposes no explicit `ask` or `proactive` parameter.

As a class, any message that does not answer the single most recent inbound event across the whole process is judged against the wrong question:

- Replies in a thread where a later unrelated question arrived after the replied-to message.
- Cross-thread sends after a newer message arrived in a different thread of the same chat.
- Proactive reports under a standing instruction that answer no single inbound ask.

A separate issue -- whether the claim checker demands formal premises and conclusions from non-argument payloads such as formatting samples, status lines, or acknowledgments -- sits inside the claim-checking service and its evaluation rules (`plugins/crew/skills/hearsay/SKILL.md`), not in the transport adapter. Explicit `ask` and `proactive` inputs let callers state the actual deliverable or standing instruction accurately, without adding an unchecked bypass flag to `ida-telegram`.

### Goal, Principles, and Classification

- **Goal**: Make `send_rich_message` pass the right `ask` to `POST ${HEARSAY_URL}/adjudicate` from `reply_to`, an explicit `ask`, or thread/chat-scoped inbound history, with a fail-closed proactive route under standing instructions.
- **Principles served (`specs/VISION.md`)**: `Simple wins` (small persisted map and deterministic precedence inside `ida-telegram`), `General, never specific` (fixes the whole class of ask-selection mismatches across replies, threads, restarts, and proactive sends), `Agents judge; mechanisms deliver` (the adapter records and routes the right `ask`; the claim-checking service judges prose), `Authority is what was asked` (proactive sends require naming the authorizing standing instruction), and `Current state only`.
- **Classification**: **Feature** -- extends `send_rich_message` input handling and inbound prompt storage inside `plugins/ida-telegram`; adds, removes, or changes no rule or universal axiom.

## Considered Options

- **Option 1: Change nothing** -- Continue sending global `lastInboundPrompt` to `/adjudicate`. Leaves replies to earlier messages, cross-thread sends, and proactive reports blocked whenever another inbound event arrives.
- **Option 2: Clarify or cut existing tool or instruction text only** -- Cannot fix the defect because `send_rich_message` has no `ask` or `proactive` input and `PluginStore` does not index inbound prompts by message or thread.
- **Option 3: Scoped, persisted inbound prompt store + explicit `ask` and fail-closed `proactive` route (chosen)** -- Persist full inbound prompts indexed by `(chat_id, message_id)` and `(chat_id, thread_id)` (skipping system-only notices), add `ask` and `proactive` parameters to `send_rich_message`, and resolve `ask` with explicit precedence and fail-closed proactive framing.
- **Option 4: Add a `skip_claim_check` bypass flag** -- Rejected because it violates [0001-proven-hearsay-checks-on-handbacks.md](0001-proven-hearsay-checks-on-handbacks.md) by allowing outbound messages to reach Telegram unchecked and silently hides whether a standing instruction authorizes the send.

## Decision Outcome

Chosen option: **Option 3**, resolving the `ask` passed to `POST ${HEARSAY_URL}/adjudicate` in this exact order:

1. **`proactive: true`**: requires a non-empty `ask` naming the standing instruction or mandate that authorizes the message. If `ask` is missing or whitespace-only, `send_rich_message` fails closed with a tool error without calling Telegram or `/adjudicate`. When present, it still calls `/adjudicate` with `ask` set to `Proactive message (no inbound ask; standing instruction): <ask>` (never falling back to a stale inbound prompt and never bypassing the check).
2. **`reply_to` set and recorded**: looks up the full inbound prompt stored for `(chat_id, reply_to)` (with a `:reply_to` fallback when no `chat_id` was recorded) and sends it verbatim.
3. **Explicit non-empty `ask`**: when `reply_to` is unset or not found in the inbound prompt record (for example, replying to a bot message), sends the caller's trimmed `ask` verbatim.
4. **Scoped fallback**: uses the latest recorded inbound prompt in `(chat_id, effectiveThreadId)`, else the latest recorded inbound prompt for `chat_id`, else global `lastInboundPrompt`.

Inbound prompt indexing:

- `PluginStore` persists `inbound_prompts.json` atomically alongside `threads.json`, keeping up to 500 `(chat_id, message_id)` entries (FIFO eviction with recency refresh on re-record) plus latest per `(chat_id, thread_id)` and per `chat_id`.
- `StdioMcpServer.emitChannelNotification` skips updating `lastInboundPrompt` and skips indexing for system-only channel notices (`poller_collision`, `question_delivery_failed`, `question_closed`, `stopped_message_generation`) so transport/lifecycle alerts never replace the user's request.

### Delivery, Leakage, and Placement Review

- **Audience**: Agents invoking `send_rich_message` (the Telegram sender subagent and the primary Telegram-connected agent drafting its tool arguments).
- **Delivery**:
  - `plugins/ida-telegram/src/mcp/tools.ts` (`read`) -> MCP `tools/list` (`plugins/ida-telegram/src/mcp/server.ts:213-226`, `read`) on `clients = ["claude"]` (`build/marketplace.toml:24-29`, `read`).
  - `plugins/ida-telegram/README.md` and `specs/enforcement/evidence-contract.md` (`read`, reference documentation for maintainers and reviewers).
- **Leakage**: None outside `ida-telegram`-enabled Claude sessions (`clients = ["claude"]`). No internal identifiers, private hostnames, or credentials appear in the schema or description. Outbound `POST ${HEARSAY_URL}/adjudicate` carries only the resolved `ask` and draft to the operator-configured `HEARSAY_URL` endpoint.
- **Placement**: The parameter contract, resolution order, and fallback live directly in `send_rich_message`'s tool description and input schema in `plugins/ida-telegram/src/mcp/tools.ts`, so every caller sees them at invocation time without inflating `instructions/instructions.md` or core rules.

### Consequences

- Good, because replying to an earlier message in a busy thread or sending across threads checks the draft against the actual target request, even across plugin restarts.
- Good, because proactive messages under a standing instruction have an explicit, fail-closed route that stays adjudicated rather than failing against an unrelated latest chat message or bypassing the check.
- Good, because system lifecycle notifications no longer clobber the active inbound prompt.
- Bad, because callers sending proactive reports must supply a standing-instruction `ask`, and messages sent before `inbound_prompts.json` existed still need an explicit `ask` when targeted via `reply_to`.
- Bad, because checker-side treatment of non-argument payloads (formatting samples, status lines, acknowledgments) remains a separate tuning concern in the claim-checking service rather than an adapter change.

### What Would Show This Decision Wrong

- A `send_rich_message` call with `reply_to` pointing at a recorded earlier inbound message sends a later message from the thread or another thread to `/adjudicate`.
- A `proactive: true` call either bypasses `/adjudicate`, falls back to an unrelated inbound message, or succeeds without a non-empty `ask`.
- A system notice (`poller_collision`, `question_delivery_failed`, `question_closed`, `stopped_message_generation`) overwrites the recorded inbound prompt used by subsequent sends.
- An existing `reply_to` lookup fails across a `PluginStore` restart before eviction.
