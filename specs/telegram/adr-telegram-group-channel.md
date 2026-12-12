# Add a Dedicated Telegram-Group Channel Plugin for MCP Event Push

## Context and Problem Statement

Local Claude Code sessions need to receive asynchronous events emitted by MCP servers (such as worker completions or repository updates) without session-side polling loops. The existing `plugins/ida-telegram` plugin is built for a single operator's personal direct-message bot: it runs a Mini App HTTP server, voice synthesis/transcription pipeline, `PreToolUse` `AskUserQuestion` hook, `IDA_TELEGRAM_ROLE=primary` gate, and personal user `allowFrom` filtering that drops bot-authored messages. How should local Claude Code sessions receive pushed MCP server events via a shared Telegram group?

## Considered Options

- **Option 1: Keep session-side polling** -- Continue polling MCP servers from local sessions.
- **Option 2: Extend `plugins/ida-telegram` for shared-group bot events** -- Add shared-group and bot-sender modes to `ida-telegram` so local sessions load the existing plugin.
- **Option 3: Add a dedicated minimal `plugins/telegram-group-channel` plugin** -- Ship a standalone stdio MCP channel plugin declaring `experimental["claude/channel"]` that listens to a configured shared Telegram group and injects matching events into the session.

## Decision Outcome

Chosen option: **Option 3: Add a dedicated minimal `plugins/telegram-group-channel` plugin**, because it cleanly separates shared-group event push from personal DM, Mini App, voice, and `AskUserQuestion` hook state. Any local Claude Code session can load `telegram-group-channel` with its own bot token and shared group ID without conflicting with `ida-telegram`'s loopback port, Unix socket, or `AskUserQuestion` interception. All credentials, group chat IDs, sender allowlists, and API endpoints are supplied via environment variables or client `userConfig` with zero hardcoded defaults.

### Consequences

- Good, because local Claude Code sessions receive pushed MCP server events in-session via `notifications/claude/channel` with zero polling hooks or timers in the agent loop.
- Good, because the plugin carries no Mini App server, voice pipeline, or `PreToolUse` hooks, keeping its footprint small and safe for arbitrary local sessions.
- Good, because bot-authored group messages are supported when explicitly allowed, enabling MCP servers to write events to a shared Telegram group.
- Bad, because each subscribing session requires its own Telegram bot token (Telegram Bot API `getUpdates` permits one poller per bot token) with group privacy mode disabled or admin status to observe other bots' group messages.
- Bad, because adding a new plugin directory requires registering it in `build/marketplace.toml` for Claude and OpenClaw targets.
