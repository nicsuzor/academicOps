---
title: Startup Core Routing
status: ready
---

# Startup Core Routing

Defines how ambient core instructions reach framework agents at session start across workspace checkouts and out-of-repo client sessions without duplicating rules into agent persona files.

Which rules and instructions each surface loads, at project, plugin and personal level, is in the [README table](../../README.md#hooks-rules-and-instructions).

## Workspace Startup Contract

- **Single workspace entry point**: Root startup files (`AGENTS.md`, or `CLAUDE.md` where Claude Code expands `@<path>` imports up to 4 hops) link to workspace `.agents/CORE.md`. Antigravity and OpenClaw ingest `AGENTS.md` / `CLAUDE.md` natively at startup.
- **Raw persona pass-through**: Agent definitions under `plugins/*/agents/*.md` contain persona-specific instructions only without duplicating shared rules, conforming to [ADR 0015](../decisions/0015-reference-instructions-by-function.md). One repeat is deliberate: on 2026-12-23 the owner directed that the rule against micromanaging sit in the persona lines that invoke subagents (`plugins/crew/agents/james.md`, `plugins/ida/agents/ida.md`), not only in the general rules, so keep it there when tidying. Client build adapters pass agent markdown bodies through with three narrow exceptions: for `crew` only, `build/clients/claude.py` (to built `crew-claude/agents/*.md`) and `build/clients/agy.py` (directly after `# Agent System Instructions` in customization-inheriting `crew-agy/agents/*.md`, excluding `headless-bare` via `inheritCustomizations: false`) prepend the verbatim closing receiver-check paragraph from `plugins/crew/rules/none/do-one-thing.md` via the shared fail-closed `extract_crew_receiver_check` helper in `build/agents.py` unless an agent declares build-only `receiver_check: custom` (validated and stripped across `claude.py`, `agy.py`, and `openclaw.py` via `has_custom_receiver_check` in `build/agents.py`, e.g. `bayard.md` per [ADR 0011](../decisions/0011-receivers-send-back-unfaithful-briefs.md) and [ADR 0016](../decisions/0016-composition-uses-the-brief-only-to-select-workflows.md)); and `build/clients/agy.py` performs a narrow `ida:`/`crew:` prefix strip on agent/skill names in agent bodies and skill markdown files (`skills/**/*.md`) (because Claude Code requires `plugin:name` prefixes for `Agent` while `agy` resolves bare names) and ensures `# Agent System Instructions` precedes the body.
- **Agent `tools:` token cost and translation**: Leave `tools:` unset on general agents so MCP tools stay deferred (~8 tokens per name versus ~296 tokens eagerly per tool schema; Code Mode portals expose a fixed handful of generic tools regardless of upstream count). `build/tools.py` translates only `tools` and `disallowedTools` (other permission keys pass through inert). On `agy`, an unrecognized `model` key drops the agent definition so `--agent` falls back to an unnamed session.

## Plugin-Scoped `SessionStart` Injection

When agents run outside a repository checkout, workspace startup files are unreachable. Plugins that require ambient core or channel routing inject a plugin-scoped `CORE.md` at `SessionStart`, while domain skill plugins remain hookless:

| Plugin | `SessionStart` Hook | Injected Content |
| :- | :- | :- |
| `plugins/crew` | `plugins/crew/hooks/handlers.py`: `session_start` (Claude Code, `agy`) | `plugins/crew/CORE.md` (and `.ida.delivered` marker) on interactive Ida, `crew`-role, and unnamed interactive sessions (omitted for named non-Ida agents such as `james`/`pauli`/`headless-bare`, non-`crew` `POLECAT_ROLE`, and polecat container/task sessions); session metadata, workspace `.agents/CORE.md` when present, optional telemetry/image-staleness warnings, credential isolation notice, and session ID export on all sessions. |
| `plugins/ida` | None (hookless) | None; ships `plugins/ida/agents/ida.md`, `plugins/ida/skills/rewrite/SKILL.md`, and `plugins/ida/skills/nope/SKILL.md` with no `CORE.md` and no `SessionStart` hook. On Claude Code, `plugins/ida/output-styles/talking-to-the-user.md` puts the reply rules in the system prompt of every main session while the plugin is enabled ([why](#reply-rules-in-sessions-that-are-not-ida)). |
| `plugins/ida-telegram` | None (hookless; MCP server) | `plugins/ida-telegram/instructions/instructions.md` served via `InitializeResult.instructions` and `telegram://` MCP resources (`resources/list`, `resources/read`). |
| `plugins/tools` | None (hookless) | None; ships no `CORE.md` and registers no `SessionStart` hook. |

## Reply Rules in Sessions That Are Not Ida

A hosted project thread with the `ida` plugin runs as no named agent, so it would load the reply rules only if it chose to call `/rewrite`. The Claude build therefore ships the skill's user half as an output style that applies while the plugin is enabled. The routes it beat:

- **A `SessionStart` hook in `ida`**: Claude Code cuts hook text over 10,000 characters to a preview, and the rules are about 8,000. This is the next option if hosted threads turn out to ignore the style.
- **Rule files under `~/.claude/rules/`**: a separate installer puts them there, and they reach every subagent.
- **Running hosted sessions as Ida**: her tool list has no shell or file tools, and a hosted thread set to start as her did not.

The style reaches main sessions whose reply nobody reads, at about 2,000 tokens each. Claude Code applies only one plugin's forced style. Antigravity and OpenClaw do not read it.

Keep the skill's **Self-contained** section and its worked example when shortening: the standard was cut back and then removed in earlier slimming, and in small trials on one failed message, replies explained what they referred to in 0 of 3 runs without it, 2 of 3 with a one-line rule, and 3 of 3 with the current wording and example.

## Admission Contract for Plugin `CORE.md`

Every session pays for startup text (`plugins/*/CORE.md`, workspace `.agents/CORE.md`, agent definitions under `plugins/*/agents/*.md`, and rules in `plugins/*/rules/*.md`). Keep these startup rules, cores, and personas as short and concise as possible, without hard byte or line limits (they broke when a universal rule had to load): state core invariants plainly and put operational detail in skills and MCP tool schemas, which load only when used. Every startup-injected plugin `CORE.md` must also satisfy four tests:

1. **Valuable to all target agents** in the sessions where that `CORE.md` is injected (role-specific cores such as `plugins/crew/CORE.md` are gated at `SessionStart` to their target role; no directives targeting excluded roles or hardcoded actor invokes).
2. **Filled in and working**: every referenced skill, tool, or endpoint is active.
3. **No duplication**: omits universal axiom bodies, persona rules, and repo-local conventions.
4. **Nothing extraneous**: omits incident history, rationale, and background prose.
