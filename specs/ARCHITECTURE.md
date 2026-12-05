# academicOps Architecture

The authoritative description of what this repository is and how it is built.
Everything here is current state. Nothing here is history.

## Repository layout

```
lib/                    Shared source, never shipped as-is. Injected into hooking
                        plugin build trees or used by the image/test runtime.
  agy/                  Shared config for the agy client.
  hooks/                Hook runtime shared by plugins that hook
                        (dispatch.py), and the OTel span pipeline
                        (claude_code_tracer.py) used by ida's tracing hooks
                        and verdict spans.
  py/                   Shared Python helpers, including the transcript
                        pipeline (`py/transcripts/`).
build/                  Build system: stages, client adapters, marketplace
                        generation.
scripts/                Repo tooling, not shipped in any plugin.
plugins/                Plugin sources. Only what a client needs.
  ida/                  Core framework plugin: ida, bayard, james, pauli,
                        marsha, worker, and headless-bare; universal axioms;
                        workflow orchestration (library/workflows, reify, q,
                        decompose, strategize, dispatch, pull, dump, remember);
                        review and authoring skills (craft, learn,
                        strategic-review, verify, argdown-toulmin,
                        argument-audit, argument-extraction, premise-check);
                        auto-mode.json; hearsay gate, PKB prompt hydration,
                        OTel tracing, and .agents/CORE.md SessionStart injection.
  tools/                Hookless domain research plugin (13 standalone skills).
  ida-telegram/         Ida's custom Telegram channel and Mini App plugin.
specs/                  Design intent.
tests/                  Test suite.
.agents/                Repository rules, CORE.md, and local skills for agents
                        working ON this repository.
```

A plugin source directory contains only files the client loads, plus its
README: `agents/`, `skills/`, `hooks/`, `manifest/`, `scripts/`, `README.md`.
Tests, specs, and development tooling live outside `plugins/`.

## Plugins

`build/marketplace.toml` maps directory to marketplace name and is the single
source of truth for the built plugin set.

| Directory | Owns |
| - | - |
| `plugins/ida` | Core framework plugin: the strategic face and crew (`ida`, `bayard`, `james`, `pauli`, `marsha`, `worker`, and `headless-bare` under `plugins/ida/agents/`); the universal `axioms` skill (`plugins/ida/skills/axioms/`); workflow orchestration and working skills (`plugins/ida/skills/`: `q`, `decompose`, `strategize`, `reify`, `library` with universal workflows, `dispatch`, `pull`, `dump`, `remember`, `learn`, `craft`, `verify`, `strategic-review`, `argdown-toulmin`, `argument-audit`, `argument-extraction`, and `premise-check`); Claude Code `auto-mode.json`; session setup (credential isolation, `plugins/ida/CORE.md` and workspace `.agents/CORE.md` `SessionStart` injection), PKB prompt grounding, OTel tracing, and the hearsay gate. |
| `plugins/tools` | Hookless standalone domain research plugin with 13 pure skills (`analyst`, `argument-map`, `dbt`, `deep-research`, `diagram`, `madr`, `new-project`, `pdf`, `peer-review`, `phoenix`, `python-viz`, `streamlit`, `style`), zero `CORE.md`, zero hooks, and zero startup injection, with optional PKB integrations in specific skills. |
| `plugins/ida-telegram` | Ida's custom Telegram channel and Mini App plugin (scoped to `claude` and `openclaw`): stdio MCP channel server, progressive disclosure with expandable blockquotes, async question broker, feedback trace collection, Mini App (Details, Review, Questions, Anchor), voice notes, and role-gated polling. |

Each plugin's own `README.md` is the fuller description; this table is not a
second copy of it.

**Personalities are not skills.** An agent definition sets conduct, judgment
register and disposition; a skill sets a procedure. Skills are
personality-agnostic: any capable agent can run any skill, and a skill that
silently assumes one personality is a defect. Binding a skill to a personality
is a deliberate, documented exception, made only for earmarking (the skill
depends on that personality's judgment) or permission control (restricted
grants that keep reviewer and executor apart). Agent-specific tool and action
prohibitions live in the agent definitions (`plugins/*/agents/*.md`) and the
build tool permissions (`build/tool_map.toml`), never in skill procedures.
Review lenses name what a review must apply, not who carries it; which agent
carries a lens is a dispatch decision.

## Hooks

Every plugin hook shares one runtime, `lib/hooks/dispatch.py`, injected at
build time. Which client-visible events fire, in what order, and the
`refuse` / `block` / advisory disposition contract are stated there; this
table names only which plugin registers which event and to what end, read
from each plugin's own hooks/handlers.py (e.g. `plugins/ida/hooks/handlers.py`).

One surface is excepted. In a Claude Cowork session (the Claude desktop app's
Cowork surface) the ida hooks do nothing: no handler runs and no fire is
logged, because Cowork sessions carry none of the environment `SessionStart`
needs. The decision is `is_cowork` in `lib/hooks/dispatch.py`, made once in
`dispatch.py` before any other work, from Claude Code's own signal in the
hook's inherited environment: `CLAUDE_CODE_IS_COWORK` set to `1` or `true`, or
`CLAUDE_CODE_ENTRYPOINT` set to a Cowork entrypoint (`local-agent`,
`local_agent`, `remote_cowork`, `remote_cowork_trigger`). Every other surface
-- the CLI, the desktop app's Code tab, cloud sessions, agy -- runs normally.
Plugin hooks never rewrite or inject MCP tool-call inputs, and agents never pass caller-correlation `session_id` tool arguments; programmatic HTTP callers propagate W3C `traceparent` and `baggage` in `params._meta` and HTTP headers while client hook tracers own session grouping for Code Mode calls.

| Plugin | Events registered | What it's for |
| - | - | - |
| `ida` | Claude Code: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PostToolBatch`, `SubagentStart`, `Stop`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd`. agy: `SessionStart`, `PreInvocation` (canonical `UserPromptSubmit`), `PreToolUse`, `PostToolUse`, `Stop` | `SessionStart` injects session metadata, the premise-check pointer, `plugins/ida/CORE.md`, and workspace `.agents/CORE.md` when present, and isolates credentials into `CLAUDE_ENV_FILE`; `UserPromptSubmit` (`PreInvocation` on agy) runs PKB prompt grounding ([prompt hydration](agents/prompt-hydration.md)); `SubagentStart` injects uniform `honesty.md` reminders with recipient `--agent` and armed-report context; incoming report reminders (`hearsay.md`); recipient-scoped `(session_id, agent_id)` `hearsay_gate` arming across `UserPromptSubmit`, `PostToolUse`, `PostToolBatch`, and `SubagentStop`, enforced per agent on `PreToolUse` and `Stop` (see [evidence contract enforcement](enforcement/evidence-contract-enforcement.md)); and OTel tracing via `claude_code_tracer` on Claude Code and `agy_tracer` on agy plus verdict spans (`hearsay_verdict.py`). Rule-compliance evaluation and the stop-side rule-check gate are not wired: their sources sit in `plugins/ida/cope_hooks_disabled/`. |
| `ida-telegram` | Claude Code: `SessionStart` | Injects `plugins/ida-telegram/CORE.md`. |

`plugins/tools` registers zero hooks (`tools` has no `hooks/` directory and no `CORE.md`).

## Build

`build/build.py` assembles `dist/<plugin>-<client>` for each plugin and
client. Stages, in order: **inject** (copy shared `lib/hooks/` modules into
hooking plugin build trees), **render manifests** (merge each
`manifest/*.json`'s `clients.__base__` with its `clients.<client>` section), **adapt to client**
(client-specific transforms in `build/clients/`), and **package** (tar per
client). Then `build/marketplace.py` generates the marketplace manifests,
including the `dist/cowork/` and `dist/openclaw/` directory-marketplace
channels and `dist/plugins/` (Antigravity's native multi-plugin directory,
populated from `dist/<plugin>-agy`).

### Client adapters

A client adapter is the only place a client-specific workaround may live.

`build/clients/claude.py`:

- `manifest/plugin.json` -> `.claude-plugin/plugin.json`
- `manifest/hooks.json` -> `hooks/hooks.json` (the only path Claude Code reads)
- `manifest/mcp.json` -> `.mcp.json`
- `manifest/auto-mode.json` -> `auto-mode.json` (curated `autoMode` classifier rules)

`build/clients/openclaw.py`:

- `manifest/plugin.json` -> `.claude-plugin/plugin.json`
- `manifest/hooks.json` -> `hooks/hooks.json`
- `manifest/mcp.json` -> `.mcp.json`
- axioms carrying `trigger: always_on` -> `axioms.jsonl`

`build/clients/agy.py`:

- `manifest/plugin.json` -> `plugin.json`
- `manifest/hooks.json` -> `hooks.json`, reshaped from the Claude Code hook
  schema
- `manifest/mcp.json` -> `mcp_config.json`

An agent's `tools:` list is translated into agy's accepted vocabulary through
`build/tool_map.toml`. Full detail on the vocabulary contract, translation
edge cases, and what each client omits belongs to `build/clients/agy.py`
itself, not restated here.

## Containers

The polecat worker container image and its launcher (`polecat`) are maintained outside this repository and supplied by the installer, together with any Docker MCP server registered behind the `services` portal.
