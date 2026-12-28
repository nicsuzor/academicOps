---
title: Telegram group channel
status: ready
---

# Telegram group channel

A lightweight channel plugin that bridges a shared Telegram group into local agent sessions, injecting messages posted by MCP servers or group participants as channel notifications and allowing sessions to post back to the group.

It is separate from `ida-telegram` because that plugin is one operator's direct-message bot, with a port, a single poller lock, and one slot. Here every concurrent session polls with its own bot token.

## User stories

### US-1 Receive shared-group events as channel notifications

As an agent session operator, I want messages posted to a shared Telegram group by MCP servers or allowed participants to arrive as channel notifications, so that the session reacts to external events without polling.

- **AC-1.1** Given a valid bot token and configured group chat ID, when an allowed sender (human or bot) posts a text message in that group, then the server emits a `notifications/claude/channel` JSON-RPC notification containing the message text and string metadata (`event`, `chat_id`, `message_id`, `sender_id`, `sender_name`, `is_bot`, and `thread_id` when present).
- **AC-1.2** Given an update from a chat ID not in the configured group allowlist, when the update is processed, then the server drops it without emitting a notification.
- **AC-1.3** Given a configured sender allowlist and bot-sender setting, when a message arrives from an unlisted sender or from a bot while bot senders are disabled, then the server drops it without emitting a notification.
- **AC-1.4** Given an optional thread ID filter, when a group message does not belong to that thread, then the server drops it; when it matches, the server emits the channel notification.

### US-2 Fail fast on configuration or polling errors and track update offset

As a framework maintainer, I want the plugin to require explicit configuration, fail fast on polling conflicts, and persist its update offset, so that misconfigured or conflicting sessions fail loudly and restarts do not replay old events.

- **AC-2.1** Given any missing or invalid required configuration variable, when the server starts, then it writes an explicit error to stderr and exits non-zero without falling back to default values.
- **AC-2.2** Given the configured state directory, when updates are processed, then the highest processed `update_id + 1` is persisted in that directory and used on subsequent restarts.
- **AC-2.3** Given a `409 Conflict` response from the Telegram Bot API during polling, when the conflict occurs, then the server writes an explicit error to stderr and exits non-zero immediately without retrying.

### US-3 Post messages to the shared group

As an agent session, I want a tool to send messages to the configured Telegram group, so that I can report status or coordinate with other participants in the same group.

- **AC-3.1** Given a configured group chat ID, when the session calls `send_group_message` with text (and optional `chat_id` or `thread_id`), then the server posts the message via the Telegram Bot API and returns the resulting `message_id`.
- **AC-3.2** Given a `chat_id` argument not in the configured group allowlist, when `send_group_message` is called, then the server rejects the call with an error without calling the Bot API.

## Design

The plugin runs as a stdio MCP server exposing tools and channel notifications. Configuration is read exclusively from environment variables with zero hardcoded defaults:

- `TELEGRAM_BOT_TOKEN` (required): Bot token for the subscribing session.
- `TELEGRAM_GROUP_IDS` (required): Comma- or space-separated list of allowed group/supergroup chat IDs.
- `TELEGRAM_ALLOWED_SENDER_IDS` (required): Comma- or space-separated list of allowed sender user/bot IDs, or `*` to accept any sender in an allowed group (subject to `TELEGRAM_ALLOW_BOTS`).
- `TELEGRAM_ALLOW_BOTS` (required): Explicit boolean (`true` or `false`) controlling whether `from.is_bot` messages are accepted.
- `STATE_DIR` (required): Directory where the update offset is persisted across restarts.
- `TELEGRAM_API_BASE_URL` (required): Base URL for the Telegram Bot API.
- `TELEGRAM_THREAD_ID` (optional): Integer `message_thread_id` to restrict inbound and default outbound messages to a single forum topic.

Inbound group `message` updates are validated against the group chat allowlist, sender allowlist, `TELEGRAM_ALLOW_BOTS`, and optional `TELEGRAM_THREAD_ID`. Metadata keys are sanitized to `[a-zA-Z0-9_]` with all values serialized as strings to satisfy the channel notification contract. On any `409 Conflict` from `getUpdates`, the poller halts immediately with a non-zero exit so concurrent pollers on the same bot token cannot silently hijack updates. Outbound `send_group_message` calls validate target `chat_id` against `TELEGRAM_GROUP_IDS` before calling the Bot API `sendMessage` endpoint.
