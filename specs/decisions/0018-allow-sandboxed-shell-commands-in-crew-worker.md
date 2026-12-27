---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Remove Shell Execution From headless-bare and Align crew:worker Confinement

## Context and Problem Statement

`plugins/crew/agents/headless-bare.agy.md` advertised sandboxed shell execution (`run_command` with `commandExecutionPolicy: sandbox`) while promising confinement to its starting directory and temporary directories, whereas the Claude Code launcher `plugins/crew/agents/worker.claude.md` omitted `"command(*)"` from `--settings` `permissions.allow` (causing `agy` to auto-deny Bash in `v2.0.1-rc.24` `a12-allow-worker`) and blocked only IPv4 `read_url` loopback addresses (`localhost`, `127.0.0.1`), omitting `execute_url` and IPv6 `[::1]`.

A 2026-12-25 read-only live confinement probe on `agy` `1.6.4` inside an unprivileged Linux worker container (`unshare --user` returning `EPERM`, the primary container runtime for `crew:worker`) established why enabling shell commands is unsafe:

- With `"command(*)"` enabled in `worker.claude.md` (and equally under direct `agy --sandbox --agent headless-bare` without `--settings`), `agy` logged `Terminal sandbox unavailable: cannot create the sandbox's user namespace: ... operation not permitted (EPERM)` and **failed open silently** (`exit 0`, empty stderr, `run_command` unsandboxed), leaking loopback HTTP (`127.0.0.1`, `localhost`, `[::1]` `3/3`) and outside-workspace filesystem shell reads (`2/2`) and writes (`1/1`).
- By contrast, under `allowNonWorkspaceAccess: false` without `run_command`, in-workspace `read_file`/`edit_file`/`write_file` jobs succeeded cleanly and outside-workspace native file reads, writes, and edits were blocked `3/3`, while symmetric IPv4/IPv6 `read_url`/`execute_url` loopback denies parsed cleanly.

How should `academicOps` resolve the shell-execution mismatch between `headless-bare.agy.md` and `worker.claude.md` so bounded worker jobs neither hit Bash auto-denies nor silently escape confinement in containers?

### Goal, Principles, and Classification

- **Goal**: Reconcile `plugins/crew/agents/headless-bare.agy.md`, `plugins/crew/agents/worker.claude.md`, caller references (`james.md`, `ida.md`), and `specs/agents/agy-headless.md` against observed sandbox confinement by removing unconfinable shell execution, closing loopback URL deny asymmetries, and referencing the Claude-only worker launcher conditionally across multi-client instructions.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrows mechanical tool and permission settings in `headless-bare.agy.md` and `worker.claude.md` with zero permission widening, zero hooks, and zero universal axiom edits under `plugins/crew/rules/` (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves `worker.claude.md` auto-denying Bash whenever `headless-bare` invokes its advertised `run_command`, retains asymmetric loopback URL denies, and leaves direct `agy --sandbox --agent headless-bare` failing open silently in containers without user namespaces.
- **Option 2: Clarify `worker.claude.md` as non-shell while keeping `run_command` in `headless-bare.agy.md`** -- Leaves `run_command` in `headless-bare`'s tool schema (so `crew:worker` runs still attempt Bash and abort on `denied_actions`) and leaves direct `headless-bare` callers silently unsandboxed on `EPERM`.
- **Option 3: Remove `run_command` and `commandExecutionPolicy: sandbox` from `headless-bare.agy.md`, align `worker.claude.md` as non-shell with symmetric IPv4/IPv6 loopback URL denies, and make caller references client-conditional (chosen)** -- Eliminates both Bash auto-denies and silent `EPERM` container escapes by subtraction while preserving runtime-verified `allowNonWorkspaceAccess: false` native file confinement.
- **Option 4: Allow wildcard `"command(*)"` or prefix-filtered `command(...)` in `worker.claude.md`** -- Wildcard `"command(*)"` leaked loopback HTTP and outside-workspace files in the live container probe; prefix allow/deny lists violate `General, never specific` and cannot confine an unsandboxed shell once `sh`, `python3`, full paths, or `git -C` are reachable.

## Decision Outcome

Chosen option: **Option 3**.

### Applied Confinement Contract

1. **Non-shell `headless-bare` (`plugins/crew/agents/headless-bare.agy.md`)**: Omits `run_command` and `commandExecutionPolicy: sandbox` (retaining `read_file`, `write_file`, `edit_file`, `search_web`, `inheritMcp: false`, `inheritCustomizations: false`), and blocks `*://localhost:*/*`, `*://127.0.0.1:*/*`, and `*://[::1]:*/*` on its isolated headless `chrome-devtools` MCP server.
2. **Aligned Claude worker launcher (`plugins/crew/agents/worker.claude.md`)**: Excludes jobs needing shell commands, git commits, the knowledge base, or files outside one directory; drops misleading `"enableTerminalSandbox":true` from `--settings` while retaining `--new-project --sandbox` and `"allowNonWorkspaceAccess":false`; and sets symmetric `permissions.deny` entries for `read_url` and `execute_url` across `localhost`, `127.0.0.1`, and `[::1]`.
3. **Client-conditional caller wording and spec sync**: `plugins/crew/agents/james.md` refers to `"a headless worker launcher subagent (where available)"` and `plugins/ida/agents/ida.md` omits `crew:worker` from cross-client prose (while keeping `crew:worker` in Claude's line-14 `Agent(...)` allowlist per [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)), because `build/agents.py` strips `worker.claude.md` on `agy` and OpenClaw builds. `specs/agents/agy-headless.md`, `plugins/ida/README.md`, and `tests/test_build.py` (build-translation check) match.

### Delivery, Leakage, and Placement

- **Audience**: Claude Code and Cowork callers delegating `<5m` bounded non-shell jobs to `crew:worker`, and all direct or indirect `agy --agent headless-bare` runs.
- **Delivery**: `headless-bare.agy.md` resolves via `build/agents.py` and `build/clients/agy.py` into `dist/crew-agy/agents/headless-bare.md` and `dist/plugins/crew/agents/headless-bare.md` (`read`; validated via `agy plugin validate`); `worker.claude.md` resolves via `build/clients/claude.py` into `dist/crew-claude/agents/worker.md` and `dist/cowork/crew/agents/worker.md` (`read`; validated via `claude plugin validate`); OpenClaw strips both client-specific variants (`read`: `build/clients/openclaw.py`). Native file confinement (`3/3` outside-workspace `read_file`/`write_file`/`edit_file` blocked) is `observed` on `agy` `1.6.4`; URL loopback deny patterns are parse-checked (`observed`), with post-release runtime URL-block verification `inferred`.
- **Leakage**: Direct `agy --agent headless-bare` callers also lose `run_command` (intended, because direct callers suffered the identical silent `EPERM` fail-open). Zero impact on `ida`, `pauli`, `bayard`, `james`, or `telegram-ida`.
- **Placement**: `headless-bare.agy.md` owns the `agy` tool schema and `chrome-devtools` flags, and `worker.claude.md` owns the Claude launcher scope and `--settings` JSON.

### Consequences

- Good, because `headless-bare` and `worker.claude.md` agree without permission widening, removing both `a12-allow-worker` Bash auto-denies and silent `EPERM` container escapes while keeping outside-workspace file access blocked (`3/3`).
- Bad, because `headless-bare` and `crew:worker` cannot run shell commands even on hosts where user namespaces or macOS Seatbelt work; jobs needing shell execution stay with `crew:james` or an isolated polecat container until `agy` supports fail-closed sandboxing without unprivileged user namespaces.
- **What would show this decision wrong**: `headless-bare` attempting or executing shell commands after `run_command` removal, native file/web/browser tools escaping `allowNonWorkspaceAccess: false` or loopback blocks (`localhost`, `127.0.0.1`, `[::1]`), or `agy` / `claude` plugin validators rejecting the built agent files.

## History

- **2026-12-25**: Proposed after reverting an unreviewed `"command(*)"` edit to `worker.claude.md` (source of the retained filename); live container probing on `agy` `1.6.4` uncovered silent `EPERM` terminal-sandbox fail-open, selecting non-shell removal and symmetric IPv4/IPv6 loopback denies (`070ecd35c`, built after Step 6 `PASS`).
- **2026-12-26**: Aligned `plugins/crew/agents/james.md`, `plugins/ida/agents/ida.md`, `plugins/ida/README.md`, and `specs/enforcement/evidence-contract.md` (`550d1d7ca`) so cross-client prose marks the Claude-only `worker` launcher `(where available)` rather than referencing a stripped agent on `agy` and OpenClaw.
