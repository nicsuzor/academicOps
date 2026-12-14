# telegram-group-channel

Lightweight Telegram group channel plugin for pushing MCP server events into local Claude Code sessions without polling loops.

## How it works

```mermaid
flowchart LR
  BotAPI["Telegram Bot API getUpdates"] -->|"Group message"| Filter["Validate chat, sender, bot policy, thread"]
  Filter -->|"Allowed"| Channel["Emit notifications/claude/channel"]
  Filter -->|"Disallowed"| Drop["Drop update"]
  BotAPI -->|"409 Conflict"| Exit["Log to stderr and exit non-zero"]
  Session["Agent calls send_group_message"] -->|"chat_id in allowlist"| SendAPI["Telegram Bot API sendMessage"]
```

## What it provides

| Component | Name | Purpose |
| - | - | - |
| MCP Server | `telegram_group` | Stdio MCP server declaring `experimental["claude/channel"]` |
| Tool | `send_group_message` | Post a text message to an allowed Telegram group or forum topic |

## Configuration

Every setting is read from environment variables with zero hardcoded defaults. Missing or invalid required variables fail fast on startup.

| Variable | Required | Purpose |
| - | - | - |
| `TELEGRAM_BOT_TOKEN` | Yes | Per-session Telegram bot token |
| `TELEGRAM_GROUP_IDS` | Yes | Comma- or space-separated allowed group/supergroup chat IDs |
| `TELEGRAM_ALLOWED_SENDER_IDS` | Yes | Comma- or space-separated sender IDs, or `*` for any sender |
| `TELEGRAM_ALLOW_BOTS` | Yes | `true` or `false` controlling whether bot-authored messages are accepted |
| `STATE_DIR` | Yes | Directory where the update offset is persisted |
| `TELEGRAM_API_BASE_URL` | Yes | Telegram Bot API base URL |
| `TELEGRAM_THREAD_ID` | No | Optional integer `message_thread_id` scoping inbound and default outbound messages |

## Dependencies

- `bun` runtime
- A dedicated `@BotFather` bot token per concurrent session with Bot-to-Bot Communication Mode enabled and Group Privacy Mode disabled (or group admin status) to observe other bots' group messages
