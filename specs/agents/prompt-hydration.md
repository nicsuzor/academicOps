---
title: Prompt Hydration
status: ready
---

# Prompt Hydration

Prompt hydration (`hydrate` in `plugins/crew/hooks/handlers.py`) queries the PKB synchronously before user turns in every interactive session so real console prompts, inbound `<channel>` messages, and claude.ai Projects or Duet messages arrive grounded in prior knowledge and decisions.

## Trigger and Exclusions

Fires on `UserPromptSubmit` (`PreInvocation` on `agy`) only when all conditions hold:

- **Eligible session**: The sessions that receive `CORE.md` (`_is_interactive_session`, [startup-core-routing.md](startup-core-routing.md)): top-level `ida`, `crew`-role containers, and unnamed interactive sessions such as Projects coordinators and threads, with empty `agent_id` and no subagent conversation ancestry. The agent name resolves via client payload, Linux `agy` `--agent` ancestry, or `CLAUDE_AGENT_NAME`/`AGY_AGENT_NAME`/`AOPS_AGENT_NAME`.
- **Eligible input**: Real interactive console prompt, unwrapped `<channel ...>` body, the user's own messages in a Projects or Duet envelope (turns opening with `<session-context>`, `<system-note>`, `<wake>`, `<relay>` or `<coordinator-relay>`: `<message trigger="true" from="human" trust="principal">` and relayed `<cited author="user">`, unescaped, outside `<session-context>`), or `/cmd <arg>` (searching `<arg>` whole up to 8 KB); on `agy`, `USER_INPUT` turns at `invocationNum == 0` only (extracting `<USER_REQUEST>` or stripping leading `<CONTEXT_SUMMARY>`).
- **Queued messages**: Messages queued before a Claude Code turn opens arrive as one turn, and `UserPromptSubmit` fires once, for the last (in a project thread, often a status wake). `hydrate` reads the earlier ones from the transcript (`queueTranscriptOnly` user entries since the last reply), and runs one search per message side by side, because joining a long message to a short one can leave the short one with no match. Each earlier message's text passes the same input rules as the hook's own, except that one marked `isMeta` is searched only for the user messages it quotes in a Projects or Duet envelope, and no `author` check applies because transcript entries carry none.
- **Messages sent while a turn is running**: Searched when they get their own `UserPromptSubmit`. On Claude Code 2.1.358, two ordinary messages sent to a headless run during a tool call each got one. In a project thread, two queued during a tool call (a harness note and a relay) shared one, for the last. A headless run in which the first was sent with `shouldQuery: false` did the same, and that first message was not yet in the transcript when the hook ran, so it could not be searched.
- **Excluded (zero PKB calls)**: Named non-`ida` agents, unattended containers and task workers, subagents, `agy` `SYSTEM_MESSAGE` or continuation turns (`invocationNum > 0`), automated wakeups (`loop_wakeup`, `schedule_wakeup`, `poll_event`), non-`<channel>` system turns, Projects or Duet envelopes holding no user message (such as a status wake, or a brief in the coordinator's words alone, which would search on the coordinator's paraphrase), peer/agent/task/command/reminder wrappers (outer or nested inside `<channel>`), bare `/cmd`, and `/pull` / `/crew:pull` (bare or with arguments).

## Hook -> MCP Contract

- **Transport**: One stateless MCP `2026-07-28` streamable-HTTP `tools/call` POST per message searched, to `PKB_MCP_URL` (appending `codemode=off` on HTTPS portal endpoints when unset; no `initialize` handshake or session cache). If `PKB_MCP_URL` is unset, no call runs and the turn proceeds. All readers of `PKB_MCP_URL` (this hook, MCP portal upstreams, and devcontainer `remoteEnv`) speak MCP JSON-RPC `POST` with `Accept: application/json, text/event-stream` rather than REST; pointing a stateless client at a stateful-only server endpoint yields `HTTP 422: Unexpected message, expect initialize request` before reaching tool execution.
- **Payload**: Calls `<PKB_MCP_TOOL_PREFIX>search` (default `pkb_search`; empty `PKB_MCP_TOOL_PREFIX` applies only on non-HTTPS direct routes) with `arguments: {query, detail: "snippet", limit: 5}` only (zero `session_id` argument or `x-session-id` header). Headers carry `MCP-Protocol-Version: 2026-07-28`, `Mcp-Method: tools/call`, `Mcp-Name`, `traceparent`, W3C `baggage` (`session.id`, `agent.id` when subagent-scoped, `prompt.id`), and a non-urllib `User-Agent`; `params._meta` carries `io.modelcontextprotocol/{protocolVersion,clientCapabilities,clientInfo}`, `traceparent`, and `baggage`.
- **Credentials**: Reads `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` strictly from the hook's process environment and sends them as `CF-Access-Client-Id` and `CF-Access-Client-Secret` (never reading credentials from a client's MCP config; unauthenticated when unset so a cloud proxy can inject them). Least privilege is the launcher's responsibility.

## Budgets and Failure Surfacing

- **Bounds**: 5-second connect-and-search timeout; 8 KB (8,192-char) query cap; 8,000-char injected output cap, split equally between the messages that found something (each cut marked truncated).
- **Output**: Advisory context wrapped in `<academicOps PKB search results>` tags; empty or no-match results inject nothing. In two-Ida sessions, face Ida forwards injected results to her twin as separated advisory context (distinct from the user's verbatim request and adding no prescribed search method).
- **Failures**: HTTP 401/403 (naming `CF_ACCESS_CLIENT_ID`/`CF_ACCESS_CLIENT_SECRET`), timeouts, and unreachable endpoints inject a single-line `aops hooks: handler 'hydrate' failed with ...` notice and let the turn proceed with zero fallback routes. When only some of a turn's searches fail, the other results are injected with the notice.
