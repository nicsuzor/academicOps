---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# Give Ida the Tools a Working Session Needs, Without Search, Built-in Subagents, or Polling Timers

## Context and Problem Statement

`plugins/ida/agents/ida.md` lists the tools Ida and her twin may use. Claude Code gives a session running as an agent only the tools on that agent's list that the session also has, so the list decides what the whole session can do. Two needs pull on it:

- **Delegation**: In live Claude Code runs, tools left on the list defeated instructions to delegate. Twins called `pkb_search` (5 of 6 runs) and `pkb_locate` (2 of 6) themselves, then `pkb_list_documents` and `pkb_resolve` once those were gone. A main Ida used the unrestricted `Agent` tool to launch the built-in `Explore` subagent, which searched for her. `ScheduleWakeup` let her poll while waiting, and a late wakeup overwrote a finished reply.
- **Doing the work at all**: On 2026-12-28 the owner chose that hosted project sessions run as Ida, and that "Ida's tool list gains the shell and project reply tools." With the narrow list, a hosted project thread that came up as Ida had no shell and could not post a reply, so it fell silent. Hosted project threads also cap subagent depth at one (observed on Claude Code 2.1.358), so Ida's twin has no `Agent` tool there and nobody to hand the work to.

Which tools should the list name, so that a hosted project session can do its work as Ida and the three bypasses stay closed?

### Goal, Principles, and Classification

- **Goal**: A session running as Ida has the shell, file, project, and knowledge-base write tools its work needs. Search and listing, built-in subagents, and `ScheduleWakeup` stay unavailable to her on Claude Code.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Know before changing`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2), because the list is a mechanism that holds Ida to her delegation rules, and this loosens it on the owner's direction. No hook and no axiom change.

## Considered Options

- **Change nothing**: A hosted project session running as Ida cannot use a shell or reply.
- **Clarify the instructions only**: No wording can supply a tool the list withholds. For the delegation half, wording alone failed in every release that tried it.
- **Remove the list, so Ida inherits every tool**: The shortest file, and it would cover any tool a client adds later. It also returns `pkb_search`, unrestricted `Agent`, and `ScheduleWakeup`, the three causes above, on every surface.
- **A second agent definition for hosted sessions**: Keeps the narrow list elsewhere, at the cost of two copies of Ida's instructions, and the owner asked for Ida's own list to gain the tools.
- **Add the tools to the one list (chosen)**: Name built-in and knowledge-base tools one by one, and admit each hosted project server whole with a `mcp__<server>__*` entry, which Claude Code documents for this field. The project servers exist only in hosted project sessions, so those entries do nothing elsewhere, and new tools on them need no edit here.
- **Admit the whole knowledge-base server with `mcp__pkb__*`**: One line instead of ten, but it returns search and listing.

## Decision Outcome

Chosen option: **add the tools to the one list**. `plugins/ida/agents/ida.md` names:

1. **Shell and files**: `Bash`, `Read`, `Write`, `Edit`, `NotebookEdit`, `Grep`, and `Glob`.
2. **Hosted project servers**: `mcp__hearthbot__*` (replies, cards, checklists, and messages between threads), `mcp__claude-code-remote__*` (sessions and scheduling), and `mcp__memory__*` (project memory).
3. **Knowledge base**:
   - reading a named record: `pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`;
   - writing: `pkb_append`, `pkb_claim_task`, `pkb_create`, `pkb_create_task`, `pkb_decompose_task`, `pkb_edit_body`, `pkb_release_task`, `pkb_update_body`, `pkb_update_task`, `pkb_upsert_section`;
   - diagnostics and checking: `pkb_status`, `hearsay_verify_claims`, `hearsay_prose_style_guide`.
4. **Coordination**: `AskUserQuestion`, `Skill`, `TodoWrite`, `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate`, `ToolSearch`, `SendMessage`, and `CronCreate`/`CronList`/`CronDelete` for schedules the user asks for.
5. **Subagents**: `Agent(ida:ida, crew:pauli, crew:james, crew:bayard, crew:worker, ida-telegram:telegram-ida)`, every plugin agent on Claude Code. `crew:worker` stays because the main session's list governs its descendants too, and `crew:james` launches it.

Knowledge-base search, location, listing, resolving, hydration, and deletion, unrestricted `Agent`, and `ScheduleWakeup` are not on the list.

**Who does the work** is unchanged where the crew can be reached: main Ida hands it to her twin and the twin delegates ([ADR 0017](0017-two-ida-receipt-checking-chain.md)). Where the twin cannot launch subagents, she does the crew's part herself. The `Tool surface` line in `ida.md` says so, because the old line, that they have "no shell or web access", is no longer true, and because without it a hosted project thread has an instruction to delegate and no way to follow it.

### Delivery, Leakage, and Placement

- **Audience**: Hosted project sessions running as Ida, main and twin.
- **Delivery**: `plugins/ida/agents/ida.md`, through the build, into the Claude Code, Cowork, and OpenClaw packages (read). On Claude Code 2.1.358, headless sessions running as Ida from the built plugin listed the new built-in tools and every tool of stand-in servers carrying the project servers' names, with search absent (observed). A real hosted project session: inferred until one is seen.
- **Leakage**: Ida on a terminal, in Cowork, in a container, and on OpenClaw also gains the shell, file, and knowledge-base write tools, because the list is one list. There, instructions alone keep her delegating, and each session's own permission rules still apply. Antigravity is unchanged: `ida.agy.yaml` sets its built-in tools, with no shell and no file writes, and its MCP tools were never filtered.
- **Placement**: The agent's own list is the only place that decides what a session running as her may use. A permission rule cannot add a tool the list leaves out.

### Consequences

- Good, because one list serves every surface, a hosted project session can work and reply as Ida, and the three observed bypasses stay closed by the list.
- Bad, because a main Ida or twin with a shell can skip the crew, and only the instructions and the owner's reading of traces will catch it. In a hosted project thread the twin cannot reach the workflow organiser or search the knowledge base; she has only what prompt hydration supplied and what her instructions name. Web tools and other connectors also stay off the list. A new plugin agent or knowledge-base write tool still needs an edit here.
- **What would show this decision wrong**: Ida or her twin doing work in the shell where she could have delegated it; a hosted project session still missing a tool its work needs; search or built-in subagents reachable again inside a session running as Ida; or hosted threads regularly stalling because the twin cannot reach the crew.

## History

- **2026-12-24**: Removed the search, location, listing, resolving, and hydration tools (`6fb994386`, `b560f3ee1`) after twins used them instead of delegating.
- **2026-12-25**: Restored `hearsay_prose_style_guide`, and narrowed unrestricted `Agent` to the six plugin agents after a main Ida used `Explore` to search.
- **2026-12-26**: Removed `ScheduleWakeup` after polling wakeups overwrote finished replies.
- **2026-12-28**: The list no longer withholds the shell, file, and knowledge-base write tools. Added them and the hosted project servers, on the owner's direction that hosted project sessions run as Ida with those tools.
