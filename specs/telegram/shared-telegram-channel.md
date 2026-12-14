---
title: Shared Telegram channel
status: ready
---

# Shared Telegram channel

The shared Telegram channel is the unified conversational transport between an operator on Telegram and the primary conversational agent. It owns update polling, sender authorization, rich formatting and widgets, voice mirroring, asynchronous question delivery, and media/poll dispatch; full tool schemas live in `plugins/ida-telegram/src/mcp/tools.ts`, and dashboard web views sit above this layer in [mini-app-dashboard-integration.md](mini-app-dashboard-integration.md).

## Lifecycle and transport contract

1. **Inbound ingestion:** A single poller receives Telegram updates (including `widget_query` and `stopped_message_generation`), checks `allowFrom`, places an immediate `👀` receipt reaction, transcribes voice notes or stores attachments, and queues normalized inbound events serially per chat.
2. **Turn continuity and steering:** Persisted chat-to-session mappings resume existing agent sessions across turns and restarts. With auto-interrupt enabled, a follow-up message cancels the in-flight turn and starts a combined turn; completed background work triggers a continuation turn automatically.
3. **Rich messages, drafts, and voice:** `send_rich_message` and `edit_message` accept mutually exclusive `markdown`, `html`, or `blocks` (`<= 32,768` UTF-8 bytes/chars, `<= 500` blocks, `<= 50` media attachments) with local multipart upload or inline `file_id`/HTTPS references; plain-text replies split at 4,000-character paragraph boundaries. When the prior inbound turn was voice (or `voice: true`), summary text (excluding blockquotes and code) is synthesized as a voice note. Private-chat `send_message_draft` streams rich drafts, rejects file/URL media locally, and surfaces `stopped_message_generation` interrupts.
4. **Asynchronous questions (`ask_user`):** Posts non-blocking question/decision cards and returns immediately so the turn concludes cleanly. Defaults `presentation` to `"rich"` (`sendRichMessage`), with explicit `"widget"` (`sendWidget`) opt-in. User taps (`q:<qid>:`), Mini App submissions, or custom replies lock card state in place (`editMessageReplyMarkup` / `editMessageWidgetData`) and emit a continuation event.
5. **HTML Widgets:** `send_widget`, `edit_message_widget_data`, and `answer_widget_query` support Profile-1 sandboxed widgets (no external URLs, no scrollbars, no forbidden form controls) with local pre-flight checks: `1–32,768` UTF-8 bytes, zero NUL bytes, **`<= 4,096` bytes compressed via `zlib.deflateSync` level 9**, and `<= 1,024` bytes on `public_data`/`chat_data`.

## Invariants and security boundaries

- **Single-consumer polling and channel isolation:** Only one primary channel instance polls a bot token (halting immediately on `409` conflict without retrying). Non-primary background workers never receive Telegram tools.
- **Strict sender allowlist:** Unauthorized messages, callbacks, and `widget_query` updates are dropped silently; `stopped_message_generation` emits only for authorized chats.
- **Confirmed question delivery and dynamic client resolution:** Question dispatch resolves the live `bot` client dynamically at send time so startup ordering never drops cards. `ask_user` reports success only after confirmed Telegram delivery returns a valid `message_id` recorded on the question record (unless explicitly marked Mini App–only); entity rejections resend as plain text with buttons preserved, while missing client/chat or API errors fail loudly with `isError: true`.
- **Timeouts and no silent fallbacks:** Standard Bot API JSON calls use a `25s` HTTP timeout inside the `30s` MCP tool deadline; local multipart media uploads use a `120s` HTTP timeout. Widget queries must be answered within Telegram's `15s` window with no silent auto-ack. No silent format downgrade (such as downgrading a failed `sendWidget`), auto-truncation, or swallowed error is permitted; all validation and API failures surface verbatim as `{ success: false, error }`.
