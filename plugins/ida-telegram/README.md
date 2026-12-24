# ida-telegram

Connects Telegram chats, forum topics, voice notes, Bot API 10.1-10.4 Rich Messages and HTML Widgets, and the Mini App dashboard to the primary conversational agent.

## Architecture

```mermaid
flowchart TD
    User(["User on Telegram / Mini App"])
    BotAPI[("Telegram Bot API 10.1-10.4")]
    Hearsay[("Claim Checker (HEARSAY_URL)")]
    Voice["VOICE_TRANSCRIBE / SPEAK_CMD"]

    subgraph S1["1. Session and MCP Startup"]
        Claude["Claude Code"] -->|"Spawn bun server.ts (stdio)"| MCP["ida-telegram MCP (primary)"]
        MCP -->|"Return instructions + resources + tools"| Main["Main Agent Session"]
        MCP -->|"Lock poller + start HTTP/SSE"| MiniApp["Loopback Mini App (/api/app/*)"]
    end

    subgraph S2["2. Inbound Turn"]
        Poller["Auth Guard, Poller, Store"] -->|"Emit claude/channel event"| Main
    end

    subgraph S3["3. Permissions and Telegram-Ida"]
        Claude <-->|"Permission request / decision"| Perm["PermissionRelay"]
        Main -.->|"Optional: load telegram skills"| Main
        Main -.->|"Instructed: brief + args + evidence"| TIda["Subagent telegram-ida"]
        TIda -.->|"Instructed: return defects if invalid"| Main
        TIda -.->|"Instructed: call Telegram MCP tool"| ToolExec["Tool Executor"]
        Main -.->|"Unblocked if instruction skipped"| ToolExec
    end

    subgraph S4["4. Pre-Send Gate and Delivery"]
        ToolExec -->|"ask_user / close_question"| Broker["QuestionBroker"]
    end

    User -->|"Message, voice, reaction, tap"| BotAPI
    User <-->|"Mini App review or answer"| MiniApp
    BotAPI -->|"Long-poll getUpdates"| Poller
    Poller -->|"Set 👀 + save inbound prompt"| BotAPI
    Poller -->|"Voice note: transcribe"| Voice
    MiniApp -->|"Emit claude/channel event"| Main
    Perm <-->|"Approval card and SSE"| BotAPI
    Perm <-->|"Review SSE and decision"| MiniApp
    ToolExec -->|"send_rich_message: POST /adjudicate"| Hearsay
    Hearsay -->|"PASS sends; else refuses"| ToolExec
    ToolExec -->|"Voice reply: synthesize OGG"| Voice
    ToolExec -->|"Rich message, widget, thread, media"| BotAPI
    Broker <-->|"Card and Mini App SSE"| BotAPI
    Broker <-->|"Sync question SSE"| MiniApp
    Broker -->|"Async answer -> channel event"| Main
    BotAPI -->|"Deliver to chat"| User
```

Solid arrows (`-->`) mark mechanical stdio MCP, HTTP, or Bot API execution; dashed arrows (`-.->`) mark instruction-directed or optional agent routing.

- **Role gating:** Only the primary instance (`IDA_TELEGRAM_ROLE=primary`) registers tools, acquires the host polling lock, and exposes the loopback Mini App API; non-primary instances remain inert.
- **Channel transport:** Inbound Telegram updates from allowlisted user IDs mark arrival with `👀`, transcribe voice notes or fetch attachments, and deliver events into the agent turn queue. Outbound answers and reports use Rich Messages (`send_rich_message`) or private-chat streaming drafts (`send_message_draft`), while interactive questions and decisions (`ask_user`) default to Rich Message cards (`presentation: 'widget'` sends a Profile-1 HTML Widget), synchronized with the Mini App API.
- **Claim check before sending:** With `HEARSAY_URL` set, `send_rich_message` asks the claim-checking service to judge the draft (including collapsed `<details>` sections, while voice replies, excerpts, and short turn logs continue to skip them) before anything reaches Telegram. Inbound prompts are persisted in full (not the 240-character turn log) and indexed by chat, message, and thread while skipping system-only notices. The `ask` resolves in order: (1) if `proactive: true`, the required `ask` framed as a standing instruction (answering no inbound ask; fails closed if omitted or blank); (2) the recorded inbound prompt for `reply_to` when set and found; (3) an explicit non-empty `ask`; (4) the latest recorded inbound prompt in the target thread, falling back to latest in the chat. The check gives up 5 seconds before the tool deadline so a slow service produces an error rather than a late send.
- **Tool deadlines:** Every MCP tool enforces a 30-second execution deadline and 25-second Bot API request timeout except file-upload tools (`send_photo`, `send_document`, `send_video`, `send_animation`, `send_media_group`, `send_audio`, `send_video_note`, and `send_rich_message` when uploading existing local files via multipart form data).

## What it provides

| Kind | Name | Purpose |
| :- | :- | :- |
| Agent | `telegram-ida` | The only agent that calls Telegram tools; checks the brief against `telegram://instructions` and sends the draft unchanged or returns its defects. |
| Skill | `telegram` | Guides message-kind selection across Rich Messages, streaming Rich drafts, HTML Widgets, interactive buttons, reactions, threads, voice, and bot commands. |
| Skill | `menu-proposal` | Reviews telemetry and available skills to propose and configure the native Telegram bot command menu. |
| Skill | `refresh-questions` | Sweeps pending Mini App questions against external state, closes settled items with cited reasons, and checks recommendation context. |
| Instructions | `instructions/instructions.md` | Served as MCP `InitializeResult.instructions` and `telegram://` resources (`resources/list`, `resources/read`). |
| MCP Server | `ida-telegram` | Exposes outbound messaging, Rich Message, HTML Widget, media, poll, thread, reaction, and question (`ask_user`, `list_questions`, `close_question`) tools alongside `notifications/claude/channel` inbound events and permission relays. |
| HTTP API | Mini App backend (`/api/app/*`) | Loopback server backing Details pages, tool permission approvals, PR diff review actions, interactive Question settlements, Anchor status, and session stop signals via SSE. |

## Configuration

Variables load from the environment and `$STATE_DIR/.env` (environment variables override `$STATE_DIR/.env`):

| Variable | Purpose | Default / Requirement |
| :- | :- | :- |
| `MINI_APP_URL` (`IDA_WEB_URL`) | Public HTTPS URL reaching the plugin Mini App server. | Required; fails to start if unset (no default). |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token for polling and outbound calls. | Required for live Telegram connectivity; empty disables polling. |
| `IDA_TELEGRAM_ROLE` | Enables primary poller, MCP tools, and HTTP server when set to `primary`. | Unset (inert non-primary mode). |
| `ALLOWED_USER_IDS` (`TELEGRAM_ALLOW_FROM`) | Space- or comma-separated authorized Telegram numeric user IDs. | Empty list (drops all updates). |
| `TELEGRAM_API_BASE_URL` | Custom Bot API endpoint base URL. | `https://api.telegram.org` |
| `STATE_DIR` | Persistent directory for chat state, questions, details, inbox audio, and `.env`. | `~/.claude/channels/telegram` |
| `PORT` | Loopback HTTP port (`127.0.0.1`) for the Mini App API server. | `8093` |
| `VOICE_REPLIES` | Outbound voice synthesis policy (`off`, `mirror`, or `always`). | `mirror` |
| `HEARSAY_URL` | Base URL of the claim-checking service. When set, `send_rich_message` first posts the draft and resolved `ask` (`proactive` + standing-instruction `ask`, `reply_to` inbound prompt, explicit `ask`, or latest in target thread then chat) to `${HEARSAY_URL}/adjudicate` and sends only on a `PASS` verdict; a failed check is returned as a tool error and nothing is sent. | Unset (no check) |
| `VOICE_TRANSCRIBE_CMD` | Executable used to transcribe inbound voice notes. | Resolves `transcribe.sh` from `$STATE_DIR` or standard bin paths. |
| `VOICE_SPEAK_CMD` | Executable used to synthesize outbound OGG/Opus voice replies. | Resolves bundled `scripts/speak.sh` or `$STATE_DIR/speak.sh`. |
| `ASSEMBLY_AI_API_KEY` | Not read by the plugin; available to a `transcribe.sh` you supply (none ships with the plugin). | No default. |
| `GEMINI_API_KEY` | API key passed to the default Gemini speech synthesis script. | No default. |
| `GEMINI_TTS_MODEL` | Gemini TTS model ID used by `scripts/speak.sh`. | Required when using Gemini TTS; fails fast if unset. |
| `GEMINI_TTS_VOICE` | Prebuilt Gemini TTS voice name used by `scripts/speak.sh`. | `Aoede` |
| `TELEGRAM_BOT_COMMANDS` | Explicit JSON array overriding the auto-discovered skill command menu. | Auto-discovered from installed skills. |
| `TELEGRAM_AUTO_INTERRUPT` | Cancels active turns on new free-text messages unless set to `"false"`. | Enabled (`!== "false"`). |
| `IDA_NAME` (`INSTANCE_NAME`, `INSTANCE_ID`) | Instance identifier appended to Mini App URLs. | Unset. |
| `GITHUB_TOKEN` | GitHub token used to fetch PR diffs in the Mini App Review tab. | Unset. |
| `IDA_BRIDGE_TOKEN` (`BRIDGE_TOKEN`) | Shared bearer/header secret for authenticated Mini App bridge requests. | Unset. |
| `CF_ACCESS_TEAM_DOMAIN` (`CF_ACCESS_TEAM_NAME`), `CF_ACCESS_AUD`, `CF_ACCESS_ALLOWED_EMAILS`, `CF_ACCESS_CERTS_URL`, `CF_ACCESS_KEYS` (`CF_ACCESS_PUBKEY`) | Cloudflare Access JWT verification settings for perimeter authentication on `/api/app/*`. | Unset. |

## Dependencies

- **Bun runtime:** Executes the stdio MCP server, Telegram bot poller, and HTTP server.
- **Telegram Bot API 10.1-10.4:** Required for Rich Messages, private-chat Rich drafts, and Profile-1 HTML Widgets.
- **Public HTTPS reverse proxy or tunnel:** Routes external Telegram Mini App traffic to `127.0.0.1:$PORT` at `MINI_APP_URL`.
- **Voice tooling (`ffmpeg` with `libopus`, `python3 >= 3.10`, `uv` / `assemblyai`):** Required when voice transcription or spoken replies are enabled.
