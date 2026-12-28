---
title: Antigravity CLI (agy) headless invocation and constraints
status: ready
---

# Antigravity CLI (`agy`) headless invocation and constraints

Runtime constraints and repository configuration for headless Antigravity CLI (`agy`) worker profiles, complementing [hook-enforcement-surface.md](hook-enforcement-surface.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md).

## Shipped headless profile

`plugins/crew/agents/headless-bare.agy.md` defines the repository's `agy`-only headless worker profile:

- **Isolation flags**: `mainAgent: true`, `subagent: false`, `inheritMcp: false`, and `inheritCustomizations: false`.
- **Tools**: `read_file`, `write_file`, `edit_file`, and `search_web`, plus a headless isolated `chrome-devtools` MCP server blocking loopback (`localhost`, `127.0.0.1`, `[::1]`) URLs and file navigations. Shell execution (`run_command` and `commandExecutionPolicy: sandbox`) is intentionally omitted because `agy`'s terminal sandbox fails open silently on `EPERM` when unprivileged user namespaces are unavailable. With `"command(*)"` allowed, a live container probe reached loopback HTTP and files outside the workspace, and command prefix lists cannot confine a shell.
- **Scope enforcement**: native file tools (`read_file`, `write_file`, `edit_file`) are confined to the starting directory and temporary directories by `allowNonWorkspaceAccess: false` (observed blocking outside-workspace reads, writes, and edits); any further read-only restriction in a caller brief inside the starting directory remains instruction-only.

## Invocation and sandboxing

- Run headless lookups from the target working directory with explicit agent selection (`agy --sandbox --agent headless-bare --disable-slash-commands --print-timeout 5m`, escalating timeout up to 10 minutes when justified). The Claude Code `worker` launcher (`plugins/crew/agents/worker.claude.md`) additionally passes `--new-project`, `--settings` (`allowNonWorkspaceAccess: false`, `"command(*)"` and `"enableTerminalSandbox"` omitted, and symmetric `read_url`/`execute_url` denies for `localhost`, `127.0.0.1`, and `[::1]`), `--output-format json`, and a concrete `--model <id>` supplied in the caller's brief (from the user's model-selection policy, since `worker` has no knowledge-base tools).
- On host runs, pass `--sandbox`. Inside an already-isolated worker container, `--sandbox` is unnecessary because the container itself provides the isolation boundary (and in unprivileged containers without user namespaces, `agy --sandbox` logs `EPERM` and silently disables the terminal sandbox; `headless-bare` omits `run_command` so confinement does not depend on user-namespace terminal sandboxing).
- In general instructions, select models by capability tier (defaulting to `mid-tier` matched to task complexity, stepping down to `fast` for settled `fast`-tier roles or checks that use no tools, and reserving `flagship` for hard judgment; `fast` failed on lookups that use tools in live runs, and the owner ruled the `mid-tier` default for Ida and her twin on 2026-12-05) and do not hardcode concrete vendor model IDs into general instructions or defaults; callers launching `worker.claude.md` resolve the tier to a concrete model ID from the user's policy and pass it in the brief.

## Build translation rules

- `build/tool_map.toml` maintains the authoritative list of accepted `agy` tool names (`accepted_tools`) and maps generic tool names to `agy` equivalents. Unregistered tools are dropped during extraction/mapping.
- `build/tools.py` translates only `tools` and `disallowedTools`; other permission keys (`allowedTools`, `enable_mcp_tools`, undefined modes) pass through inert.
- On `agy`, an unrecognized `model` value in agent frontmatter drops the agent definition so `--agent` silently falls back to a full unnamed session; validate built plugins with `agy plugin validate` (`make build-test`).
