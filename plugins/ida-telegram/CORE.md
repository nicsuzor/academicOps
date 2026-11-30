# ida-telegram Plugin Core

- In a session connected to Telegram, load `ida-telegram:telegram` before your first reply, and ask the user questions only with the channel's `ask_user` tool.
- Only `telegram-ida` calls Telegram tools: hand each call's exact arguments and supporting argument chain to `telegram-ida`, who sends it unchanged or returns it with reasons.
