---
title: agy model names and selection
---

# agy model names and selection

Authoritative reference for `agy` model IDs, defaults, and selection rules across headless `agy` invocations and worker container launches.

For container launch mechanics (`AGY_MODEL`), worker token rules, and deployment-specific dispatch policy, see the PKB note titled `Polecat dispatch policy` rather than duplicating them here.

## Valid `agy` model IDs

Verified against `agy models`:

| Family | Model IDs |
| - | - |
| Gemini 4 Hydrogen | `gemini-4-hydrogen-low`, `gemini-4-hydrogen-medium`, `gemini-4-hydrogen-high`, `gemini-4-hydrogen-xhigh` |
| Gemini 4 Neon | `gemini-4-neon-low`, `gemini-4-neon-medium`, `gemini-4-neon-high`, `gemini-4-neon-xhigh` |
| Gemini 4 Carbon | `gemini-4-carbon-low`, `gemini-4-carbon-medium`, `gemini-4-carbon-high` |
| Orchestrator | `gemini-pro-orchestrator-neon`, `gemini-pro-orchestrator`, `gemini-pro-orchestrator-argon` |
| Claude (via `agy`) | `claude-sonnet-5-5-low`, `claude-sonnet-5-5-medium`, `claude-sonnet-5-5-high`, `claude-opus-5-5-low`, `claude-opus-5-5-medium`, `claude-opus-5-5-high` |

Unmapped tier or alias names (`fast`, `flash`, `flash-lite`, `flash_lite`, `pro`, `mid-tier`, `flagship`, `inherit`) are not valid `agy` model IDs and are rejected by `agy --model` and container launches.

## Default

- **`gemini-4-hydrogen-medium`** is the default `agy` model for standard leaf tasks, worker containers, and headless `agy` (`--agent headless-bare`) subtasks.

## Selection rule

- **Hydrogen by default**: Use `gemini-4-hydrogen-medium` for standard leaf work and `gemini-4-hydrogen-xhigh` for complex epics requiring heavy coordination.
- **Neon**: Use only when explicitly requested by the user (or for lightweight read/search headless `agy` subtasks with `gemini-4-neon-low`). Never use `gemini-4-neon-xhigh`.
- **Carbon**: Reserved for user-facing interactive agents; never select for polecats or headless workers.
- **Capability tiers vs concrete IDs**: Instruction text outside `agy` adapters and polecat launches uses capability tiers (`fast`, `mid-tier`, `flagship`) for in-session subagent calls. Always resolve to a concrete `agy models` ID above before passing `--model` to `agy` or `AGY_MODEL` to a container launch.
