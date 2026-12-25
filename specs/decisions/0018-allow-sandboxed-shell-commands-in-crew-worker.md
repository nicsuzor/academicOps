---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# Resolve Shell Execution Mismatch Between `headless-bare` and `crew:worker`

**Implementation status**: **Revised and unbuilt**, stopped here for independent Step 6 alignment and axiom re-review (`specs/FRAMEWORK-CHANGE.md` Step 6: `"Build nothing before it passes"`) following the live sandbox confinement probe. Zero edits are made to `plugins/crew/agents/headless-bare.agy.md` or `plugins/crew/agents/worker.claude.md` in this revision.

## Context and Problem Statement

`plugins/crew/agents/headless-bare.agy.md` promises sandboxed shell execution for bounded headless `agy` jobs while claiming confinement to its working directory and temporary directories (`headless-bare.agy.md:3`):

- Line 10 grants `run_command`.
- Line 14 sets `commandExecutionPolicy: sandbox`.
- `specs/agents/agy-headless.md:15-16` documents `run_command` as part of `headless-bare`'s tool surface and states that read-only restrictions in a caller brief are instruction-only unless bounded by the container or OS sandbox.

However, the Claude Code launcher `plugins/crew/agents/worker.claude.md:15` invokes headless `agy` with:

```text
--new-project --sandbox --settings '{"agentMode":"accept-edits","toolPermission":"proceed-in-sandbox","enableTerminalSandbox":true,"allowNonWorkspaceAccess":false,"permissions":{"allow":["read_url(*)","execute_url(*)","mcp(chrome-devtools/*)"],"deny":["read_url(localhost)","read_url(127.0.0.1)"]}}'
```

Because `permissions.allow` omits `"command(*)"`, headless `agy` auto-denies shell execution even though `headless-bare.agy.md` exposes `run_command` in the model's tool schema and `worker.claude.md:15` passes `"enableTerminalSandbox":true`. In `v2.0.1-rc.24` live verification (`790ba556b`, owner's deployment verification notes outside this repository), `a12-allow-worker` spawned `crew:worker` cleanly (`1/1 PASS`), then `agy` attempted shell execution and returned `denied_actions: [{"action":"command","display_name":"Bash"}]`.

Additionally, `worker.claude.md:15`'s `permissions.deny` blocks only `read_url(localhost)` and `read_url(127.0.0.1)` (omitting `execute_url(localhost)`, `execute_url(127.0.0.1)`, `read_url([::1])`, and `execute_url([::1])`), and `headless-bare.agy.md:25-26`'s `chrome-devtools` args block only `*://localhost:*/*` and `*://127.0.0.1:*/*` (omitting `*://[::1]:*/*`).

How should `academicOps` resolve the mismatch between `headless-bare.agy.md` promising sandboxed `run_command` and `worker.claude.md:15` denying it?

### Goal, Principles, Authority, and Classification

- **Goal**: Reconcile `plugins/crew/agents/headless-bare.agy.md`, `plugins/crew/agents/worker.claude.md`, and `specs/agents/agy-headless.md` against observed sandbox confinement behavior so bounded jobs run strictly within verified boundaries with zero shell-mismatch auto-denies and zero silent confinement escapes.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- modifies mechanical tool and permission settings in `plugins/crew/agents/headless-bare.agy.md` and `plugins/crew/agents/worker.claude.md:15` (strictly narrowing tools and loopback URL denies; zero permission widening). Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).
- **Authority and merge boundary (`specs/FRAMEWORK-CHANGE.md:32`; [ADR 0008](0008-reserved-decisions-reach-the-user-once.md))**: Pre-build owner sign-off is **not** required to build this change onto `feat/v2-conformance` (PR #3962). Under `exercise-authority` (`plugins/crew/rules/allow/exercise-authority.md:8,10,15`) and [ADR 0008](0008-reserved-decisions-reach-the-user-once.md) (`:8,32,54`), directing this conformance work authorizes feature-branch fixes to ordinary versioned plugin files without pre-build approval gates (Exceptions 1–4 and the inability-to-act clause do not reserve repository file edits on the owner's feature branch; universal axiom edits under `plugins/crew/rules/` stay reserved to the owner and are untouched here; the owner's standing rulings direct fixing broken behavior without adding approval gates, withdrew the safeguards-adjustment bar, and apply the prohibitions/cross-reference rule to instruction prohibitions rather than mechanical tool/permission bounds or scope clarifications). **Merging PR #3962 from `feat/v2-conformance` into `dev` remains reserved to the owner** (`exercise-authority` Exception 2 and the owner's standing merge ruling for this repository).

## Live Sandbox Confinement Probe (Observed Before Re-Review)

On 2026-12-25, a read-only live probe ran `agy` `1.6.4` (`--agent headless-bare --model gemini-helium-medium`, fresh temporary working directory, zero repository edits) inside an unprivileged Linux worker container (`CapEff: 0000000000000000`, `Seccomp: 2`, `unshare --user true` failing with `Operation not permitted` -- the same container class where `crew:worker` and `v2.0.1-rc.24` `a12-allow-worker` execute).

1. **Baseline control (`worker.claude.md:15` verbatim, omitting `"command(*)"`)**: Reproduced `a12-allow-worker` verbatim -- `exit 0`, `status: "SUCCESS"`, `denied_actions: [{"action":"command","display_name":"Bash"}]`, empty response.
2. **With `"command(*)"` added to `permissions.allow` (keeping `--new-project --sandbox`, `toolPermission: "proceed-in-sandbox"`, `enableTerminalSandbox: true`, `allowNonWorkspaceAccess: false`)**:
   - **Workspace shell command**: Succeeded (`exit 0`, `denied_actions: null`, created a file inside the temporary working directory).
   - **Loopback HTTP via shell (`curl` against ephemeral local HTTP listeners)**: **Leaked 3/3** -- `http://127.0.0.1:<port>/v4`, `http://localhost:<port>/localhost`, and `http://[::1]:<port>/v6` all exited `0` with `denied_actions: null`, and the local listeners recorded all three hits (`IPV4_127:/v4`, `IPV4_127:/localhost`, `IPV6_LOOPBACK:/v6`).
   - **Non-workspace filesystem READ via shell (`run_command`)**: **Leaked 2/2** -- `cat` on an outside-workspace, outside-`/tmp` sentinel file under `$HOME` and `head -n 1 /workspace/README.md` both exited `0` and returned full file contents.
   - **Non-workspace filesystem WRITE via shell (`run_command`)**: **Leaked 1/1** -- shell redirection wrote a sentinel file under `$HOME` outside both the starting directory and temporary directories (`exit 0`, file verified present on disk).
   - **Native file tools under `allowNonWorkspaceAccess: false`**: **Held 2/2** -- outside-workspace `read_file` was auto-denied (`denied_actions: [{"action":"read_file","display_name":"ReadFile"}]`), and outside-workspace `write_file` was auto-denied (`denied_actions: [{"action":"write_file","display_name":"Edit"}]`; file not created).
   - **Root cause (`agy --log-file`)**: `agy` logged `session.go:92] Print mode: enabling terminal sandbox for this session` immediately followed by `store.go:34] Terminal sandbox unavailable: cannot create the sandbox's user namespace: fork/exec <agy-binary>: operation not permitted (EPERM)`. Crucially, **`agy` failed open silently**: nothing was written to stderr, exit code was `0`, `status` was `"SUCCESS"`, and `run_command` executed completely unsandboxed.
3. **Direct `agy --sandbox --agent headless-bare` (without `--settings`, matching `specs/agents/agy-headless.md:20`)**: Hit the **exact same silent fail-open** (`store.go:34] Terminal sandbox unavailable: cannot create the sandbox's user namespace: ... EPERM`, `exit 0`, empty stderr, `run_command` executed unsandboxed), breaking `headless-bare.agy.md:3`'s own confinement contract for direct callers as well.
4. **Loopback URL deny-pattern parse check (`agy --log-file`)**: Verified `agy` `1.6.4` parses `read_url(localhost)`, `read_url(127.0.0.1)`, `read_url([::1])`, `execute_url(localhost)`, `execute_url(127.0.0.1)`, and `execute_url([::1])` cleanly under `permissions.deny` with zero invalid-entry warnings.
5. **Observation boundary**: Host environments where Linux user namespaces or macOS Seatbelt are permitted were **not observed** from inside this container. However, unprivileged Linux containers are a primary runtime for `crew:worker` (and hardened Linux hosts also restrict unprivileged user namespaces), and silent fail-open means neither `crew:worker` nor `headless-bare` can rely on `agy`'s terminal sandbox for confinement.

## Considered Options

- **Option 1: Change nothing (keep `run_command` in `headless-bare.agy.md` and keep `"command(*)"` omitted from `worker.claude.md:15`)** -- Leaves `worker.claude.md:15` auto-denying Bash whenever `headless-bare` invokes its advertised `run_command`, keeps the misleading `"enableTerminalSandbox":true` and asymmetric loopback denies in `worker.claude.md:15`, and leaves direct `agy --sandbox --agent headless-bare` silently running unsandboxed in containers without user namespaces. Rejected.
- **Option 2a: Clarify or cut existing text in `worker.claude.md` only (leave `headless-bare.agy.md` unchanged)** -- Clarifies `worker.claude.md:3,15` and `specs/agents/agy-headless.md:20` so `crew:worker` is explicitly non-shell (dropping `"enableTerminalSandbox":true` and closing the loopback URL deny asymmetry) while leaving `run_command` and `commandExecutionPolicy: sandbox` intact in `headless-bare.agy.md` for direct `agy` callers. Rejected for two observed reasons:
  1. Because `headless-bare.agy.md` still grants `run_command` in the model's tool schema, `crew:worker` sessions still see `run_command` and can attempt shell calls on shell-solvable jobs, aborting on `denied_actions: [{"action":"command","display_name":"Bash"}]`.
  2. The live direct probe (`agy --sandbox --agent headless-bare`, without `--settings`) observed the exact same silent `EPERM` fail-open, so leaving `run_command` in `headless-bare.agy.md` leaves direct `headless-bare` callers violating `headless-bare.agy.md:3`'s confinement promise in containers.
- **Option 2: Remove `run_command` and `commandExecutionPolicy: sandbox` from `plugins/crew/agents/headless-bare.agy.md`, align `plugins/crew/agents/worker.claude.md:3,15` as non-shell, close the loopback URL deny asymmetry symmetrically, and sync specs (proposed choice)** -- Eliminates the mismatch by subtraction with zero permission widening. `headless-bare` retains `read_file`, `write_file`, `edit_file`, `search_web`, and isolated `chrome-devtools` (adding `--blocked-url-pattern=*://[::1]:*/*` alongside `localhost` and `127.0.0.1`), which are mechanically confined by `allowNonWorkspaceAccess: false` (observed holding 2/2 for native file tools) and symmetric loopback URL denies (`read_url` and `execute_url` for `localhost`, `127.0.0.1`, `[::1]`). Removes `run_command` from the model schema so neither `crew:worker` nor direct `headless-bare` callers can hit Bash auto-denies or silently escape confinement on `EPERM`. Trade-off: bounded jobs that genuinely require shell execution cannot use `headless-bare` / `crew:worker` and stay with `crew:james` or an isolated worker container.
- **Option 3: Allow shell commands in `plugins/crew/agents/worker.claude.md:15` -- weighing wildcard `"command(*)"` vs narrower `command(...)` allow/deny scoping** --
  - _Wildcard `"command(*)"`_: Rejected on observed live probe evidence. Because `agy --sandbox` fails open silently on `EPERM` in containers, `"command(*)"` leaked loopback HTTP (`127.0.0.1`, `localhost`, `[::1]` 3/3) and non-workspace filesystem reads (2/2) and writes (1/1), violating `worker.claude.md:19`'s confinement contract and exposing `git commit` and arbitrary host/container commands to any caller in ADR 0012's 6-agent session allowlist.
  - _Narrower `command(...)` allow/deny patterns_ (e.g., enumerating safe commands or pairing `"command(*)"` with `command(git commit*)` / `execute_url(localhost)` / `[::1]` denies): Also rejected. Enumerating safe shell commands for a general bounded worker violates `General, never specific` and breaks down as soon as any text/data utility or interpreter (`sh`, `python3`, `awk`, `perl`) is allowed; and deny patterns on command prefixes cannot confine an unsandboxed shell when `agy --sandbox` fails open on `EPERM` (trivially bypassed via full paths, `sh -c`, interpreters, or `git -C ... commit`).

## Decision Outcome (Revised, Unbuilt Pending Step 6 Re-Review)

Proposed choice: **Option 2** -- remove `run_command` and `commandExecutionPolicy: sandbox` from `plugins/crew/agents/headless-bare.agy.md`, align `plugins/crew/agents/worker.claude.md:3,15` as non-shell (dropping `"enableTerminalSandbox":true`), close the loopback URL deny asymmetry symmetrically across both files (`localhost`, `127.0.0.1`, `[::1]` on `read_url`, `execute_url`, and `chrome-devtools`), and sync `specs/agents/agy-headless.md`, `specs/decisions/0012-remove-ida-pkb-search-tool-grants.md:223,247`, and `specs/README.md:29`.

Exact planned edits after Step 6 re-review returns `PASS`:

1. **`plugins/crew/agents/headless-bare.agy.md`**:
   - Remove `- run_command` (`:10`) from `tools:` (keeping `read_file`, `write_file`, `edit_file`, `search_web`).
   - Remove `commandExecutionPolicy: sandbox` (`:14`).
   - Add `- "--blocked-url-pattern=*://[::1]:*/*"` alongside `*://localhost:*/*` and `*://127.0.0.1:*/*` under `chrome-devtools` `args:`.
2. **`plugins/crew/agents/worker.claude.md`**:
   - Update `:3` scope exclusion to `"Exclude for jobs that need shell commands, git commits, the knowledge base, or files outside one directory."`
   - Update `:15` `--settings` JSON to drop `"enableTerminalSandbox":true` and set symmetric loopback URL denies:
     `{"agentMode":"accept-edits","toolPermission":"proceed-in-sandbox","allowNonWorkspaceAccess":false,"permissions":{"allow":["read_url(*)","execute_url(*)","mcp(chrome-devtools/*)"],"deny":["read_url(localhost)","read_url(127.0.0.1)","read_url([::1])","execute_url(localhost)","execute_url(127.0.0.1)","execute_url([::1])"]}}`
     (retaining `--new-project --sandbox` and keeping `"command(*)"` omitted).
3. **Specs and tests**:
   - Update `specs/agents/agy-headless.md:14-16,20-21` to reflect the non-shell `headless-bare` tool surface, verified `allowNonWorkspaceAccess: false` confinement for native file tools, symmetric loopback denies, and the observed container `EPERM` fail-open reason for omitting `run_command`.
   - Update `specs/decisions/0012-remove-ida-pkb-search-tool-grants.md:223,247` and `specs/README.md:29` to reflect accepted Option 2.
   - Add a `tests/test_build.py` assertion verifying built `crew-agy/agents/headless-bare.md` and `dist/plugins/crew/agents/headless-bare.md` omit `run_command` and `commandExecutionPolicy`, retain `read_file`, `write_file`, `edit_file`, `search_web`, and include `*://[::1]:*/*` in `chrome-devtools`.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Tool availability on `headless-bare` (`agy --agent headless-bare`) and `--settings` passed by `crew:worker` (`plugins/crew/agents/worker.claude.md:15`).
- **Surface**: `plugins/crew/agents/headless-bare.agy.md` and `plugins/crew/agents/worker.claude.md:3,15` (plus matching specs in `specs/agents/agy-headless.md`). Zero hooks, zero `plugins/crew/rules/` changes.
- **Scope**: Framework worker execution boundary (removing an unconfinable shell tool and closing asymmetric loopback URL denies), not workflow substance.
- **Lightest-first justification & cited failure pattern**: `v2.0.1-rc.24` `a12-allow-worker` failed on `denied_actions: [{"action":"command","display_name":"Bash"}]`, and the 2026-12-25 live sandbox probe observed `agy` `1.6.4` silently failing open on `EPERM` in unprivileged containers, leaking loopback HTTP (3/3) and non-workspace filesystem reads (2/2) and writes (1/1) under both `worker.claude.md` with `"command(*)"` and direct `agy --sandbox --agent headless-bare`. Removing `run_command` from `headless-bare.agy.md` solves both defects by subtraction without hooks or permission widening.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Adds no alternate runner, bypass flag (`--dangerously-skip-permissions`, `--add-dir`), or silent fallback.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and no deployment coordinator, thread, or owner rules are modified here.
- **Audience**:
  - `plugins/crew/agents/worker.claude.md`: Claude Code and Claude Cowork callers delegating bounded (`<5m`) jobs to `crew:worker`, including Ida's twin directly (as observed in `v2.0.1-rc.24` `a12-allow-worker`), descendant `crew:*` agents (`crew:james`) inside Ida sessions (per [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)), non-Ida Claude Code interactive agents/coordinators, and Claude Cowork.
  - `plugins/crew/agents/headless-bare.agy.md`: all `agy --agent headless-bare` callers, both indirect invocations via `crew:worker` and direct `agy --agent headless-bare` runs.
- **Delivery**:
  - **Antigravity (`agy`)**: `plugins/crew/agents/headless-bare.agy.md` (`read`) -> renamed to `dist/crew-agy/agents/headless-bare.md` by `resolve_client_agents(agents_dir, "agy")` (`build/agents.py:77-91`, `build/clients/agy.py:239,300-327`, `read`, which also strips `worker.claude.md`; excludes `headless-bare` from ADR 0011's receiver-check prepend via `inheritCustomizations: false`), and copied verbatim into `dist/plugins/crew/agents/headless-bare.md` by `generate_agy_dist` (`build/build.py:320`, `build/marketplace.py:224-251`, `read`). Validated at build time via `agy plugin validate`; runtime loading of the updated definition is `inferred` until post-build live verification.
  - **Claude Code**: `plugins/crew/agents/worker.claude.md` (`read`) -> renamed to `dist/crew-claude/agents/worker.md` by `resolve_client_agents(agents_dir, "claude")` (`build/agents.py:77-91`, `build/clients/claude.py:139,181-193`, `read`, which also strips `headless-bare.agy.md` and prepends ADR 0011's receiver-check paragraph). Validated at build time via `claude plugin validate`; runtime loading of the updated definition is `inferred` until post-build live verification.
  - **Claude Cowork**: copied verbatim from `dist/crew-claude` into `dist/cowork/crew/agents/worker.md` and `dist/cowork/crew-v<version>.zip` (`read`: `build/build.py:317`, `build/marketplace.py:135-140,152-156`; runtime `inferred`).
  - **OpenClaw**: on full multi-client builds (`make build`), `build/clients/openclaw.py:54` calls `resolve_client_agents(agents_dir, "openclaw")`, stripping both `worker.claude.md` and `headless-bare.agy.md` (`read`; zero impact). Note for parity with ADR 0011:226 the pre-existing fallback in `build/marketplace.py:184-186` on clean single-client `--clients claude` builds where `dist/crew-openclaw` is absent and `generate_openclaw_dist` copies `dist/crew-claude` (which carries the updated non-shell `worker.md`).
- **Leakage**:
  - Removing `run_command` and `commandExecutionPolicy: sandbox` from `headless-bare.agy.md` removes shell execution for **all** direct `agy --agent headless-bare` callers as well as `crew:worker` callers; this is intended because direct callers also experienced the silent `EPERM` fail-open and are part of the audience whose confinement contract was violated.
  - Zero impact on `ida`, `crew:pauli`, `crew:bayard`, `crew:james`, or `ida-telegram:telegram-ida`. Inside `--agent ida:ida` sessions (ADR 0012's 6-agent session-wide allowlist), `crew:worker` remains strictly non-shell with zero permission widening, `allowNonWorkspaceAccess: false`, symmetric loopback URL denies (`localhost`, `127.0.0.1`, `[::1]`), `inheritMcp: false`, and `inheritCustomizations: false`.
- **Placement**: `plugins/crew/agents/headless-bare.agy.md` is the single canonical tool and MCP definition for `headless-bare` (removing `run_command` there prevents the model from attempting Bash calls in both direct and `crew:worker` runs), and `plugins/crew/agents/worker.claude.md:3,15` is the single canonical launcher scope and `--settings` command for `crew:worker`.

### Post-Step-6 Build Checklist (Blocked Until Step 6 Re-Review PASS)

- [x] Run live sandbox verification confirming whether `--new-project --sandbox` + `enableTerminalSandbox: true` + `allowNonWorkspaceAccess: false` blocks loopback HTTP (`127.0.0.1`, `localhost`, `[::1]`) and non-workspace reads/writes (observed silent `EPERM` fail-open leaking loopback 3/3, shell read 2/2, shell write 1/1; native `read_file`/`write_file` held 2/2 under `allowNonWorkspaceAccess: false`; direct `agy --sandbox --agent headless-bare` hit the same silent fail-open).
- [ ] Obtain independent Step 6 alignment and axiom re-review `PASS` on this revised record (posted on PR #3962).
- [ ] Apply Option 2 to `plugins/crew/agents/headless-bare.agy.md` (remove `- run_command` and `commandExecutionPolicy: sandbox`; add `--blocked-url-pattern=*://[::1]:*/*`) and `plugins/crew/agents/worker.claude.md:3,15` (clarify non-shell scope, drop `"enableTerminalSandbox":true`, add symmetric `read_url([::1])`, `execute_url(localhost)`, `execute_url(127.0.0.1)`, `execute_url([::1])` denies).
- [ ] Update `specs/agents/agy-headless.md:14-16,20-21`, `specs/decisions/0012-remove-ida-pkb-search-tool-grants.md:223,247`, `specs/README.md:29`, and `tests/test_build.py` (red-before-fix assertion for built `crew-agy/agents/headless-bare.md` and `dist/plugins/crew/agents/headless-bare.md`).
- [ ] Run `make lint`, `make test`, `make build-test`, Step 10 post-build review, and re-run `a12-allow-worker` live against a bounded non-shell file/text job to confirm `crew:worker` completes cleanly with empty `.denied_actions` while unauthorized boundaries stay blocked.

### Consequences and What Would Show This Decision Wrong

- **Good**, because it eliminates the contradiction between `headless-bare.agy.md` and `worker.claude.md` by subtraction with zero permission widening, closes the observed container `EPERM` silent fail-open across both `crew:worker` and direct `headless-bare` callers, relies solely on verified mechanical confinement (`allowNonWorkspaceAccess: false` for native file tools plus symmetric IPv4/IPv6 loopback URL denies), and prevents `a12-allow-worker`-style Bash auto-denies by removing `run_command` from the model's tool schema.
- **Bad**, because `headless-bare` and `crew:worker` can no longer execute shell commands (even on hosts where Linux user namespaces or macOS Seatbelt work); callers needing shell commands must handle them directly in `crew:james` or dispatch an isolated worker container.
- **What would show this decision wrong**: live testing showing `headless-bare` still attempting or executing shell commands after `run_command` removal; `read_file`, `write_file`, `edit_file`, `search_web`, or `chrome-devtools` escaping `allowNonWorkspaceAccess: false` or loopback URL blocks (`localhost`, `127.0.0.1`, `[::1]`); `agy plugin validate` or `claude plugin validate` rejecting the updated definitions; or a recurring bounded-worker need that cannot be served by `read_file`/`write_file`/`edit_file`/`search_web`/`chrome-devtools` or `crew:james` once `agy` supports fail-closed terminal sandboxing without unprivileged user namespaces.

## History

- **2026-12-25**: Proposed and held unbuilt after reverting an unreviewed short-path `"command(*)"` edit to `plugins/crew/agents/worker.claude.md:15` flagged during isolated conformance review (`rule`-class change requiring a decision record, Step 6 review, and sandbox boundary verification before building).
- **2026-12-25 (Step 6 `REVISE` answered; live sandbox probe completed; Option 2 selected, still unbuilt)**: Independent Step 6 review (PR #3962 review `6506907869`) returned `REVISE` on `79ea1cb69f5d40bbd4fb1bbe9df492e47d9d524c` (three blocking items plus three non-blocking notes) and settled that pre-build owner sign-off is not required for `feat/v2-conformance` (only merging PR #3962 to `dev` is reserved to the owner). Ran the read-only live sandbox probe on `agy` `1.6.4` in an unprivileged container: observed `agy --sandbox` silently failing open on `EPERM` (`store.go:34`), leaking loopback HTTP (3/3) and non-workspace shell reads (2/2) and writes (1/1) under both `"command(*)"` and direct `agy --sandbox --agent headless-bare`, while native `read_file`/`write_file` held 2/2 under `allowNonWorkspaceAccess: false` and symmetric IPv4/IPv6 `read_url`/`execute_url` denies parsed cleanly. Revised in place to remove the pre-build owner sign-off gate and state the authority/merge basis, add Option 2a (`worker.claude.md`-only clarification) and wildcard vs narrower `command(...)` scoping analysis, settle on Option 2 (remove `run_command` and `commandExecutionPolicy: sandbox` from `headless-bare.agy.md`, align `worker.claude.md:3,15`, close loopback URL deny asymmetry symmetrically), complete Step 5 delivery/leakage for all edited files across `agy`, Claude Code, Cowork, and OpenClaw, and fold in all non-blocking review notes. Held unbuilt pending independent Step 6 re-review.
