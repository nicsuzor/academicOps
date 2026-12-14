---
title: Telegram Threaded Conversations and Topic Management
status: ready
---

# Telegram Threaded Conversations and Topic Management

This specification defines default forum-topic routing, restart-safe thread confinement, General topic `#1` protection, and local thread listing for Telegram supergroups and topics-enabled private chats. Full tool schemas for topic lifecycle and batch message operations live in `plugins/ida-telegram/src/mcp/tools.ts`; core messaging transport lives in [shared-telegram-channel.md](shared-telegram-channel.md).

## Thread routing and resolution contract

- **Inbound thread identity:** Updates arriving inside a forum topic carry `meta.message_thread_id` and `meta.thread_id` as stringified integers; unthreaded updates omit both fields so regular chats stay backward-compatible.
- **Four-step outbound resolution:** Outbound sends (`send_rich_message`, `ask_user`, media/poll tools, and voice replies) resolve their destination in strict priority order:
  1. Explicit `message_thread_id` / `thread_id` tool argument;
  2. Thread indexed for an explicit `reply_to` message ID;
  3. Active thread recorded for the chat;
  4. Unthreaded fallback: attach `reply_parameters.message_id` to the chat's last inbound message ID and omit `message_thread_id`.
- **Restart persistence and verification:** Per-chat routing state (active `message_thread_id`, last inbound message and thread, and topics-enabled flag) persists across restarts. `create_thread` activates the new topic for subsequent sends; `delete_thread` clears active-thread state when deleting the active topic.

## Local thread registry (`threads.json` and `list_threads`)

The Telegram Bot API provides no method to list a chat's forum topics (listing is MTProto client-API only). `list_threads` therefore makes no Telegram API call and reads the plugin's persisted `threads.json` registry, updated from three sources:

1. Successful plugin topic tool calls (`create_thread`, `rename_thread`, `close_thread`, `reopen_thread`, `delete_thread`);
2. Authorized Telegram forum service messages (`forum_topic_created`, `forum_topic_edited`, `forum_topic_closed`, `forum_topic_reopened`);
3. Message sightings (`is_topic_message`) in unrecorded topics, recorded with `state: "unknown"` and `name: null` without overwriting any confirmed state.

`state: "open"` and `"closed"` filters return confirmed states only; General topic `#1` is never listed. Every response includes a `note` stating the known gap for pre-existing silent topics or changes made externally/while offline.

## Invariants and security boundaries

- **Authorized state mutation:** Only updates from `allowFrom` users mutate active thread state or `threads.json`.
- **Outbound thread verification:** If a topics-enabled chat has neither an active thread nor an inbound reply target after restart, or if an unthreaded send lands in an unexpected topic (such as General `#1`), delivery fails fast with `{ success: false, error }` (`isError: true`).
- **General topic `#1` protection:** `rename_thread`, `close_thread`, `reopen_thread`, and `delete_thread` reject `message_thread_id: 1` locally; General `#1` is managed exclusively via `*_general_thread*` tools.
- **Local validation bounds:** Topic names require 1–128 trimmed characters; batch message tools (`forward_messages`, `copy_messages`, `delete_messages`) enforce `1–100` `message_ids` locally before calling Telegram, surfacing all local and API errors verbatim.
