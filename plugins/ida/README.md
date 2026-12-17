# ida

Ida is the user's single point of contact. She never answers directly: the face Ida passes each message to a twin (the sub-ida), which gets the answer through the crew agents and hands back a reply with its support. Hooks send every finished message to the hearsay claim-checking server, and a failed check sends the message back to its author to revise.

## How it works

```mermaid
flowchart LR
    User(["User"]) -->|"Message"| Face["Face Ida (main session)"]
    Face -->|"User's words, unchanged"| Sub["Sub-ida (ida:ida)"]
    Sub -->|"What the user asked and why"| Crew["Crew: pauli, bayard, james"]
    Crew -->|"Findings, work done"| Sub
    Sub -->|"Reply plus Argdown support"| Face
    Face -->|"Reply, unchanged"| User

    UPS["UserPromptSubmit hook"] -.->|"Keeps the user's prompt under its prompt_id"| Kept[("Kept prompt")]
    Face -.->|"Stop: finished reply"| Hook["hooks/ida.py"]
    Sub -.->|"SubagentStop or SubagentHandback: report"| Hook
    Kept -.->|"ask, Stop only"| Hook
    Hook ==>|"POST /hooks/claude-stop: message, ask if kept, revised flag"| Hearsay["Hearsay server (HEARSAY_URL)"]
    Hearsay ==>|"PASS: nothing; REVISE or FAIL: block with reason"| Hook
    Hook -.->|"Block: author must revise or admit what it cannot do"| Face
    Hook -.->|"Handback block: tool call denied with reason"| Sub
    Hook -.->|"Server unset, unreachable or over 45 s: one-line warning, reply goes through"| User
```

Solid arrows are the conversation. Dotted arrows are hook traffic. Thick arrows are the calls to hearsay.

- **Face Ida** (`agents/ida.md`) passes the user's message word for word to a sub-ida, run in the foreground, and relays the reply unchanged. If the hand-off is refused she resends it with one line saying what was refused and why. She uses no other tool.
- **Sub-ida** is any `ida:ida` spawned by another agent. It uses `crew:pauli` (knowledge base and tasks), `crew:bayard` (workflows) and `crew:james` (quick in-session work), with every subagent's model set explicitly. Its handback restates the ask, gives the reply, then its support in Argdown.
- **Twin check**: the two Idas check each other's work before it reaches the user; the hearsay hook is the mechanical part of that check.
- **What goes to hearsay**: the message text (`last_assistant_message`), a `stop_hook_active` flag that is true when the message is a revision, and an `ask` only for a face Ida's `Stop`. The ask is the user's prompt kept by `UserPromptSubmit`, and is sent only when the prompt id matches a kept prompt and the prompt was not written by an agent or notification. Sub-agent reports and handbacks are sent with no ask.
- **What comes back**: the hook passes through only `decision`, `reason` and `systemMessage` from the server. A pass shows nothing. A block returns the server's reason to the sender, which may revise or simply say what it cannot do or support. The verdict's content (findings, per-module detail) is produced by the server, not by this plugin. Claude Code ends the turn itself after 8 blocks in a row.
- **Known gap**: if `HEARSAY_URL` is unset or the server is unreachable, errors, or takes over 45 seconds, the hook prints one visible line and lets the reply through unchecked. It does not block.
- **Auto mode**: a `SubagentStop` check is skipped when `permission_mode` is `auto`; only the `SubagentHandback` tool call is checked then.

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Agent | `ida` | Face Ida when talking to the user; the sub-ida when spawned by another agent. |
| Hook | `SessionStart` | Loads `ACCOMMODATIONS.md` into context. |
| Hook | `SubagentStart` | Loads `ACCOMMODATIONS.md` for a sub-ida only. |
| Hook | `UserPromptSubmit` | Keeps the user's prompt for the later `ask`. |
| Hook | `Stop` | Sends the finished reply, with the kept ask, to hearsay. |
| Hook | `SubagentStop` | Sends a sub-agent's final message to hearsay (not in auto mode). |
| Hook | `PreToolUse` (`SubagentHandback`) | Sends the handback to hearsay; a block denies the tool call. |
| Rule | `identify` | Tells Ida who she is and to brief a twin. |

## How it is configured

| Variable | Purpose |
| - | - |
| `HEARSAY_URL` | Base URL of the hearsay server; the hook posts to `${HEARSAY_URL}/hooks/claude-stop`. Unset means no check, with a warning. |
| `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` | Claude Code's limit on consecutive blocks (8) before it ends the turn itself. |

## What it depends on

- **Python >= 3.11 and `uv`**: run the hook script.
- **Hearsay server**: judges each message for consistency, proportionate support and coverage of the ask.
- **`crew` plugin**: supplies `pauli`, `bayard` and `james`.
