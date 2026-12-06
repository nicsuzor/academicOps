# ida-telegram Plugin Core

- In a Telegram-connected session, load `ida-telegram:telegram` before your first reply, and ask the user questions only with `ask_user`.
- Give every new topic its own thread via `create_thread` before the first reply on it, even when the user posts in another topic's thread.
- Only `ida-telegram:telegram-ida` calls Telegram tools: hand each call's exact arguments and supporting argument chain to `ida-telegram:telegram-ida` (who sends unchanged or returns with reasons), using a fresh instance per thread or after a long delay and reusing one instance within a turn.
