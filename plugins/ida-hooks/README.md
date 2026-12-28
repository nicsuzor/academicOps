# ida-hooks

Standalone, independently toggleable outbound claim-check hooks for interactive sessions.

## How it works

```mermaid
flowchart TD
    Start["Session starts"] -->|"HEARSAY_URL unset, or set to<br/>two different values"| Off["Warning shown: claim checks are off,<br/>messages go out unchecked"]
    Send["Agent sends the user a message<br/>through a listed send tool"] --> Pre["PreToolUse hook:<br/>claim checker reads it before it is sent"]
    Reply["Main agent ends its turn with a written reply<br/>(no listed send tool delivered a message this<br/>turn, and it hasn't just handed work to<br/>another agent that is still running)"] --> Stop["Stop hook:<br/>claim checker reads the reply"]
    Pre -->|"clean, or checker unavailable<br/>(with an unchecked notice)"| User(["User gets the message"])
    Pre -->|"gaps or objections"| Refuse["Message not sent;<br/>agent gets the objections"]
    Refuse -->|"later sends this turn are not checked"| User
    Stop -->|"clean, or checker unavailable<br/>(with an unchecked notice, except on agy)"| End(["Turn ends"])
    Stop -->|"gaps or objections"| Continue["Agent must keep going,<br/>with the objections"]
    Continue -->|"next reply this turn is not checked"| End
```

Other send tools, such as `AskUserQuestion`, are not checked. Neither are replies from subagents. If a refused message is never sent, the closing reply is still checked.

## What it does

- **`SessionStart`**: Emits a visible advisory warning when `HEARSAY_URL` is unset so misconfiguration is never silent.
- **`PreToolUse`**: Calls `POST ${HEARSAY_URL}/adjudicate` before known user-facing prose send tools (including Telegram `send_rich_message`, `ask_user`, `edit_message`, `send_poll`, captioned media, `send_widget` captions, `send_group_message`, and external chat channel send tools), unwrapping `call_mcp_tool` on `agy`. Refuses at most once per turn on gaps or objections; allows delivery with an advisory notice on checker outage. Checks nothing when `HEARSAY_URL` is unset.
- **`Stop`**: Calls `POST ${HEARSAY_URL}/adjudicate` on root user-facing prose turns (`Claude Code` and `agy`), skipping subagents, active async handoff wait turns, and turns with a succeeded gated outbound channel send tool. Blocks at most once per turn (`stop_hook_active` / `continuationActive`).

## Configuration

Set `HEARSAY_URL` to the claim-checking service base URL (for example, `http://127.0.0.1:8787`), in one place: on local Claude Code the plugin setting `hearsay_url`, or the environment where a client has no plugin settings (such as Claude Code cloud and `agy`). If both hold different values, neither is used and `SessionStart` says so. Enable or disable `ida-hooks` per surface independently of `ida` (instructions) and `ida-telegram` (Telegram channel transport).
