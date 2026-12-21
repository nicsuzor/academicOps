---
title: Agent definitions, tool tokens, and client startup loading
status: ready
---

# Agent definitions, tool tokens, and client startup loading

Explains how agent definition frontmatter affects MCP tool availability and startup token cost, and lists what Claude Code loads automatically at startup versus what requires explicit import, sync, or hook injection. For `SessionStart` `CORE.md` routing across plugins, see [startup-core-routing.md](startup-core-routing.md).

## Agent definitions and MCP tool tokens

- **Omit `tools:` on general agents**: leaving `tools:` unset keeps every MCP tool available as a deferred name instead of eagerly injecting every matching server schema. Eager schema loading costs roughly ~296 tokens per tool versus ~8 tokens for a deferred name.
- **Direct MCP servers vs Code Mode portals**: a Code Mode portal exposes a fixed handful of generic tools (`portal_codemode_execute`, `portal_codemode_search`, and server toggles) regardless of how many upstream servers sit behind it, so naming it costs a few hundred tokens. Direct MCP servers (such as `context7` or browser servers) expose every tool schema eagerly when named in `tools:`.
- **Translated frontmatter keys**: `build/tools.py` translates only `tools` and `disallowedTools`. Any other permission key passes through inert. On `agy`, an unrecognized `model` key causes the agent definition to be dropped so `--agent` falls back to an unnamed session.

## What Claude Code loads automatically at startup

Five configurable surfaces inject context automatically at session start:

1. **Instruction files**: `CLAUDE.md` at user (`~/.claude/`) and project levels (`./`, `./.claude/`), `@`-imported files up to **four hops** deep (nested `@` resolves relative to the importing file; the fifth hop and unimported siblings are ignored), and `.claude/rules/**/*.md` at user and project levels (unscoped rules at startup; `paths:`-scoped rules on demand).
2. **Auto-memory**: the `MEMORY.md` index under `~/.claude/projects/<project>/memory/`.
3. **Hooks**: plugin or settings hooks injecting text at `SessionStart`, `UserPromptSubmit`, `PreToolUse` / `PostToolUse`, `Stop`, and `SubagentStart` (see [hook-enforcement-surface.md](hook-enforcement-surface.md)).
4. **MCP servers**: `InitializeResult.instructions`, tool metadata (eager or deferred), MCP skills, prompts/resources, channels, and event subscriptions.
5. **Agent and skill definitions**: the active main agent becomes the system prompt; available agent types and skills expose `name` and `description` metadata upfront with full bodies loaded on invocation.

## What Claude Code does NOT load automatically

- `AGENTS.md`, `.agents/rules/`, nested `~/.claude/**/rules/`, plugin `rules/`, plugin `CLAUDE.md` / `AGENTS.md`, and skill subdirectories unless `@`-imported (within 4 hops), synced into `~/.claude/rules/`, or injected by a `SessionStart` hook.
- **`@`-imports inside agent definitions**: lines starting with `@` in an agent markdown body stay literal text for both main sessions and subagents.
- **Unqualified plugin agents**: plugin subagents must be addressed as `<plugin>:<agent>`; bare names fail resolution.

Because this repository has no root `CLAUDE.md`, `.agents/CORE.md` reaches Claude Code sessions via workspace-gated `SessionStart` injection in `plugins/crew/hooks/handlers.py`, while `agy` and OpenClaw read `AGENTS.md` natively (see [startup-core-routing.md](startup-core-routing.md)).
