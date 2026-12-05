---
title: Startup Core Routing
status: ready
---

# Startup Core Routing

Framework agents receive shared core instructions, operational invariants, and repository mappings through the workspace startup file (`AGENTS.md`, or `CLAUDE.md` where used) and workspace `.agents/CORE.md` injection via `plugins/ida`'s `SessionStart` hook at session initialization.

## User stories

### US-1 Single Instruction Entry Point for Sessions

As the user, I want every agent executing within a workspace to receive shared core operational rules and project context automatically from the ambient startup file, so that all sessions operate under consistent constraints.

- **AC-1.1** Given an execution session initialized under Claude Code with `plugins/ida` installed, when `SessionStart` runs in a repository workspace, then `plugins/ida` injects workspace `.agents/CORE.md` (when present) into ambient session context alongside any root `AGENTS.md` / `CLAUDE.md` startup file.
- **AC-1.2** Given an execution session initialized under Antigravity, when the session begins, then the harness loads `AGENTS.md` and its referenced `CORE.md` rules into ambient instruction context.
- **AC-1.3** Given an execution session initialized under OpenClaw, when the session initializes, then the harness loads the root workspace startup file (`CLAUDE.md` / `AGENTS.md`) and resolves core rules into session context.

### US-2 Modular Agent Definitions

As a framework architect and maintainer, I want agent persona definitions to contain only persona-specific identity, capabilities, and behavioral rules, so that agent definitions remain modular and compliant with craftsmanship standards.

- **AC-2.1** Given any framework agent definition under `plugins/*/agents/*.md`, when inspected in source, then it adheres to persona scope without external import directives.
- **AC-2.2** Given built plugin artifacts in distribution archives, when built for any supported client, then agent prompt bodies pass through without added inlined text blocks.
- **AC-2.3** Given the plugin build system, when compiling agent definitions for distribution, then agent prompt bodies pass through as raw text without transformation.

### US-3 Plugin-Scoped Startup Injection

As the user, I want each plugin that requires ambient core or channel routing (`ida`, `ida-telegram`) to inject its plugin-scoped `CORE.md` into ambient session context at startup when agents operate outside a repository checkout or within client workspaces, while hookless skill plugins (`tools`) remain free of startup hooks, so that agents receive essential instructions without extraneous text or startup bloat.

- **AC-3.1** Given a framework plugin with startup injection (`ida`, `ida-telegram`) loaded in a session, when `SessionStart` fires, then the plugin injects its plugin-scoped `CORE.md` (at most 20 lines) into ambient session context; hookless domain skill plugins (`tools`) register no `SessionStart` hook and ship no `CORE.md`.
- **AC-3.2** Given a plugin-scoped `CORE.md`, when evaluated for admission, then every line passes the four tests: (1) valuable to all agents in every deployment, (2) every value presented works and is filled in, (3) nothing is duplicated, and (4) nothing is extraneous.
- **AC-3.3** Given the `ida` plugin's `CORE.md`, when inspected, then it instructs evidence and provenance (`cite-sources`, `ida:argdown-toulmin`, `ida:premise-check`), composed workflows (`reify` / `library`), PKB shared memory (`services`), portal sizing (`< 8 KB`), fail-fast verbatim error reporting, and axiom precedence, with zero agent-specific rules or hardcoded actor invokes.

## Design

### Architecture

The framework relies on a single, clear contract: **the startup file is the sole entry point to `CORE.md`.**

The harness loads `CORE.md` via the workspace startup file into ambient session context at initialization, making shared core instructions available to executing agents.

```
Workspace Root
└── CLAUDE.md / AGENTS.md  ──(native startup import)──>  CORE.md
                                                            │
                                             (ambient session context)
                                                            ▼
                                                   Active Agent Session
```

1. **Harness Startup Loading:**
   Every supported agent harness reads a designated startup file at session initialization:
   - **Claude Code**: Reads `CLAUDE.md` in the working directory root. Automatically follows and expands `@<path>` import directives relative to the importing file up to a maximum depth of 4 hops.
   - **Antigravity**: Reads `AGENTS.md` in the workspace root, loading its contents into active system instruction rules.
   - **OpenClaw**: Reads the root instruction files (`CLAUDE.md` / `AGENTS.md`) according to standard workspace configuration.

2. **Raw Build Adapter Pass-Through:**
   Client build adapters pass agent markdown bodies through as raw text without modification. This keeps distribution packages lightweight, prevents duplicate rule text across multiple subagent prompts, and relies strictly on native harness loading mechanisms.

### Per-Harness Loading Contract

| Harness | Startup File | Import Mechanism | Hop / Scope Limit | Agent Definition Behavior |
| :- | :- | :- | :- | :- |
| **Claude Code** | `CLAUDE.md` | Native `@` expansion | Max 4 hops from `CLAUDE.md` | Native persona loading. Ambient context supplies `CORE.md`. |
| **Antigravity** | `AGENTS.md` | Workspace rule ingestion | Root workspace file | Native persona loading. Ambient rules supply `CORE.md`. |
| **OpenClaw** | `CLAUDE.md` / `AGENTS.md` | Workspace instruction ingestion | Root workspace file | Standard persona loading. Ambient rules supply `CORE.md`. |

### Plugin-Scoped Startup Injection

When agents execute outside a repository checkout or within client workspaces, repository startup files (`CLAUDE.md` / `AGENTS.md`) are unreachable. To ensure universal baseline instructions and channel contracts are available in all execution contexts, plugins requiring ambient core or channel routing (`ida` and `ida-telegram`) inject their own plugin-scoped `CORE.md` via a `SessionStart` hook, while hookless domain skill plugins (`tools`) ship zero `CORE.md` and zero hooks.

To protect prompt context budgets, every plugin `CORE.md` is strictly bounded to at most 20 lines and must contain zero agent-specific or extraneous rules.

#### Plugin Hook Inventory

The following table inventories current session startup hook registration across all repository plugins:

| Plugin | `SessionStart` Hook Registered? | Injected Content | Target State |
| :- | :- | :- | :- |
| `plugins/ida` | Yes (`Claude Code`: `dispatch.py claude SessionStart`; `agy`: `SessionStart` and `PreInvocation` pointer fallback) | Formatted session metadata (`session`, `time`, `host`, `cwd`, `pkb`, `plugins`, `tracing`), `PREMISE_CHECK_POINTER`, `plugins/ida/CORE.md` (8 lines), workspace `.agents/CORE.md` when present, optional telemetry warning, optional image staleness warning, and credential isolation notification. | Keep `plugins/ida/CORE.md` at 20 lines or fewer, passing the four admission tests. |
| `plugins/tools` | No | None (hookless domain skill plugin; zero `CORE.md`, zero `SessionStart` hook). | Remains hookless with zero startup injection. |
| `plugins/ida-telegram` | Yes (`Claude Code` and `OpenClaw`: `SessionStart`) | `plugins/ida-telegram/CORE.md` (4 lines). | Keep `CORE.md` at 20 lines or fewer. |

#### Evaluation of Plugin `CORE.md` Files Against the Four Tests

Every startup-injected plugin `CORE.md` is evaluated against the four tests for startup injection:

1. **Valuable to all agents in every deployment**: States cross-cutting requirements and routing entry points needed by any executing agent.
2. **Values filled in and working**: Every pointer, tool, skill name, and endpoint is operational and active.
3. **Nothing duplicated**: Omits general axioms, repository-local conventions, and agent-specific traits defined elsewhere.
4. **Nothing extraneous**: Contains zero historical context, incident narratives, or persona-specific directives.
5. **Length ceiling**: Strictly ≤ 20 lines.

| Plugin | Lines | Test 1: Valuable to All | Test 2: Working & Filled | Test 3: No Duplication | Test 4: Nothing Extraneous |
| :- | :- | :- | :- | :- | :- |
| `plugins/ida` | 8 | Directs all agents on Argdown/hearsay provenance (`cite-sources`, `ida:argdown-toulmin`, `ida:premise-check`), composed workflows (`reify`/`library`), PKB shared memory (`services`), `< 8 KB` portal sizing, fail-fast verbatim reporting, and axiom precedence. | Pointers to `ida:argdown-toulmin`, `ida:premise-check`, `reify`, `library`, and `services` are active and functional. | Replaces legacy split `CORE.md` files; omits axiom bodies, agent persona blocks, and repository-local rules. | One concise bullet per invariant; zero hardcoded actor invokes (`pauli`, `bayard`) or background essays. |
| `plugins/ida-telegram` | 4 | Tells agents in a Telegram-connected session to load `ida-telegram:telegram` before the first reply, ask questions only with `ask_user`, and route Telegram tool calls through `ida-telegram:telegram-ida`. | Pointers to `ask_user`, `ida-telegram:telegram`, and `ida-telegram:telegram-ida` are operational. | Does not repeat the formatting, reaction, and status rules the telegram skill owns. | Two concise lines. |

### Outcome-Level Build Criteria

Downstream implementation of this design must satisfy the following verifiable outcome-level criteria:

#### Goal 1: Startup File Links and Workspace `CORE.md` Injection

- **OBC-1.1**: Workspaces operating without a root `CLAUDE.md` rely on `AGENTS.md` paired with `plugins/ida` `SessionStart` injection of `.agents/CORE.md` (or a root `CLAUDE.md` `@` import where used) so Claude Code sessions load workspace core instructions cleanly at startup.
- **OBC-1.2**: The root workspace startup file (`AGENTS.md`) contains a valid, resolvable link pointing to `.agents/CORE.md`.
- **OBC-1.3**: In all framework environments and templates, workspace startup routing reaches `.agents/CORE.md` (or `CORE.md`) within any native import hop limit.

#### Goal 2: Modular Agent Definitions

- **OBC-2.1**: Agent definitions under `plugins/*/agents/*.md` contain exclusively persona identity, behavior, output schemas, and routing.
- **OBC-2.2**: Built distribution agent files pass through without added inlined text blocks.
- **OBC-2.3**: Client build adapters pass agent prompt bodies through unaltered without custom file inlining.
- **OBC-2.4**: Ambient session context provides shared core rules without requiring persona-level imports.

#### Goal 3: Plugin-Scoped Startup Injection

- **OBC-3.1**: Every startup-injecting plugin (`ida`, `ida-telegram`) provides a `CORE.md` in its root directory containing at most 20 lines of markdown instructions; hookless domain skill plugins (`tools`) ship no `CORE.md`.
- **OBC-3.2**: Each startup-injecting plugin's `SessionStart` hook injects its plugin-scoped `CORE.md` into ambient session context at initialization; `tools` registers zero `SessionStart` hooks.
- **OBC-3.3**: Every line in every plugin `CORE.md` passes the four tests: valuable to all agents in every deployment, values filled in, no duplication, and nothing extraneous.
- **OBC-3.4**: `plugins/ida/CORE.md` instructs evidence/provenance (`cite-sources`, `ida:argdown-toulmin`, `ida:premise-check`), composed workflows (`reify` / `library`), PKB shared memory (`services`), `< 8 KB` portal sizing, fail-fast verbatim error reporting, and axiom precedence, with zero agent-specific rules or hardcoded actor invokes.

## Enforcement Map Extract

The following extract defines the enforcement register row for downstream merge upon implementation:

| Rule | Mechanism | Severity | Detail |
| :- | :- | :- | :- |
| `[Startup Core Routing](startup-core-routing.md)` -- Every harness loads CORE.md at session start through workspace startup files and startup-injecting plugin `CORE.md` files via SessionStart hooks. | instructions, JIT injection | imperative, advisory | `specs/agents/startup-core-routing.md`: Workspace startup files provide canonical entry points to workspace `.agents/CORE.md`; startup-injecting plugin SessionStart hooks (`ida`, `ida-telegram`) inject plugin-scoped `CORE.md` files (≤ 20 lines) and workspace `.agents/CORE.md` into ambient session context at initialization, while `tools` remains hookless. |

## Enforcement Options Pass & Evidence for the Move

### Options Pass

1. **Doctrine (baseline)**: Single source of truth, closure, and proportionality. Ambient context supplies shared rules to all executing agents.
2. **Instructions (selected mechanism for workspace)**: Native harness startup files (`CLAUDE.md` and `AGENTS.md`) provide the single route to workspace `CORE.md`.
3. **JIT injection (selected mechanism for plugins)**: `SessionStart` hooks inject plugin-scoped `CORE.md` files (≤ 20 lines) for plugins requiring ambient routing or channel invariants (`ida`, `ida-telegram`) to reach agents running outside workspace checkouts without inlining rules into agent definitions or hardcoding repo paths, while keeping domain skills (`tools`) hookless.
4. **Structural: Block / Protection (rejected escalation)**: Programmatic build-time inlining of `CORE.md` into agent definitions is rejected as disproportionate mechanism escalation. It introduces unnecessary build parser complexity to compensate for harness behaviors already handled natively by startup files and hooks.

### Evidence for the Move

- **Sentinel tests of harness loading**: Empirical tests demonstrate that Claude Code resolves `@` imports up to 4 hops directly from `CLAUDE.md` into ambient context.
- **Antigravity startup ingestion**: Antigravity natively loads `AGENTS.md` into active workspace rules at session start.
- **Cross-directory execution reach**: When agents operate in client workspaces or outside the academicOps repository root, repository startup files are unread. Plugin-scoped `SessionStart` hooks provide the verified path for JIT injection of core `ida` and `ida-telegram` invariants while strictly respecting the 20-line ceiling and keeping `tools` hookless to preserve startup context quota.

### Regulatory Experiment Record

- **Hypothesis**: Injecting a bounded (≤ 20 lines) plugin-scoped `CORE.md` via `SessionStart` hooks for core and channel plugins (`ida`, `ida-telegram`) provides agents operating outside the repository checkout or in client workspaces with essential operational invariants and routing without polluting context quota, introducing duplicate instructions into agent persona definitions, or hooking `tools`.
- **What moved**: From split startup injections across six plugins (`ida`, `crew`, `sara`, `tools`, `aops-debug`, `ida-telegram`) to consolidated JIT injection of concise plugin-scoped `CORE.md` files at `SessionStart` for `ida` (8 lines) and `ida-telegram` (4 lines), leaving `tools` hookless with zero startup injection.
- **On what evidence**: When agents execute outside repository roots or within isolated client workspaces, ambient workspace startup files (`CLAUDE.md` / `AGENTS.md`) are unreachable, leaving agents without core Argdown, workflow, PKB, or channel invariants; conversely, inlining rules into agent definitions or injecting startup context for hookless domain skills (`tools`) caused prompt bloat and cross-plugin coupling.
- **Observation / Promotion Criteria**: Fresh sessions initialized outside any repository receive each startup-injecting plugin's `CORE.md` (`ida`, `ida-telegram`) in ambient context strictly bounded to at most 20 lines with zero persona-specific or extraneous text, while `tools` ships zero `CORE.md` and zero `SessionStart` hooks (and workspace `.agents/CORE.md` injects only when present in the target workspace).
- **Kill / Escalation Criteria**: If agent adherence to plugin invariants remains inadequate without enforcement, evaluate progressive escalation through specific turn-level advisory hooks. If session context usage from plugin startup files exceeds 5% of startup token budgets, compress or consolidate plugin entry points.
