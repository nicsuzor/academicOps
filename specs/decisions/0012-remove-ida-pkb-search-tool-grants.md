---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# Give Ida the Tools a Working Session Needs, Without Search, Built-in Subagents, or Polling Timers

## Context and Problem Statement

`plugins/ida/agents/ida.md` lists the tools Ida and her twin may use. Claude Code gives a session running as an agent only the tools on that agent's list that the session also has, so the list decides what she can do herself. Crew agents she launches follow their own definitions. Two needs pull on it:

- **Delegation**: In live Claude Code runs, tools left on the list defeated instructions to delegate. Twins called `pkb_search` (5 of 6 runs) and `pkb_locate` (2 of 6) themselves, then `pkb_list_documents` and `pkb_resolve` once those were gone. Face Ida used the unrestricted `Agent` tool to launch the built-in `Explore` subagent, which searched for her. `ScheduleWakeup` let her poll while waiting, and a late wakeup overwrote a finished reply.
- **Doing the work at all**: On 2026-12-28 the owner chose that hosted project sessions run as Ida, and that "Ida's tool list gains the shell and project reply tools." With the narrow list, a hosted project thread that came up as Ida had no shell and could not post a reply, so it fell silent.

How deep subagents may nest decides who can launch the crew. Claude Code reads the limit from `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, whose documented default is 3. The hosted project sessions observed set it to 1. At 1, face Ida can still launch the crew, but her twin has no `Agent` tool.

Which tools should the list name, so that a hosted project session can work and reply as Ida and the three bypasses stay closed? And how does work reach the crew where the twin can't launch it?

### Goal, Principles, and Classification

- **Goal**: A session running as Ida has the shell, file, and project messaging tools its work needs, and can reach every crew role at any subagent depth. Search and listing, built-in subagents, and `ScheduleWakeup` stay unavailable to her on Claude Code.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Know before changing`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2), because the list is a mechanism that holds Ida to her delegation rules, and this loosens it on the owner's direction. No hook and no axiom change.

## Considered Options

- **Change nothing**: A hosted project session running as Ida cannot use a shell or reply.
- **Clarify the instructions only**: No wording can supply a tool the list withholds. For the delegation half, wording alone failed in every release that tried it.
- **Remove the list, so Ida inherits every tool**: The shortest file, and it would cover any tool a client adds later. It also returns `pkb_search`, unrestricted `Agent`, and `ScheduleWakeup`, the three causes above, on every surface.
- **A second agent definition for hosted sessions**: Keeps the narrow list elsewhere, at the cost of two copies of Ida's instructions, and the owner asked for Ida's own list to gain the tools.
- **Add the tools to the one list (chosen)**: Name built-in tools one by one, and admit the hosted project's messaging server whole with a `mcp__<server>__*` entry, which Claude Code documents for this field. That server exists only in hosted project sessions, so the entry does nothing elsewhere, and a new tool on it needs no edit here.

For reaching the crew where the twin can't launch subagents:

- **Change nothing**: The twin is told to delegate and has no way to.
- **Raise the limit**: A deployment can set the variable under `env` in its settings, and in a headless run that overrode a host value of 1. The plugin can't set it, so Ida would still be stuck wherever nobody has. A deployment may do both: with a higher limit the twin launches the crew herself.
- **The twin does all the crew's work herself**: She has no knowledge-base search and can't start a worker, and the workflow organiser is never asked. Two headless runs on a workflow request failed this way.
- **Face Ida launches the crew for her twin (chosen)**: The twin still decides which role is needed, writes the brief, and checks the report, so the chain in [ADR 0017](0017-two-ida-receipt-checking-chain.md) holds at any depth. It costs an extra exchange for each launch.

## Decision Outcome

Chosen options: **add the tools to the one list**, and **face Ida launches the crew for a twin who can't**. `plugins/ida/agents/ida.md` names:

1. **Shell and files**: `Bash`, `Read`, `Write`, `Edit`, `NotebookEdit`, `Grep`, and `Glob`.
2. **Hosted project messaging**: `mcp__hearthbot__*` (replies, cards, checklists, and messages between threads).
3. **Knowledge base**: reading a named record (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), and diagnostics and checking (`pkb_status`, `hearsay_verify_claims`, `hearsay_prose_style_guide`).
4. **Coordination**: `AskUserQuestion`, `Skill`, `TodoWrite`, `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate`, `ToolSearch`, `SendMessage`, and `CronCreate`/`CronList`/`CronDelete` for schedules the user asks for.
5. **Subagents**: `Agent(ida:ida, crew:pauli, crew:james, crew:bayard, crew:worker, ida-telegram:telegram-ida)`, every plugin agent on Claude Code. `crew:worker` stays because the main session's list governs its descendants too, and `crew:james` launches it.

Knowledge-base search, location, listing, resolving, hydration, and writing, unrestricted `Agent`, and `ScheduleWakeup` are not on the list.

**Who does the work** is unchanged where the twin can launch subagents: face Ida hands it to her twin and the twin delegates ([ADR 0017](0017-two-ida-receipt-checking-chain.md)). Where she can't, she hands back the crew role she needs and the brief for it. Face Ida launches that role with the brief word for word and sends its report word for word to the same twin, who checks it and carries on. The work she would have given `crew:james` she does herself where her tools can do it, and hands back otherwise, such as starting a container worker. The `Tool surface` and `Crew launches for the twin` lines in `ida.md` say so.

### Delivery, Leakage, and Placement

- **Audience**: Hosted project sessions running as Ida, face and twin.
- **Delivery**: `plugins/ida/agents/ida.md`, through the build, into the Claude Code, Cowork, and OpenClaw packages (read). On Claude Code 2.1.358, headless sessions running as Ida from the built plugin listed the new built-in tools and every tool of a stand-in server carrying the messaging server's name, with search absent (observed). A real hosted project session: inferred until one is seen.
- **Leakage**: Ida on a terminal, in Cowork, in a container, and on OpenClaw also gains the shell and file tools, because the list is one list. There, instructions alone keep her delegating, and each session's own permission rules still apply. Antigravity's tools are unchanged: `ida.agy.yaml` sets its built-in tools, with no shell and no file writes, and its MCP tools were never filtered. The launch instructions reach every surface and apply only where the twin can't launch subagents.
- **Placement**: The agent's own list is the only place that decides what a session running as her may use. A permission rule cannot add a tool the list leaves out.

### Consequences

- Good, because one list serves every surface, a hosted project session can work and reply as Ida, every crew role stays reachable at any subagent depth, and the three observed bypasses stay closed by the list.
- Bad, because a face Ida or twin with a shell can skip the crew, and only the instructions and the owner's reading of traces will catch it. Where the twin does `crew:james`'s work herself, that work is checked once instead of twice. Each crew launch there costs an extra exchange between the two Idas. Web tools, session scheduling, project memory, and other connectors stay off the list, so work that needs them goes to the crew. A new plugin agent still needs an edit here.
- **What would show this decision wrong**: Ida or her twin doing work in the shell where she could have delegated it; a twin who can't launch subagents doing another role's work, or face Ida rewording a brief or report she passes on; a hosted project session still missing a tool its work needs; or search or built-in subagents reachable again inside a session running as Ida.

## History

- **2026-12-24**: Removed the search, location, listing, resolving, and hydration tools (`6fb994386`, `b560f3ee1`) after twins used them instead of delegating.
- **2026-12-25**: Restored `hearsay_prose_style_guide`, and narrowed unrestricted `Agent` to the six plugin agents after face Ida used `Explore` to search.
- **2026-12-26**: Removed `ScheduleWakeup` after polling wakeups overwrote finished replies.
- **2026-12-28**: The list no longer withholds the shell and file tools. Added them and the hosted project's messaging tools, on the owner's direction that hosted project sessions run as Ida with those tools.
