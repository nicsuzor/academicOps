---
title: Antigravity CLI (agy) headless invocation and constraints
status: ready
---

# Antigravity CLI (`agy`) headless invocation and constraints

Runtime constraints and repository configuration for headless Antigravity CLI (`agy`) worker profiles, complementing [hook-enforcement-surface.md](hook-enforcement-surface.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md).

## Shipped headless profile

`plugins/crew/agents/headless-bare.agy.md` defines the repository's `agy`-only headless worker profile:

- **Isolation flags**: `mainAgent: true`, `subagent: false`, `inheritMcp: false`, `inheritCustomizations: false`, and `commandExecutionPolicy: sandbox`.
- **Tools**: `read_file`, `write_file`, `edit_file`, `run_command`, and `search_web`, plus a headless isolated `chrome-devtools` MCP server blocking localhost URLs and file navigations.
- **Scope enforcement**: because `run_command` is passed through without tool-level read-only enforcement by `build/tool_map.toml` and `build/tools.py`, any read-only restriction in a caller brief is instruction-only unless bounded by the container or OS sandbox.

## Invocation and sandboxing

- Run headless lookups from the target working directory with explicit agent selection (`agy --sandbox --agent headless-bare --disable-slash-commands --print-timeout 5m`, escalating timeout up to 10 minutes when justified). The Claude Code `worker` launcher (`plugins/crew/agents/worker.claude.md`) additionally passes `--new-project`, `--settings` (`enableTerminalSandbox: true`, `allowNonWorkspaceAccess: false`, currently omitting `command(*)` from `permissions.allow`; see proposed, unbuilt [ADR 0018](../decisions/0018-allow-sandboxed-shell-commands-in-crew-worker.md)), `--output-format json`, and a concrete `--model <id>` supplied in the caller's brief (from the user's model-selection policy, since `worker` has no knowledge-base tools).
- On host runs, pass `--sandbox`. Inside an already-isolated worker container, `--sandbox` is unnecessary because the container itself provides the isolation boundary.
- In general instructions, select models by capability tier (`fast`, escalating to `mid-tier` or `flagship` only when warranted by task complexity) and do not hardcode concrete vendor model IDs into general instructions or defaults; callers launching `worker.claude.md` resolve the tier to a concrete model ID from the user's policy and pass it in the brief.

## Build translation rules

- `build/tool_map.toml` maintains the authoritative list of accepted `agy` tool names (`accepted_tools`) and maps generic tool names to `agy` equivalents. Unregistered tools are dropped during extraction/mapping.
- `build/tools.py` translates only `tools` and `disallowedTools`; other permission keys (`allowedTools`, `enable_mcp_tools`, undefined modes) pass through inert.
- On `agy`, an unrecognized `model` value in agent frontmatter drops the agent definition so `--agent` silently falls back to a full unnamed session; validate built plugins with `agy plugin validate` (`make build-test`).
