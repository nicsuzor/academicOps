---
title: Prompt Hydration
status: ready
---

# Prompt Hydration

Prompt hydration (`hydrate` in `plugins/ida/hooks/hydrate.py`) queries the PKB synchronously once per root user prompt in interactive sessions (skipping subagents and tool continuations) so real console prompts and inbound `<channel>` messages arrive grounded in prior knowledge and decisions.

## Trigger and Exclusions

Fires on `UserPromptSubmit` (`PreInvocation` on `agy`) only when all conditions hold:

- **Eligible session**: The sessions that receive `CORE.md` (`is_interactive_session` in `plugins/ida/hooks/_common.py`, [startup-core-routing.md](startup-core-routing.md)): top-level `ida`, `crew`-role containers, and unnamed interactive sessions, with empty `agent_id` and no subagent conversation ancestry. The agent name resolves via client payload, Linux `agy` `--agent` ancestry, or `CLAUDE_AGENT_NAME`/`AGY_AGENT_NAME`/`AOPS_AGENT_NAME`.
- **Eligible input**: Real interactive console prompt, unwrapped `<channel ...>` body, or `/cmd <arg>` (searching `<arg>` whole up to 8 KB); on `agy`, `USER_INPUT` turns at `invocationNum == 0` only (extracting `<USER_REQUEST>` or stripping leading `<CONTEXT_SUMMARY>`).
- **Excluded (zero PKB calls)**: Named non-`ida` agents, unattended containers and task workers, subagents, `agy` `SYSTEM_MESSAGE` or continuation turns (`invocationNum > 0`), automated wakeups (`loop_wakeup`, `schedule_wakeup`, `poll_event`), non-`<channel>` system turns, peer/agent/task/command/reminder wrappers (outer or nested inside `<channel>`), bare `/cmd`, and `/pull` / `/ida:pull` / `/crew:pull` (bare or with arguments).

## Hook -> MCP Contract

- **Transport**: One stateless MCP `2026-07-28` streamable-HTTP `tools/call` POST per prompt, to `PKB_MCP_URL` (appending `codemode=off` on HTTPS portal endpoints when unset; no `initialize` handshake, session cache, or tracer-state coupling). If `PKB_MCP_URL` is unset, no call runs and the turn proceeds.
- **Payload**: Calls `<PKB_MCP_TOOL_PREFIX>search` (default `pkb_search`; empty `PKB_MCP_TOOL_PREFIX` applies only on non-HTTPS direct routes) with `arguments: {query, detail: "snippet", limit: 5}` only. Headers carry `MCP-Protocol-Version: 2026-07-28`, `Mcp-Method: tools/call`, `Mcp-Name`, and a non-urllib `User-Agent`; `params._meta` carries `io.modelcontextprotocol/{protocolVersion,clientCapabilities,clientInfo}`.
- **Credentials**: Reads `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` strictly from the hook's process environment and sends them as `CF-Access-Client-Id` and `CF-Access-Client-Secret` (never reading credentials from a client's MCP config; unauthenticated when unset so a cloud proxy can inject them).

## Budgets and Failure Surfacing

- **Bounds**: 10-second connect-and-search timeout; 8 KB (8,192-char) cap on the query; 8,000-char injected output cap (marked truncated if exceeded).
- **Output**: Advisory context wrapped in `<academicOps PKB search results>` tags. An empty search adds `No match in the PKB for: "<start of the text searched>"`.
- **Failures**: HTTP 401/403 (naming `CF_ACCESS_CLIENT_ID`/`CF_ACCESS_CLIENT_SECRET`), timeouts, unreachable endpoints, replies that hold no search result, and `reranker_degraded` failures inject a single-line `aops hooks: handler 'hydrate' failed with ...` notice and let the turn proceed with zero fallback routes.
