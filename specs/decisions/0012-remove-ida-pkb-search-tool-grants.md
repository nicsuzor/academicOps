---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
---

# Restrict Ida's Tool Allowlist to Named-Record Reads, Authorized Subagents, and Non-Polling Tools

## Context and Problem Statement

`plugins/ida/agents/ida.md` restricts Ida and her twin to reading already-named knowledge-base records (routing all search, discovery, and task placement to `crew:pauli`), forbids polling or wakeup timers while waiting on subagents, and limits delegation to authorized plugin agents. Inherited frontmatter `tools:` grants repeatedly defeated those prose instructions in live Claude Code verification:

- **Direct search and discovery pivots**: Fast-tier Claude twins called `mcp__pkb__pkb_search` (`5/6` runs) and `mcp__pkb__pkb_locate` (`2/6`) directly in `v2.0.1-rc.16` and `rc.17` despite earlier prose fixes (`4ca8f8519`, `943096fcc`, [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)); after `pkb_search` and `pkb_locate` were removed, `5/5` fast-tier twins pivoted in `rc.19` to `pkb_list_documents` (`20` calls) and `pkb_resolve` (`3/5`).
- **Built-in subagent bypass**: With all six search/discovery tools removed (`0/7` direct bypasses in `rc.20`), mid-tier Face Ida bypassed the stripped allowlist in `rc.23` (`p4-r3`) by calling unrestricted `Agent` with Claude Code's built-in `Explore` subagent, which inherited full session MCP tools and ran widened `pkb_search` and `pkb_locate` calls undisclosed.
- **Polling wakeup overwrites**: Retaining `ScheduleWakeup` alongside `CronCreate`/`CronList`/`CronDelete` let mid-tier Claude Face Ida schedule polling wakeups while waiting in `rc.29`, firing post-completion and overwriting a finished reply.

How should `plugins/ida/agents/ida.md` align its frontmatter `tools:` allowlist with Ida's delegation and non-polling rules without breaking named-record reads, user-requested cron schedules, or crew subagent workflows?

### Goal, Principles, and Classification

- **Goal**: Narrow `plugins/ida/agents/ida.md` frontmatter `tools:` so search, discovery, listing, prompt-retrieval, built-in subagent spawning, and dynamic polling wakeups are mechanically unavailable on Claude Code and OpenClaw, while preserving named-record reads, diagnostics, claim-checking and style-guide tools, cron scheduling, and the complete 7-agent plugin delegation allowlist (alongside `plugins/ida/agents/summary-checker.md`'s non-spawning read/check allowlist).
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrows `plugins/ida/agents/ida.md`'s frontmatter `tools:` allowlist to enforce existing delegation and wait boundaries via permissions (matching the owner's 2026-12-25 principle that permissions enforce restrictions better than prose), with zero hooks and zero universal axiom edits under `plugins/crew/rules/`.

## Considered Options

- **Option 1: Change nothing** -- Leaves search/discovery MCP grants, bare `Agent`, and `ScheduleWakeup` exposed in Ida's tool schema, sustaining all three observed bypass classes.
- **Option 2: Clarify or strengthen `plugins/ida/agents/ida.md` prose only** -- Repeatedly failed across `rc.8`, `rc.16`, `rc.17`, `rc.19`, `rc.23`, and `rc.29` while leaving unused bypass tools in the active tool schema.
- **Option 3: Narrow `plugins/ida/agents/ida.md` `tools:` to named-record reads, diagnostics/hearsay tools, cron tools without `ScheduleWakeup`, and the 7-agent plugin `Agent(...)` allowlist, with a non-spawning read/check allowlist on `summary-checker.md` (chosen)** -- Closes all three bypass vectors by frontmatter subtraction with zero build-code, hook, axiom, or `agy` regressions.
- **Option 4: Also remove `pkb_get_*`, denylist `disallowedTools: Agent(Explore)`, add agent-name `PreToolUse` hooks, or split Face and Twin agent files (or drop `crew:worker` to 5 agents)** -- Removing `pkb_get_*` breaks named-record and style-guide reads; `disallowedTools` misses other built-ins and strips `agy` delegation in `build/tools.py`; agent-name hooks violate `.agents/rules/enforcement-changes.md`; and live Claude Code `2.1.352` testing refuted splitting Face and Twin because main-thread `--agent ida:ida`'s `Agent(...)` propagates session-wide to all descendants (while subagent `Agent(...)` lists are ignored), so omitting `crew:worker` blocks `crew:james -> crew:worker` without mechanically separating Twin from `crew:james`.

## Decision Outcome

Chosen option: **Option 3**.

### Allowlist Contract (`plugins/ida/agents/ida.md`)

`plugins/ida/agents/ida.md` declares 19 frontmatter `tools:` entries:

1. **Removed knowledge-base discovery and polling grants**: `mcp__pkb__pkb_search`, `mcp__pkb__pkb_locate`, `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`, and `ScheduleWakeup` are absent.
2. **Retained `mcp__pkb__*` grants (6 entries)**:
   - Named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), used only after downward congruence clears to orient on an already-named non-workflow record (`plugins/ida/agents/ida.md` `Tool surface`) and to read named style-guide records (`plugins/ida/skills/rewrite/SKILL.md`).
   - Non-searching diagnostics (`pkb_status`), claim checking (`hearsay_verify_claims`), and fallback prose registers (`hearsay_prose_style_guide`).
3. **Retained native grants and 7-agent `Agent(...)` allowlist (13 entries)**:
   - `AskUserQuestion`, `Skill`, `TodoWrite`, `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate`, `ToolSearch`, `SendMessage`, and `CronCreate`/`CronList`/`CronDelete` (for user-requested recurring schedules).
   - `Agent(ida:ida, ida:summary-checker, crew:pauli, crew:james, crew:bayard, crew:worker, ida-telegram:telegram-ida)` -- every Claude Code plugin agent across `plugins/`, blocking built-in `Explore`, `Plan`, and `general-purpose` (including omitted-`subagent_type` calls) on both Face Ida and nested Twin `ida:ida`. Keeping `crew:worker` lets `crew:james` invoke it inside Ida sessions; `crew:worker` (`plugins/crew/agents/worker.claude.md`) is strictly non-shell ([ADR 0018](0018-allow-sandboxed-shell-commands-in-crew-worker.md)) and grants zero MCP tools (`headless-bare.agy.md` sets `inheritMcp: false` and `inheritCustomizations: false`). `plugins/ida/agents/summary-checker.md` ([ADR 0017](0017-two-ida-receipt-checking-chain.md)) declares 5 non-spawning read/check entries (`Skill`, `ToolSearch`, `mcp__pkb__hearsay_verify_claims`, `mcp__pkb__pkb_get_document`, `mcp__pkb__pkb_get_task`; `summary-checker.agy.yaml` declares `read_file`).

### Delivery, Leakage, and Placement

- **Audience**: Face Ida, nested Twin `ida:ida`, and `summary-checker` on Claude Code, Cowork, and OpenClaw.
- **Delivery**: `plugins/ida/agents/{ida,summary-checker}.md` -> `build/tools.py` and `build/clients/{claude,openclaw}.py` into `dist/ida-claude`, `dist/cowork/ida`, `dist/ida-openclaw`, and `dist/openclaw/ida` (`read`; `observed` in `claude plugin validate` and live `v2.0.1-rc.20`/`rc.24` Claude Code `2.1.352` runs; OpenClaw runtime enforcement `inferred`). On `agy`, `plugins/ida/agents/{ida,summary-checker}.agy.yaml` replace `tools:` before `process_agent_tools_agy` runs and MCP tools attach unfiltered, so `agy` stays governed by narrow native tools plus agent instructions (`observed` `0/7` bypasses in `rc.20` and `0/3` in `rc.23`). `UserPromptSubmit` hydration in `plugins/crew/hooks/handlers.py` calls over HTTP outside agent `tools:` and is unaffected.
- **Leakage**: Outside `--agent ida:ida` sessions, none (standalone `crew` and default sessions keep unrestricted `Agent`, while `ida:ida` spawned as a subagent from an unrestricted main session ignores its own `Agent(...)` list on Claude Code `2.1.352`). Inside `--agent ida:ida` sessions, Claude Code `2.1.352` propagates main-thread `Agent(...)` session-wide to all descendant subagents (`observed` via identical tool-schema hashes across Face, Twin, `crew:james`, and `crew:bayard`):
  - Descendant `crew:*` subagents cannot spawn built-in `Explore`, `Plan`, or `general-purpose`, and no allowlisted plugin agent is mechanically read-only, so in-session reviewers (such as `crew:james`) act read-only by brief and pass explicit `subagent_type` ([ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md); when `crew:pauli` lacks a spawning tool at subagent depth, `#3973`, it returns plans to its caller per `q/SKILL.md` and [ADR 0017](0017-two-ida-receipt-checking-chain.md)).
  - All 7 allowlisted targets remain mechanically reachable by descendant `crew:*` subagents, so peer-crew routing through Twin stays instruction-governed ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Claude Code and OpenClaw Ida sessions; no narrower per-subagent `tools:` mechanism exists on Claude Code `2.1.352`.

### Consequences

- Good, because knowledge-base search/discovery pivots, built-in `Explore`/`Plan`/`general-purpose` bypasses, and `ScheduleWakeup` wait-polling overwrites are blocked mechanically on Claude Code with zero hooks, build hacks, or axiom edits.
- Bad, because `agy` MCP attachment remains unfiltered (instruction-governed), callers passing only an unresolved title must route through `crew:pauli`, session-wide `Agent(...)` inheritance removes built-in `Explore`/`Plan` from descendant `crew:*` subagents inside `--agent ida:ida` without mechanically separating peer-crew calls, and adding a future plugin agent target requires updating `ida.md`.
- **What would show this decision wrong**: Legitimate named-record reads or `CronCreate` schedules failing, twins guessing aliases in `pkb_get_document` or `agy` twins searching directly, built-in `Explore`/`Plan`/`general-purpose` remaining spawnable inside `--agent ida:ida`, or allowed in-session review workflows failing under the 7-agent allowlist.

## History

- **2026-12-24**: Removed `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` (`6fb994386`), then removed `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` (`b560f3ee1`) after fast-tier Claude twins pivoted to listing and resolution in `rc.19` (`0/7` bypasses in `rc.20`).
- **2026-12-25**: Restored `mcp__pkb__hearsay_prose_style_guide` for `rewrite/SKILL.md`, narrowed bare `Agent` to the 6-agent allowlist (`Agent(ida:ida, crew:pauli, crew:james, crew:bayard, crew:worker, ida-telegram:telegram-ida)`) after `rc.23` `p4-r3`'s `Explore` bypass and `2.1.352` session-wide inheritance probe, and verified blocking/routing/review behavior live on `rc.24`.
- **2026-12-26**: Removed unused `ScheduleWakeup` from `plugins/ida/agents/ida.md` (`20 -> 19` entries, keeping `CronCreate`/`CronList`/`CronDelete`) after `rc.29` post-completion wakeup overwrites.
- **2026-12-28**: Added `ida:summary-checker` to `plugins/ida/agents/ida.md`'s `Agent(...)` allowlist (7 plugin agents, 19 `tools:` entries total) alongside `summary-checker.md`'s 5-entry non-spawning read/check allowlist ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).
