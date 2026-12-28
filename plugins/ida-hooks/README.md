# ida-hooks

Standalone, independently toggleable outbound claim-check hooks for interactive sessions.

## What it does

- **`SessionStart`**: Emits a visible advisory warning when `HEARSAY_URL` is unset so misconfiguration is never silent.
- **`PreToolUse`**: Calls `POST ${HEARSAY_URL}/adjudicate` before known user-facing prose send tools (including Telegram `send_rich_message`, `ask_user`, `edit_message`, `send_poll`, captioned media, `send_widget` captions, `send_group_message`, and external chat channel send tools), unwrapping `call_mcp_tool` on `agy`. Refuses on gaps or objections, but never twice running: the send after a refusal goes out, and if it still has faults the agent is told which. Allows delivery with an advisory notice on checker outage or when `HEARSAY_URL` is unset.
- **`Stop`**: Calls `POST ${HEARSAY_URL}/adjudicate` on root user-facing prose turns (`Claude Code` and `agy`), skipping subagents, active async handoff wait turns, and turns with a succeeded gated outbound channel send tool. Blocks at most once per turn (`stop_hook_active` / `continuationActive`).

```mermaid
flowchart TD
    A["The agent sends the user a message"] --> C["The claim checker reads it"]
    C -- "clean, or the checker is down" --> S["The user gets it"]
    C -- "faults" --> B{"Was the last message<br>this turn refused?"}
    B -- "no" --> R["Refused, with the faults"]
    R -- "agent corrects it" --> A
    B -- "yes" --> W["The user gets it, and the agent<br>is told which faults stand"]
```

## Configuration

Set `HEARSAY_URL` to the claim-checking service base URL (for example, `http://127.0.0.1:8787`), in one place: on local Claude Code the plugin setting `hearsay_url`, or the environment where a client has no plugin settings (such as Claude Code cloud and `agy`). If both hold different values, neither is used and `SessionStart` says so. Enable or disable `ida-hooks` per surface independently of `ida` (instructions) and `ida-telegram` (Telegram channel transport).
