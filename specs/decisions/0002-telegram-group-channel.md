# Add a Dedicated Telegram-Group Channel Plugin for MCP Event Push

## Context and Problem Statement

Local Claude Code sessions need to receive asynchronous events emitted by MCP servers (such as worker completions or repository updates) without session-side polling loops. The existing `plugins/ida-telegram` plugin is built for a single operator's personal direct-message bot: it injects `CORE.md` outbound rules on `SessionStart`, validates `MINI_APP_URL`/`IDA_WEB_URL` before checking `isPrimary`, gates all tools and capabilities behind `IDA_TELEGRAM_ROLE=primary`, binds a loopback TCP HTTP server, acquires `poller.lock`, registers `setMyCommands`, restricts senders to numeric `allowFrom` users, reacts with eyes to inbound messages, and exposes a single `mcpServers.telegram` stdio slot. How should local Claude Code sessions receive pushed MCP server events via a shared Telegram group?

## Considered Options

- **Option 1: Keep session-side polling** - Continue polling MCP servers from local sessions.
- **Option 2: Extend `plugins/ida-telegram` for shared-group bot events** - Add shared-group and bot-sender modes to `ida-telegram` so local sessions load the existing plugin.
- **Option 3: Add a dedicated minimal `telegram-group-channel` plugin** - Ship a standalone stdio MCP channel plugin declaring `experimental["claude/channel"]` that listens to a configured shared Telegram group and injects matching events into the session.

## Decision Outcome

Chosen option: **Option 3: Add a dedicated minimal `telegram-group-channel` plugin**, because it cleanly isolates shared-group event push from personal DM, Mini App, voice, and primary-role state. Any local Claude Code session can load `telegram-group-channel` with its own per-session bot token and shared group ID via environment variables without colliding with `ida-telegram`'s loopback port, `poller.lock`, `SessionStart` hook, or single `mcpServers.telegram` slot. All credentials, group chat IDs, sender allowlists, bot-sender policy, state directory, and API endpoints are supplied via environment variables with zero hardcoded defaults.

### Consequences

- Good, because local Claude Code sessions receive pushed MCP server events in-session via `notifications/claude/channel` with zero polling hooks or timers in the agent loop.
- Good, because the plugin carries no Mini App server, voice pipeline, `SessionStart` hook, or `IDA_TELEGRAM_ROLE` lock, keeping its footprint small and safe for arbitrary local sessions.
- Good, because bot-authored group messages are supported when explicitly configured, enabling MCP servers to write events to a shared Telegram group.
- Bad, because each concurrent subscribing session requires its own Telegram bot token via per-session environment variables (Telegram Bot API `getUpdates` permits one poller per bot token, and `409 Conflict` halts fail-fast), with `@BotFather` Bot-to-Bot Communication Mode enabled alongside Group Privacy Mode disabled or group admin status so the session bot observes other bots' group messages.
- Bad, because adding a new plugin directory requires registering it in `build/marketplace.toml` for `clients = ["claude"]`.
