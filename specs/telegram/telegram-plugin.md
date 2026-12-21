---
title: Telegram plugin operational notes and Bot API limits
status: ready
---

# Telegram plugin operational notes and Bot API limits

Consolidates operational constraints, verified Telegram Bot API limits, and user-facing conventions for `plugins/ida-telegram` not already covered by [shared-telegram-channel.md](shared-telegram-channel.md), [mini-app-dashboard-integration.md](mini-app-dashboard-integration.md), [threaded-conversations.md](threaded-conversations.md), `plugins/ida-telegram/README.md`, or `plugins/ida-telegram/skills/telegram/SKILL.md`.

## Ownership, isolation, and deployment

- **One poller per bot token**: only the owning session with `IDA_TELEGRAM_ROLE=primary` loads and polls a bot token, guarded by a same-host `poller.lock` and exponential backoff on `409 Conflict`. Never enable the plugin in global managed settings, and never give it to isolated worker containers.
- **No token handoff to subagents**: handing a bot token to a fresh subagent or thread steals polling from the running owning session and cuts it off.
- **Cloud sessions**: cloud-hosted sessions cannot reach private Telegram deployments and do not attempt to; work intended for Telegram remains in the session record or knowledge base.
- **Live checks**: exercise Telegram MCP tools only from the owning session bound to the bot token, never from worker containers.

## Verified Bot API limits

- **No move-message method**: moving a message requires copying or forwarding (up to 100 messages per call) into the target thread, then deleting originals. Bots can delete only messages sent within the last 48 hours; copies lose their link to the original and forwards display "forwarded from".
- **No read-history method**: Bot API exposes no chat-history reader. The plugin stores only its last 10 turns (truncated to 240 characters) in `turns.json` for the Mini App anchor endpoint.
- **No list-forum-topics method**: topic listing is MTProto-only; `list_threads` reads only the plugin's local `threads.json` record.
- **`editForumTopic` cache behaviour**: in 1:1 private bot chats, `rename_thread` updates the server-side topic title without emitting a service message or client push update, so already-connected clients may display the cached original name.
- **Per-bot thread IDs**: private-bot-chat `message_thread_id` values are scoped per bot token; passing one bot's thread ID through another returns `Bad Request: message thread not found`.
- **Separate ID counters**: in private bot chats, thread IDs and message IDs come from separate counters; never assume a topic ID equals its opening message ID.
- **Reaction allowlist omissions**: Telegram's `ReactionTypeEmoji` set omits several cross/stop emojis (such as `X`, stop sign, and prohibited symbols).
- **Rich-message `<tg-map>` rendering**: accepted by the API without error, but renders blank on Desktop and only a pin on iOS in observed tests.
- **General-bot widget restriction**: Telegram blocks `send_widget` and default widget `ask_user` cards for general bots (`Bad Request: INPUT_MEDIA_WIDGET_NOT_ALLOWED`). Use `ask_user` with `presentation: "rich"` or `send_rich_message` with explicit buttons until Telegram enables widgets for general bots.
- **`edit_message` thread argument**: ignored by the Bot API call.

## Formatting, buttons, details, and voice

- **Rich Markdown input**: callers write ordinary Markdown (no manual MarkdownV2 escaping); `plugins/ida-telegram/src/telegram/rich-message.ts` validates mutually exclusive `markdown`, `html`, or `blocks` payloads (`<= 32,768` chars/bytes, `<= 500` blocks, `<= 50` media items) before sending via Bot API Rich Messages.
- **Details behind the fold**: `send_rich_message` has no `detail` field (use inline collapsed `<details>` blocks, including for error reports); only `ask_user` accepts `detail`. Never place essential content solely in an external Details page that the operator may not see.
- **Explicit buttons only**: `send_rich_message` attaches no automatic action row; callers pass explicit `buttons` / `copy_text` / `<tg-button-row>` (or `feedback_buttons: true`). Tap handlers for `reasons`, `logic_check`, `explain`, and `thanks` remain wired.
- **Question cards**: `ask_user` posts asynchronously and returns immediately; native `AskUserQuestion` calls in Telegram-connected sessions are discouraged by instruction (use `ask_user` instead).
- **One conclusion per message**: split two or more major conclusions into separate messages so the user can react to each independently.
- **Thread ask vs task ask**: asking for an item to get its own thread means opening a Telegram forum thread, not creating an unnecessary tracking task. Threads close only on the user's explicit sign of completion, never simply because no follow-up is pending.
- **Voice error reporting**: report `transcript_error` and `voiceSent: false` verbatim and escalate; never retry manually in a loop or fall back silently.

## Command menu and menu proposals

- **Same menu across bots, all skills by default**: generate one command menu across all owning sessions from discovered installed skills (project-local, user, and plugin directories), retaining `TELEGRAM_BOT_COMMANDS` solely as an explicit JSON override and logging an error rather than silently truncating past Telegram's 100-command limit.
- **Bare tap meaning**: bare commands carry no plugin-defined behavior; the owning session runs the matching skill on the active conversation. Composite commands (such as `/daily`) carry their documented meaning in the skill itself.
- **No script for menu curation**: `plugins/ida-telegram/skills/menu-proposal/SKILL.md` is an agent workflow (never a heuristic script) that inspects actual skill usage from traces alongside installed skills and recommends menu updates. List every skill with its usage count without filtering out agent-invoked skills, and accept composite commands with stated meanings.
- **Delivery**: menu changes apply at the next poller start of each bot. No plugin tool reads the live menu back; verify via Bot API `getMyCommands`.
