---
title: Startup Core Routing
status: ready
---

# Startup Core Routing

Defines how ambient core instructions reach framework agents at session start across workspace checkouts and out-of-repo client sessions without duplicating rules into agent persona files.

Which rules and instructions each surface loads, at project, plugin and personal level, is in the [README table](../../README.md#hooks-rules-and-instructions).

## Workspace Startup Contract

- **Single workspace entry point**: Root startup files (`AGENTS.md`, or `CLAUDE.md` where Claude Code expands `@<path>` imports up to 4 hops) link to workspace `.agents/CORE.md`. Antigravity and OpenClaw ingest `AGENTS.md` / `CLAUDE.md` natively at startup.
- **Raw persona pass-through**: Agent definitions under `plugins/*/agents/*.md` contain persona-specific instructions only without duplicating shared rules, conforming to [ADR 0015](../decisions/0015-reference-instructions-by-function.md). Client build adapters pass agent markdown bodies through, validating and stripping optional build-only `receiver_check: custom` (`has_custom_receiver_check` in `build/agents.py`); `build/clients/agy.py` also performs a narrow `ida:` prefix strip on agent/skill names in agent bodies and skill markdown files (`skills/**/*.md`) and ensures `# Agent System Instructions` precedes the body.
- **Agent `tools:` token cost and translation**: Leave `tools:` unset on general agents so MCP tools stay deferred (~8 tokens per name versus ~296 tokens eagerly per tool schema; Code Mode portals expose a fixed handful of generic tools regardless of upstream count). `build/tools.py` translates only `tools` and `disallowedTools` (other permission keys pass through inert). On `agy`, an unrecognized `model` key drops the agent definition so `--agent` falls back to an unnamed session.

## Plugin-Scoped `SessionStart` Injection

When agents run outside a repository checkout, workspace startup files are unreachable. Plugins that require ambient core or channel routing inject a plugin-scoped `CORE.md` at `SessionStart`, while domain skill plugins remain hookless:

| Plugin | `SessionStart` Hook | Injected Content & Base-Layer Delivery |
| :- | :- | :- |
| `plugins/ida` | `plugins/ida/hooks/handlers.py`: `session_start` (Claude Code, `agy`; zero hooks on OpenClaw) | Trimmed `plugins/ida/CORE.md` (tool and failure hygiene only, omitting mandatory `/reify` orchestration which lives in the additive `plugins/ida/agents/ida.md` Serious persona) on interactive Ida, `crew`-role, and unnamed interactive sessions (omitted for named non-Ida agents, non-`crew` `POLECAT_ROLE`, and polecat container/task sessions); session metadata, workspace `.agents/CORE.md` when present, credential isolation, image-staleness warnings, unset-config notices (`PKB_MCP_URL`, tracing, `HEARSAY_URL`), and session ID export on all sessions. Ships universal axioms (`plugins/ida/rules/`), all 27 skills, additive `plugins/ida/agents/ida.md`, `plugins/ida/output-styles/talking-to-the-user.md` (`force-for-plugin: true`) on Claude Code, and `plugins/ida/rules/talking-to-the-user.md` on `agy`/OpenClaw (explicitly excluded from `dist/ida-claude/rules/` by `build/clients/claude.py` so external rule-sync scripts do not leak it into Claude subagents; [ADR 0024](../decisions/0024-restore-self-contained-replies-in-ida-rewrite.md), [ADR 0027](../decisions/0027-ida-hooks-outbound-claim-check.md)). |
| `plugins/ida-telegram` | None (hookless; MCP server) | `plugins/ida-telegram/instructions/instructions.md` served via `InitializeResult.instructions` and `telegram://` MCP resources (`resources/list`, `resources/read`); Claude Code only. |

## Admission Contract for Plugin `CORE.md`

Every session pays for startup text (`plugins/*/CORE.md`, workspace `.agents/CORE.md`, agent definitions under `plugins/*/agents/*.md`, and rules in `plugins/*/rules/*.md`). Keep these startup rules, cores, and personas as short and concise as possible without hard byte or line limits: state core invariants plainly and put operational detail in skills and MCP tool schemas, which load only when used. Every startup-injected plugin `CORE.md` must also satisfy four tests:

1. **Valuable to all target agents** in the sessions where that `CORE.md` is injected (role-specific cores such as `plugins/ida/CORE.md` are gated at `SessionStart` to their target role; no directives targeting excluded roles or hardcoded actor invokes).
2. **Filled in and working**: every referenced skill, tool, or endpoint is active.
3. **No duplication**: omits universal axiom bodies, persona rules, and repo-local conventions.
4. **Nothing extraneous**: omits incident history, rationale, and background prose.
