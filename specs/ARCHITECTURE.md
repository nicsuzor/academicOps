# academicOps Architecture

Authoritative current-state architecture of this repository.

## Repository layout

- `lib/` -- Shared source, never shipped as-is: `hooks/` (shared Python hook runtime `dispatch.py` and OTel tracer), `py/` (shared Python helpers including `py/transcripts/`), and `agy/` (shared agy client config). Injected at build time into hooking plugins or used by tests.
- `build/` -- Build system (`build.py`, `marketplace.py`, client adapters in `build/clients/`, `marketplace.toml`, `tool_map.toml`).
- `scripts/` -- Repo tooling, never shipped in any plugin.
- `plugins/` -- Plugin sources (`agents/`, `skills/`, `hooks/`, `manifest/`, `scripts/`, `README.md`). Tests, specs, and dev tooling live outside `plugins/`.
- `specs/`, `tests/`, `.agents/` -- Design intent, test suite, and repo-local rules/skills for agents working on this repository.

## Plugins

`build/marketplace.toml` is the single source of truth for the built plugin set (each plugin's `README.md` holds its full inventory):

| Directory | Role |
| - | - |
| `plugins/ida` | Core framework plugin: crew personas, universal axioms, workflow orchestration and review skills, Claude `auto-mode.json`, session setup, PKB prompt grounding, hearsay gate, and OTel tracing. |
| `plugins/tools` | Hookless standalone domain research skills; zero `CORE.md`, zero hooks, zero startup injection. |
| `plugins/ida-telegram` | Ida's Telegram channel and Mini App plugin (Claude Code only, `clients = ["claude"]`). |

**Personalities are not skills.** Agent definitions (`plugins/*/agents/*.md`) set conduct, disposition, and tool prohibitions (with `build/tool_map.toml`); skills set personality-agnostic procedures. Binding a skill to a personality is a documented exception for earmarking or permission separation only. Review lenses name what to apply, never who carries it.

## Hooks

Python-hooked plugins (`plugins/ida`) share `lib/hooks/dispatch.py`, injected at build time; `plugins/ida-telegram` runs its own Node `SessionStart` hook (`plugins/ida-telegram/manifest/hooks.json`), and `plugins/tools` registers zero hooks. Registered events and handlers live in each plugin's `manifest/hooks.json` and `hooks/handlers.py`.

**Binding hook invariants:**

- **Cowork exemption:** In Claude Cowork sessions (`CLAUDE_CODE_IS_COWORK` set to `1`/`true`, or `CLAUDE_CODE_ENTRYPOINT` in `local-agent`, `local_agent`, `remote_cowork`, `remote_cowork_trigger`), `dispatch.py` exits before running any handler or logging any fire.
- **No MCP input rewriting:** Plugin hooks never rewrite or inject MCP tool-call inputs, and agents never pass caller-correlation `session_id` tool arguments. Programmatic HTTP callers propagate W3C `traceparent`/`baggage` in `params._meta` and HTTP headers; client hook tracers own session grouping for Code Mode calls.

## Build and containers

`build/build.py` assembles `dist/<plugin>-<client>` in four stages: **inject** (`lib/hooks/` into hooking plugins), **render manifests** (merge `clients.__base__` + `clients.<client>`), **adapt to client** (`build/clients/*.py`, the only place client-specific workarounds may live), and **package** (per-client tarballs). `build/marketplace.py` then generates marketplace manifests, including `dist/cowork/`, `dist/openclaw/`, and `dist/plugins/` (agy).

The polecat worker container image, its launcher (`polecat`), and any Docker MCP servers behind `services` are maintained outside this repository and supplied by the installer.
