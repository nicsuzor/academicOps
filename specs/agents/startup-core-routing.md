---
title: Startup Core Routing
status: ready
---

# Startup Core Routing

Defines how ambient core instructions reach framework agents at session start across workspace checkouts and out-of-repo client sessions without duplicating rules into agent persona files.

## Workspace Startup Contract

- **Single workspace entry point**: Root startup files (`AGENTS.md`, or `CLAUDE.md` where Claude Code expands `@<path>` imports up to 4 hops) link to workspace `.agents/CORE.md`. Antigravity and OpenClaw ingest `AGENTS.md` / `CLAUDE.md` natively at startup.
- **Raw persona pass-through**: Agent definitions under `plugins/*/agents/*.md` contain persona-specific instructions only; client build adapters pass agent markdown bodies through raw without inlining shared core text.

## Plugin-Scoped `SessionStart` Injection

When agents run outside a repository checkout, workspace startup files are unreachable. Plugins that require ambient core or channel routing inject a plugin-scoped `CORE.md` at `SessionStart`, while domain skill plugins remain hookless:

| Plugin | `SessionStart` Hook | Injected Content |
| :- | :- | :- |
| `plugins/crew` | `plugins/crew/hooks/handlers.py`: `session_start` (Claude Code, `agy`) + `agy_session_pointer` (`PreInvocation` subagent fallback on `agy`) | `plugins/crew/CORE.md` (and `.ida.delivered` marker) strictly on interactive Ida / `crew`-role sessions (omitted for non-Ida named agents such as `james`/`pauli`/`headless-bare`, non-`crew` `POLECAT_ROLE`, and unnamed polecat task/container sessions); session metadata, workspace `.agents/CORE.md` when present, optional telemetry/image-staleness warnings, credential isolation notice, and session ID export on all sessions (`agy_session_pointer` delivers caller metadata to subagents on `PreInvocation`). |
| `plugins/ida-telegram` | `SessionStart` (Claude Code) | `plugins/ida-telegram/CORE.md`. |
| `plugins/tools` | None (hookless) | None; ships no `CORE.md` and registers no `SessionStart` hook. |

## Admission Contract for Plugin `CORE.md`

Startup text is paid for by every session, so each surface has a size budget:

| Surface | Budget |
| :- | :- |
| `plugins/crew/CORE.md` | ≤ 12 lines and < 1.2 KB |
| Any other plugin `CORE.md` | ≤ 20 lines |
| Workspace `.agents/CORE.md` | ≤ 15 lines |
| Each agent definition (`plugins/*/agents/*.md`), frontmatter included | ≤ 20 lines |
| Axiom files marked `trigger: always_on`, combined | < 2 KB |

Operational detail belongs in skills and MCP tool schemas, which load only when used. Every startup-injected plugin `CORE.md` must also satisfy four tests:

1. **Valuable to all target agents** in the sessions where that `CORE.md` is injected (role-specific cores such as `plugins/crew/CORE.md` are gated at `SessionStart` to their target role; no directives targeting excluded roles or hardcoded actor invokes).
2. **Filled in and working**: every referenced skill, tool, or endpoint is active.
3. **No duplication**: omits universal axiom bodies, persona rules, and repo-local conventions.
4. **Nothing extraneous**: omits incident history, rationale, and background prose.
