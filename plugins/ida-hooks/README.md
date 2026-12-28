# ida-hooks

Standalone, independently toggleable outbound claim-check hooks for interactive sessions.

## How it works

```mermaid
flowchart TD
    Start["Session starts"] -->|"HEARSAY_URL unset"| Off["Warning shown: claim checks are off"]
    Send["Agent sends the user a message through a send tool"] --> Pre["PreToolUse hook"]
    Reply["Agent ends its turn with a reply to the user"] --> Stop["Stop hook<br/>(skipped if a send tool already delivered this turn)"]
    Pre --> Check["Claim checker<br/>(POST /adjudicate)"]
    Stop --> Check
    Check -->|"clean"| User(["User gets the message"])
    Check -->|"checker unavailable"| Warn["Notice that the message is unchecked<br/>(no notice for turn-end replies on agy)"]
    Warn --> User
    Check -->|"gaps or objections"| Back["Message held; agent gets the objections"]
    Back -->|"next version goes through unchecked: each hook holds one message a turn"| User
```

## What it does

- **`SessionStart`**: Emits a visible advisory warning when `HEARSAY_URL` is unset so misconfiguration is never silent.
- **`PreToolUse`**: Calls `POST ${HEARSAY_URL}/adjudicate` before known user-facing prose send tools (including Telegram `send_rich_message`, `ask_user`, `edit_message`, `send_poll`, captioned media, `send_widget` captions, `send_group_message`, and external chat channel send tools), unwrapping `call_mcp_tool` on `agy`. Refuses at most once per turn on gaps or objections; allows delivery with an advisory notice on checker outage or when `HEARSAY_URL` is unset.
- **`Stop`**: Calls `POST ${HEARSAY_URL}/adjudicate` on root user-facing prose turns (`Claude Code` and `agy`), skipping subagents, active async handoff wait turns, and turns with a succeeded gated outbound channel send tool. Blocks at most once per turn (`stop_hook_active` / `continuationActive`).

## Configuration

Set `HEARSAY_URL` to the claim-checking service base URL (for example, `http://127.0.0.1:8787`). Enable or disable `ida-hooks` per surface independently of `ida` (instructions) and `ida-telegram` (Telegram channel transport).
