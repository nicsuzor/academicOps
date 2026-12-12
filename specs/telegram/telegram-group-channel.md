---
title: Telegram group channel
status: ready
---

# Telegram group channel

A lightweight channel plugin that bridges a shared Telegram group into local agent sessions, injecting messages posted by MCP servers or group participants as channel notifications and allowing sessions to post back to the group.

## User stories

### US-1 Receive shared-group events as channel notifications

As an agent session operator, I want messages posted to a shared Telegram group by MCP servers or allowed participants to arrive as channel notifications, so that the session reacts to external events without polling.

- **AC-1.1** Given a valid bot token and configured group chat ID, when an allowed sender (human or bot) posts a text message in that group, then the server emits a `notifications/claude/channel` JSON-RPC notification containing the message text and string metadata (`event`, `chat_id`, `message_id`, `sender_id`, `sender_name`, `is_bot`, and `thread_id` when present).
- **AC-1.2** Given an update from a chat ID not in the configured group allowlist, when the update is processed, then the server drops it without emitting a notification.
- **AC-1.3** Given a configured sender allowlist or bot-sender setting, when a message arrives from an unlisted sender or from a bot while bot senders are disabled, then the server drops it without emitting a notification.
- **AC-1.4** Given an optional thread ID or text filter, when a group message does not match the configured thread or text prefix/substring filter, then the server drops it; when it matches, the server emits the channel notification.

### US-2 Fail fast on configuration errors and track update offset

As a framework maintainer, I want the plugin to require explicit configuration and persist its update offset, so that misconfigured sessions fail loudly and restarts do not replay old events.

- **AC-2.1** Given a missing bot token or missing group chat ID, when the server starts, then it writes an explicit error to stderr and exits non-zero without falling back to default values.
- **AC-2.2** Given a configured state directory, when updates are processed, then the highest processed `update_id + 1` is persisted and used on subsequent restarts.
- **AC-2.3** Given a `409 Conflict` response from the Telegram Bot API during polling, when the server retries, then it applies exponential backoff rather than tight-looping.

### US-3 Post messages to the shared group

As an agent session, I want a tool to send messages to the configured Telegram group, so that I can report status or coordinate with other participants in the same group.

- **AC-3.1** Given a configured group chat ID, when the session calls `send_group_message` with text (and optional `chat_id` or `thread_id`), then the server posts the message via the Telegram Bot API and returns the resulting `message_id`.
- **AC-3.2** Given a `chat_id` argument not in the configured group allowlist, when `send_group_message` is called, then the server rejects the call with an error without calling the Bot API.

## Design

The plugin runs as a stdio MCP server declaring `protocolVersion` `2024-11-05` and capabilities `tools` and `experimental["claude/channel"]`.

Configuration is read exclusively from environment variables (with no hardcoded tokens, chat IDs, user IDs, or endpoints other than the public Telegram Bot API base URL override):

- `TELEGRAM_BOT_TOKEN` (required): Bot token for the subscribing session.
- `TELEGRAM_GROUP_IDS` (required): Comma- or space-separated list of allowed group/supergroup chat IDs.
- `TELEGRAM_ALLOWED_SENDER_IDS` (optional): Comma- or space-separated list of allowed sender user/bot IDs; when omitted, any sender in an allowed group is accepted subject to `TELEGRAM_ALLOW_BOTS`.
- `TELEGRAM_ALLOW_BOTS` (optional): Boolean (`true`/`false`, default `true`) controlling whether `from.is_bot` messages are accepted.
- `TELEGRAM_THREAD_ID` (optional): Integer `message_thread_id` to restrict inbound and default outbound messages to a single forum topic.
- `TELEGRAM_EVENT_FILTER` (optional): Case-sensitive substring or prefix filter matched against inbound message text.
- `STATE_DIR` (optional): Directory where `offset.json` is persisted; when omitted, offset is tracked in memory for the lifetime of the process.
- `TELEGRAM_API_BASE_URL` (optional): Base URL override for the Telegram Bot API (for testing or proxies).

Inbound `message` and `channel_post` updates are validated against chat allowlist, sender policy, optional thread ID, and optional text filter. Metadata keys are sanitized to `[a-zA-Z0-9_]` with all values serialized as strings to satisfy the channel notification contract.
