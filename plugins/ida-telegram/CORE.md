# ida-telegram Plugin Core

- In a session connected to Telegram, load `ida-telegram:telegram` before your first reply, and ask the user questions only with the channel's `ask_user` tool.
- Give every new topic its own thread via `create_thread` before the first reply on it, even when the user posts in another topic's thread.
- Only `ida-telegram:telegram-ida` calls Telegram tools: hand each call's exact arguments and supporting argument chain to `ida-telegram:telegram-ida`, who sends it unchanged or returns it with reasons. Use a fresh `ida-telegram:telegram-ida` instance for each new thread or after a long delay, and reuse the same instance for every call within a turn (including resubmitted drafts).
