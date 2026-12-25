---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# Allow Sandboxed Shell Commands in `crew:worker`'s Headless `agy` Settings

**Implementation status**: **Proposed and unbuilt**, stopped here for independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md` Step 6: `"Build nothing before it passes"`), owner permission sign-off, and live sandbox confinement verification. `plugins/crew/agents/worker.claude.md:15` does **not** include `"command(*)"`.

## Context and Problem Statement

`plugins/crew/agents/headless-bare.agy.md` promises sandboxed shell execution for bounded headless `agy` jobs:

- Line 10 grants `run_command`.
- Line 14 sets `commandExecutionPolicy: sandbox`.
- `specs/agents/agy-headless.md:15-16` documents `run_command` as part of `headless-bare`'s tool surface and states that read-only restrictions in a caller brief are instruction-only unless bounded by the container or OS sandbox.

However, the Claude Code launcher `plugins/crew/agents/worker.claude.md:15` invokes headless `agy` with:

```text
--new-project --sandbox --settings '{"agentMode":"accept-edits","toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true,"allowNonWorkspaceAccess":false,"permissions":{"allow":["read_url(*)","execute_url(*)","mcp(chrome-devtools/*)"],"deny":["read_url(localhost)","read_url(127.0.0.1)"]}}'
```

Because `permissions.allow` omits `"command(*)"`, headless `agy` auto-denies shell execution even inside the terminal sandbox. In `v2.0.1-rc.24` live verification (`790ba556b`, owner's deployment verification notes outside this repository), `a12-allow-worker` spawned `crew:worker` cleanly (`1/1 PASS`), then `agy` returned `denied_actions: [{"action":"command","display_name":"Bash"}]`.

How should `academicOps` resolve the mismatch between `headless-bare.agy.md` promising sandboxed `run_command` and `worker.claude.md:15` denying it?

### Goal, Principles, and Classification

- **Goal**: Reconcile `plugins/crew/agents/worker.claude.md:15` with `headless-bare.agy.md:10,14` and `specs/agents/agy-headless.md:15-16` so bounded jobs that need sandboxed shell commands either run inside the verified sandbox or are explicitly excluded from `worker.claude.md`.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- changing `permissions.allow` in `plugins/crew/agents/worker.claude.md:15` widens a mechanical permission boundary for headless `agy`. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).

## Considered Options

- **Option 1: Change nothing (keep `"command(*)"` omitted)** -- Leaves `worker.claude.md:15` auto-denying Bash on every shell-needing job while `headless-bare.agy.md:10,14` and `specs/agents/agy-headless.md:15-16` advertise sandboxed `run_command`. Causes `a12-allow-worker`-style failures whenever a caller delegates a bounded text transform, test, or inspection command to `crew:worker`.
- **Option 2: Remove `run_command` from `headless-bare.agy.md` (and narrow `specs/agents/agy-headless.md`)** -- Eliminates the mismatch by subtraction, keeping `worker.claude.md:15` strictly non-shell. Avoids any shell permission widening, at the cost of removing shell execution from all `headless-bare` callers (including direct `agy` runs outside `worker.claude.md` that rely on `commandExecutionPolicy: sandbox`).
- **Option 3: Add `"command(*)"` to `permissions.allow` in `plugins/crew/agents/worker.claude.md:15` inside `--new-project --sandbox` (proposed, unbuilt)** -- Restores sandboxed `run_command` to match `headless-bare.agy.md:10,14` and `specs/agents/agy-headless.md:15-16`, keeping `enableTerminalSandbox: true`, `allowNonWorkspaceAccess: false`, `--new-project`, `--sandbox`, and localhost URL denies intact.

## Risks and Unverified Boundary Assumptions

Adding `"command(*)"` widens a mechanical permission boundary and carries risks that are **unverified** in this repository and must be tested before merge/build:

1. **Loopback access asymmetry**: `permissions.deny` blocks only `read_url(localhost)` and `read_url(127.0.0.1)` (and `headless-bare.agy.md:25-26` blocks `*://localhost:*/*` and `*://127.0.0.1:*/*` in `chrome-devtools`). It does **not** deny `execute_url(localhost)`, `execute_url(127.0.0.1)`, IPv6 `[::1]`, or shell commands such as `curl http://127.0.0.1:...` / `curl http://[::1]:...` unless `enableTerminalSandbox: true` / `--sandbox` blocks loopback networking at the OS/sandbox layer. No in-repo test verifies that loopback blocking holds under `command(*)`.
2. **Non-workspace filesystem confinement**: `allowNonWorkspaceAccess: false` and `worker.claude.md:19` state that `agy` sees and changes only its starting directory and temporary directories. No in-repo test verifies whether a shell command allowed by `command(*)` under `enableTerminalSandbox: true` is mechanically prevented from reading or writing outside those directories.
3. **Instruction-only `git commit` exclusion**: `worker.claude.md:3` excludes jobs needing `git commits`, the knowledge base, or files outside one directory, and `specs/agents/agy-headless.md:16` notes that read-only restrictions in a caller brief are instruction-only unless bounded by the container or OS sandbox. Adding `command(*)` makes `git commit` (and other shell mutations inside the starting directory) mechanically reachable whenever `git` is available inside the sandbox.

## Decision Outcome (Proposed, Unbuilt)

Proposed option: **Option 3: Add `"command(*)"` to `permissions.allow` in `plugins/crew/agents/worker.claude.md:15`**, held unbuilt until Step 6 independent review returns `PASS`, the owner signs off on the widened permission, and live sandbox confinement checks verify loopback and non-workspace filesystem boundaries (otherwise adopt Option 2).

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Headless `agy` command execution when `crew:worker` launches `agy --agent headless-bare --new-project --sandbox --settings ...`.
- **Surface**: `plugins/crew/agents/worker.claude.md:15` only (plus matching documentation in `specs/agents/agy-headless.md:20`). Zero hooks, zero `plugins/crew/rules/` changes.
- **Scope**: Framework worker execution boundary (widening shell access inside an existing sandboxed worker launcher), not workflow substance.
- **Lightest-first justification & cited failure pattern**: `v2.0.1-rc.24` `a12-allow-worker` failed on `denied_actions: [{"action":"command","display_name":"Bash"}]` because `worker.claude.md:15` omitted `command(*)` despite `headless-bare.agy.md:10,14` granting `run_command` with `commandExecutionPolicy: sandbox`.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Adds no alternate runner, bypass flag (`--dangerously-skip-permissions`, `--add-dir`), or silent fallback.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and no deployment coordinator, thread, or owner rules are modified here.
- **Audience**: Claude Code callers delegating bounded (`<5m`) jobs to `crew:worker` (including `crew:james` inside Ida sessions per [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).
- **Delivery**:
  - **Claude Code**: `plugins/crew/agents/worker.claude.md` (`read`) -> built into `crew-claude/agents/worker.md` (`build/clients/claude.py`; runtime `inferred` until post-build live verification).
  - **Claude Cowork**: copied verbatim from `dist/crew-claude` into `dist/cowork/crew` and `dist/cowork/crew-v<version>.zip` (`read`: `build/build.py:317`, `build/marketplace.py:135-140,152-156`; runtime `inferred`).
  - **Antigravity (`agy`)**: Zero impact (`worker.claude.md` is Claude-only; `agy` uses `plugins/crew/agents/headless-bare.agy.md`).
  - **OpenClaw**: Zero impact (`worker.claude.md` is Claude-only).
- **Leakage**: Applies solely to `crew:worker` invocations; does not alter `ida`, `crew:pauli`, `crew:bayard`, `crew:james`, or `headless-bare.agy.md` directly. Inside `--agent ida:ida` sessions, `crew:worker` is in ADR 0012's 6-agent session-wide allowlist, so widening `crew:worker`'s shell permission makes sandboxed shell execution reachable by any caller able to spawn `crew:worker` inside an Ida session (still without MCP knowledge-base tools: `worker.claude.md:4-6` keeps `tools: [Bash, Read]` and `headless-bare.agy.md:12-13` keeps `inheritMcp: false`, `inheritCustomizations: false`).
- **Placement**: `plugins/crew/agents/worker.claude.md:15` is the single canonical launcher command for `crew:worker`.

### Post-Step-6 Build Checklist (Blocked Until Step 6 PASS and Owner Sign-Off)

- [ ] Obtain independent Step 6 alignment and axiom review `PASS` on this record, plus explicit owner sign-off on widening `permissions.allow` with `"command(*)"`.
- [ ] Run live sandbox verification confirming whether `--new-project --sandbox` + `enableTerminalSandbox: true` + `allowNonWorkspaceAccess: false` blocks (a) loopback HTTP via shell (`curl http://127.0.0.1:...`, `http://localhost:...`, `http://[::1]:...`), and (b) reads/writes outside the starting directory and temporary directories. If either boundary leaks, stop and add explicit denies or adopt Option 2 instead.
- [ ] Only after both checks clear: add `"command(*)"` to `permissions.allow` in `plugins/crew/agents/worker.claude.md:15` (and consider whether explicit `execute_url(localhost)` / `execute_url(127.0.0.1)` / `[::1]` denies are also warranted).
- [ ] Update `specs/agents/agy-headless.md:20`, `specs/decisions/0012-remove-ida-pkb-search-tool-grants.md:223`, and `specs/README.md`.
- [ ] Run `make lint`, `make test`, `make build-test`, Step 10 post-build review, and re-run `a12-allow-worker` live to confirm shell execution succeeds with empty `.denied_actions` while unauthorized boundaries stay blocked.

### Consequences and What Would Show This Decision Wrong

- **Good**, because it eliminates the contradiction between `headless-bare.agy.md:10,14` and `worker.claude.md:15` while keeping `--new-project`, `--sandbox`, `enableTerminalSandbox: true`, `allowNonWorkspaceAccess: false`, `inheritMcp: false`, and `inheritCustomizations: false` in force.
- **Bad**, because widening `permissions.allow` with `"command(*)"` exposes shell commands inside the sandbox (including `git commit` by instruction only) and reaches any caller able to spawn `crew:worker` under ADR 0012's session-wide 6-agent allowlist.
- **What would show this decision wrong**: live testing showing shell commands inside `worker.claude.md`'s sandbox reaching loopback services (`127.0.0.1`, `localhost`, `[::1]`) or non-workspace files, `crew:worker` performing `git commit` or escaping its starting directory, or `a12-allow-worker` still auto-denying sandboxed commands after `"command(*)"` is added.

## History

- **2026-12-25**: Proposed and held unbuilt after reverting an unreviewed short-path `"command(*)"` edit to `plugins/crew/agents/worker.claude.md:15` flagged during isolated conformance review (`rule`-class permission widening requires a decision record, Step 6 review, owner sign-off, and sandbox boundary verification before building).
