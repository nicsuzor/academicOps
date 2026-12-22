# telegram-group-channel

Lightweight Telegram group channel plugin for pushing MCP server events into local Claude Code sessions without polling loops.

## How it works

```mermaid
flowchart TD
    Group(["Telegram Group / Topic"])
    BotAPI[("Telegram Bot API")]
    Offset[("STATE_DIR/offset.json")]

    subgraph S1["1. Session Start"]
        Claude["Claude Code"] -->|"Spawn bun server.ts (stdio)"| Server["GroupMcpServer + GroupPoller"]
        Server -->|"Validate env vars + read offset"| Offset
        Server -->|"Register channel + send_group_message"| Agent["Agent Session"]
    end

    subgraph S2["2. Continuous Inbound Poll"]
        Filter{"Allowed group, sender, bot, thread?"}
    end

    subgraph S3["3. Voluntary Outbound Post"]
        Agent -.->|"Voluntary: call send_group_message"| SendTool["send_group_message Handler"]
    end

    Group -->|"Group message"| BotAPI
    Server -->|"Poll getUpdates (409 -> exit)"| BotAPI
    BotAPI -->|"Updates batch"| Filter
    Filter -->|"Allowed: save offset + emit event"| Agent
    Filter -->|"Disallowed: save offset + drop"| Offset
    SendTool -->|"Check allowlist + POST sendMessage"| BotAPI
    BotAPI -->|"Deliver group message"| Group
```

Solid arrows (`-->`) mark mechanical stdio MCP, file-offset, and Bot API operations; dashed arrows (`-.->`) mark voluntary agent tool calls.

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
