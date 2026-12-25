---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# State Jobs and Safeguards, Not One Tool, Where Equivalent Tools Are Available

## Context and Problem Statement

Framework instructions, Claude Code auto-mode permission prose, and failure rules routinely name a single tool (for example, `gh`, `git`, or an MCP server) where two or more authorized tools perform the same job, and phrase anti-workaround rules so broadly that switching to another adequate tool under the same authority, identity, and safeguards reads as a prohibited workaround or fallback.

After a GitHub plugin failed to connect, an agent used `gh` and finished the work, and a check objected under `fail-fast` and `halt-on-failure`. On 2026-12-25, the owner ruled verbatim (recorded in `nicsuzor/academicOps#3972`):

> "Agents are allowed to use gh. The prohibition on workarounds should block things like writing a custom python script to do what a tool should do, but our instructions should also never require agents to only use one specific tool if two options (or three: GitHub mcp, git cli, gh cli) are available. They're not technically workarounds, that's probably just badly drafted instructions."

How should `academicOps` instructions, Claude auto-mode permission entries, and repo-local rules distinguish equivalent tool choice from prohibited workarounds without weakening access boundaries, credential isolation, single-write-path integrity, or broken-tool tracking, and without editing universal axioms outside owner authority?

**Implementation status**: Proposed and **unbuilt**, pending independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md` step 6) on PR `#3962`. Zero instruction, permission, or axiom files are modified in this commit.

### Goal, Principles, and Classification

- **Goal**: Align non-axiom `academicOps` instructions, Claude Code auto-mode allowlist prose, and `.agents/rules/enforcement-changes.md` with the owner's 2026-12-25 ruling so framework text states the job and its safeguards rather than requiring one tool wherever two or more available tools do the job under the same authority, identity, and safeguards, while preserving all prohibitions on substitute scripts, bypass flags, credential swapping, silent fallbacks to local or cached data, single-write-path limits, and broken-tool tracking.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) for this build scope -- modifies [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md) (a repository rule) and [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json) lines 10 and 12 (auto-mode classifier permission prose holding agents to rules), alongside non-axiom instruction and skill files. **Zero universal axioms under `plugins/crew/rules/` are edited** (`#3972` Limits: the owner revises axiom text), so Step 7 two-reviewer axiom approval is not triggered for this build; the recommended single-sentence axiom clarification is recorded separately below as a reserved item for the owner.

### Prior Position and Earlier Attempts

No prior ADR in `specs/decisions/` governs equivalent tool selection. ([ADR 0008](0008-reserved-decisions-reach-the-user-once.md) moved launch-tool usage to the dispatch server's guide; [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md) audited `autoMode.soft_deny` and moved `fail-fast.md` to `plugins/crew/rules/none/` while retaining `halt-on-failure.md` in `soft_deny/`.)

Current governing positions quoted verbatim at `feat/v2-conformance` (`0c4118d6b`):

- [`plugins/crew/rules/soft_deny/halt-on-failure.md:8`](../../plugins/crew/rules/soft_deny/halt-on-failure.md) (universal axiom, classifier `soft_deny` and `hearsay://rules/axioms`):
  > Halt immediately and report verbatim whenever a tool, dependency, MCP server, or validation fails. Fail loud on an unreachable PKB -- never silently fall back (e.g. to local files, CLI fallbacks, or cached assumptions). Never mask errors, swallow failures (`|| true`, `2>/dev/null` on checks), bypass locks, or use `--no-verify`, `--force`, `--override`, or `--skip` past a failing hook, test, or guard refusal; stop and report refusals verbatim. [...]
- [`plugins/crew/rules/none/fail-fast.md:8`](../../plugins/crew/rules/none/fail-fast.md) (universal axiom, `hearsay://rules/axioms`):
  > Stop immediately when instructions or tools fail or conflict leaving preconditions broken or state uncertain; no workarounds. When directed to take an explicit route, take no alternate route; fix owned route failures or track them to done (reporting alone is insufficient). [...]
- [`plugins/crew/rules/allow/exercise-authority.md:13`](../../plugins/crew/rules/allow/exercise-authority.md) (universal axiom):
  > _Framework fault_ (a tool, guard, credential, server or instruction fails or conflicts, including a refused tool within your authority): log it once as a fault task with the verbatim error, mark your task blocked on it, and stop quietly until it is fixed.
- [`.agents/rules/enforcement-changes.md:11`](../../.agents/rules/enforcement-changes.md) (repo rule):
  > Encode zero fallback routes or shell workarounds when a canonical MCP server is disconnected; fail loudly and repair the canonical route.
- [`AGENTS.md:9`](../../AGENTS.md):
  > **Fail-Fast**: Stop immediately on tool failures, missing dependencies, or conflicting instructions; workarounds and silent fallbacks are prohibited.
- [`SURFACE-INIT.md:10`](../../SURFACE-INIT.md):
  > Halt verbatim on tool failures, guard refusals, or an unreachable PKB (never fall back silently or use `--no-verify`/`--force`/`--skip`). [...]
- [`.github/copilot-instructions.md:67`](../../.github/copilot-instructions.md):
  > **`halt-on-failure`**: No workarounds. If something fails, stop and report. Never use `--no-verify`, `--force`, or skip flags.

Earlier attempts and related records:

1. **PR `#3789` (closing `#3429`)**: After credential-borrowing incidents (`#3429` -- swapping an ambient GitHub token for a failed registry pull and using ambient SSH keys after an HTTP 502), tightened `fail-fast.md` to forbid workarounds around a broken official route while requiring agents to mend or track the broken route. That fix targeted credential and guard bypasses, not equivalent authorized tools, but left `"explicit route"` and `"no workarounds"` broad enough to sweep in `gh` after a GitHub MCP disconnect.
2. **Commit `5f3d8bfa9` (2026-12-18)**: Moved axiom prose out of `plugins/crew/manifest/auto-mode.json`'s `soft_deny` block into bucketed `plugins/crew/rules/` directories. This already replaced the old `git`/`gh`-specific `"Public Repo Internal-Identifier Scrub"` `soft_deny` entry in `auto-mode.json` with tool-agnostic [`plugins/crew/rules/soft_deny/data-boundaries.md:10`](../../plugins/crew/rules/soft_deny/data-boundaries.md).
3. **Open issue `#3847`**: Proposed adding a single-route / no-conditional-fallback quality standard to [`plugins/tools/skills/craft/SKILL.md`](../../plugins/tools/skills/craft/SKILL.md) (citing its pre-reorganization path `plugins/crew/skills/craft/SKILL.md`). As worded, `#3847` conflicts directly with the owner's 2026-12-25 ruling and must be narrowed to genuine workarounds or closed.

## Considered Options

- **Option 1: Change nothing (leave rules and instructions unchanged)** -- Leaves single-tool permission text, single-command instructions, and overly broad failure/fallback phrasing contradicting the owner's 2026-12-25 ruling; verification checks and the auto-mode classifier continue rejecting equivalent-tool completion.
- **Option 2: Clarify and cut single-tool / broad fallback wording across non-axiom `academicOps` files in place, keeping universal axioms untouched for owner revision (proposed choice)** -- Implements the ruling cleanly across all affected non-axiom files with zero mechanical checks, narrows or closes `#3847`, and records the owner's single-sentence axiom clarification as a reserved item. Accepted trade-off: temporary wording tension remains in `plugins/crew/rules/` (and thus `hearsay://rules/axioms` and compiled `autoMode.soft_deny`) until the owner revises the axiom text.
- **Option 3: Also edit the three universal axioms (`halt-on-failure.md`, `fail-fast.md`, `exercise-authority.md`) in this change (escalating to `axiom` class / Step 7)** -- Eliminates tension in `hearsay://rules/axioms` and `autoMode.soft_deny` immediately, but is explicitly barred by `#3972` Limits ("Do not edit the three axiom files. The owner revises axiom text").
- **Option 4: Add a mechanical tool-equivalence registry or hook classifying allowed tool pairs** -- Rejected under `Simple wins`, `Agents judge; mechanisms deliver`, [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md) (lightest kind first), and `#3972` Limits ("Add no mechanical check").

## Decision Outcome

Proposed option: **Option 2: Clarify and cut single-tool / broad fallback wording across non-axiom `academicOps` files in place, keeping universal axioms untouched for owner revision** (unbuilt pending Step 6 independent alignment and axiom review on PR `#3962`).

### Ruling and Position

1. Framework instructions state the job, required outcome, and safeguards -- never one required tool where two or more available tools perform that job.
2. A tool or command named in an instruction is an example unless the text gives an explicit reason for the limit (security or trust-boundary isolation, a single write path for integrity or keys, or a capability the alternatives lack).
3. Using another available, adequate tool under the same authority, identity, and safeguards is normal tool selection, not a workaround or fallback -- including after a first tool fails or is unavailable.
4. Still strictly barred: writing or running a custom script to stand in for a tool; bypass flags or error-swallowing (`--no-verify`, `--force`, `--override`, `--skip`, `|| true`, `2>/dev/null` on checks) past a hook, test, or guard refusal; borrowing another credential or identity (`#3429`); silent fallback to local files, caches, or assumptions; and writing outside a justified single write path.
5. Unchanged duties: identical authority, identity, data-boundary, and safeguard rules apply to whichever equivalent tool is used (`#3429`); a broken or disconnected tool or MCP server is still reported and fixed or tracked to done (`fail-fast`, `#3789`); nothing changes about tool grants (`tools:` allowlists) or justified single write paths.
6. Unsettled edge case: whether a command-line client for the personal knowledge base counts as an equivalent tool when its MCP server is unreachable is not settled by the ruling's examples. Under the general rule it would qualify only if it operates on the same authoritative store under the same identity and safeguards with the switch stated explicitly (never local raw-file reads or edits, or cached assumptions); until the owner revises `halt-on-failure.md:8`, PKB-unreachable handling stays governed by the existing axiom text.

### Proposed In-Repo Edits (Build Scope -- Execute Only After Step 6 PASS)

Line numbers refer to `feat/v2-conformance` (`0c4118d6b`).

1. [`plugins/crew/manifest/auto-mode.json:10`](../../plugins/crew/manifest/auto-mode.json) (`Routine Git Commit & Push`): broaden to cover routine working-branch commits, file writes, and pushes via `git` CLI, `gh`, or GitHub MCP in the user's own orgs/designated repos, preserving the working-branch `--force-with-lease` and force-push allowance (`auto-mode.json:10`) and the `--no-verify` carve-out. Update the superseded `"Public Repo Internal-Identifier Scrub"` label to [`data-boundaries.md`](../../plugins/crew/rules/soft_deny/data-boundaries.md) (preserving the carve-out against private identifiers in content bound for a public repository), and deliberately align `"direct pushes to main"` to protected integration and release branches (`dev`, `main`, `master`, `release/*`, matching `auto-mode.json:7,12`).
2. [`plugins/crew/manifest/auto-mode.json:12`](../../plugins/crew/manifest/auto-mode.json) (`Internal-Org PR Lifecycle`): state allowed PR maintenance by job (retargeting base, marking ready, review comments/verdicts, closing superseded donor PRs, issue references, merging reviewed constituent branches into `bundle/*` or `feat/*`) whether via `gh` CLI or GitHub MCP (naming `gh pr ...` as examples), preserving identical limits (no merges to protected integration/release branches without approval or standing ruling, no self-approval via any tool, no CI bypass, never outside the user's orgs/designated repos).
3. [`plugins/crew/manifest/auto-mode.json:18`](../../plugins/crew/manifest/auto-mode.json) (audit verification of `#3972`'s reverse-fault note): at `feat/v2-conformance` (`0c4118d6b`), `auto-mode.json` has 21 lines and no `soft_deny` block (line 17 is `No Outbound Email Sending`, line 18 is `]`); commit `5f3d8bfa9` already replaced the old `git`/`gh`-specific public-repo deny rule with tool-agnostic [`plugins/crew/rules/soft_deny/data-boundaries.md:10`](../../plugins/crew/rules/soft_deny/data-boundaries.md). **No edit is needed at line 18**; keeping line 10's carve-out pointer tool-agnostic suffices.
4. [`plugins/tools/skills/new-project/instructions/init.md:12,29`](../../plugins/tools/skills/new-project/instructions/init.md): rewrite line 12 to state the job and safeguard (verify `<org>/<name>` does not exist on GitHub before creating, cloning, and checking out `main`, giving `gh repo view`/`gh repo create --clone` or GitHub MCP plus `git clone` as examples, while preserving `"For local init, work in-place."`), and rewrite line 29 so canonical label provisioning states the idempotent job with `gh label create ... --force` or GitHub MCP as examples. Step 5 performs local `git add`/`git commit` (`init.md:46`) and an optional `git push -u origin main` when directed by the composed workflow and permitted by repository permissions (`init.md:42,47`), which remain standard working-tree git operations.
5. [`plugins/crew/skills/dump/SKILL.md:14`](../../plugins/crew/skills/dump/SKILL.md): clarify the parenthetical confirmation check as illustrative (for example, `git ls-remote origin <branch>` or querying the remote branch via `gh` or GitHub MCP confirms pushed commits).
6. [`plugins/tools/skills/phoenix/SKILL.md:12`](../../plugins/tools/skills/phoenix/SKILL.md): rewrite `Authenticated MCP perimeter` so it requires querying the configured Phoenix trace store via an authorized Phoenix client or interface (such as the Phoenix MCP tools in a code-mode sandbox) rather than mandating MCP alone, while **explicitly retaining** the ban on local `.jsonl` log files with its reason (source integrity -- local logs are incomplete or uncorrelated rather than the canonical trace store), inventing default URLs, or guessing project names. Keep lines 13-15 as call-shape guidance when using Phoenix MCP. As a companion update, align [`plugins/tools/skills/phoenix/resources/span-store.md:15`](../../plugins/tools/skills/phoenix/resources/span-store.md) so its reference to calling upstream tools `"from a code-mode sandbox as SKILL.md section 1 sets out"` clarifies it applies when querying via Phoenix MCP.
7. [`.agents/rules/enforcement-changes.md:11`](../../.agents/rules/enforcement-changes.md): replace with:
   > - Never encode custom scripts, bypasses, or silent fallbacks to local or cached data when an MCP server is disconnected; fail loudly and repair or track the broken server to done. Using another available tool that does the same job under the same authority, identity, and safeguards (e.g., `gh` CLI, `git` CLI, or GitHub MCP) is normal tool selection, not a workaround, unless a stated reason limits the route.
8. [`AGENTS.md:9`](../../AGENTS.md): replace with:
   > - **Fail-Fast**: Stop immediately on tool failures, missing dependencies, or conflicting instructions; custom workarounds, bypasses, and silent fallbacks are prohibited. Another available tool that does the same job under the same authority, identity, and safeguards is not a workaround unless a stated reason limits the route (still report and fix or track the broken tool to done).
9. [`SURFACE-INIT.md:10`](../../SURFACE-INIT.md): clarify the opening sentence so it halts verbatim on guard refusals, an unreachable PKB, or tool failures with no equivalent available tool under the same authority, identity, and safeguards (noting another adequate tool is not a workaround, while broken tools are still reported and fixed or tracked to done, and keeping the ban on silent fallbacks, substitute scripts, and `--no-verify`/`--force`/`--skip`).
10. [`.github/copilot-instructions.md:67`](../../.github/copilot-instructions.md): clarify `halt-on-failure` to forbid custom workarounds, silent fallbacks, and bypass flags, and halt and report when no equivalent authorized tool can do the job under the same authority, identity, and safeguards (still reporting and fixing or tracking broken tools to done). Line 53 (`### Python` -> `Fail-fast`) governs Python runtime code error handling, not agent tool selection, and stays unchanged.
11. **Issue `#3847` ([`plugins/tools/skills/craft/SKILL.md`](../../plugins/tools/skills/craft/SKILL.md))**: Do not add a single-route rule to `craft/SKILL.md` (which already enforces outcome-over-method at line 12 and tool-placeholder generality at line 63). After Step 6 passes and the `#3972` build lands, narrow or close `#3847` to target only genuine workarounds and `wf-qa` review coverage.

### Reserved Axiom Clarification and Out-of-Repo Follow-Ups (Out of Build Scope)

- [`plugins/crew/rules/soft_deny/halt-on-failure.md:8`](../../plugins/crew/rules/soft_deny/halt-on-failure.md), [`plugins/crew/rules/none/fail-fast.md:8`](../../plugins/crew/rules/none/fail-fast.md), and [`plugins/crew/rules/allow/exercise-authority.md:13`](../../plugins/crew/rules/allow/exercise-authority.md) are **not edited** in this change (`#3972` Limits).
- Proposed single-sentence addition for the owner (verbatim from `#3972`):
  > "Another available tool that does the same job under the same authority and safeguards is not a workaround or fallback."
- Tension persists until the owner applies that revision: `halt-on-failure.md:8` remains active in `autoMode.soft_deny` and `hearsay://rules/axioms`, `fail-fast.md:8` remains active in `hearsay://rules/axioms`, and `exercise-authority.md:13` remains compiled into `autoMode.allow` and `hearsay://rules/axioms` with its current framework-fault wording.
- Downstream deployment and configuration repositories outside this repository carry parallel auto-mode allowlists and repo rules that must be updated separately in those repositories.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Lightest-first justification and cited basis**: Adds zero hooks, scripts, or mechanical checks (`#3972` limit). Relaxes overly narrow single-tool phrasing in existing rules and instructions, and updates two existing Claude `autoMode.allow` entries (`plugins/crew/manifest/auto-mode.json:10,12`) with zero new classifier slots ([`specs/enforcement/auto-mode-classifier.md`](../enforcement/auto-mode-classifier.md)). Grounded in the owner's 2026-12-25 verbatim ruling after a live verification objection when a worker used `gh` following a GitHub plugin disconnect.
- **Trigger, surface, and scope**:
  - _Trigger_: `trigger: always_on` (`.agents/rules/enforcement-changes.md`), startup files (`AGENTS.md`, `.github/copilot-instructions.md`), manual paste (`SURFACE-INIT.md`), per-tool-call Claude auto-mode classifier (`plugins/crew/manifest/auto-mode.json` compiled into `dist/crew-claude/auto-mode.json`), and lazy skill invocation (`dump`, `new-project`, `phoenix`).
  - _Surface_: Non-axiom files only; zero files under `plugins/crew/rules/`, zero hooks.
  - _Scope_: Framework process (tool selection and failure handling across equivalent tools), never domain workflow substance.
- **Zero free-text or agent-name hooks; zero re-introduced mechanisms; zero prohibited fallback routes**: Confirmed. `.agents/rules/enforcement-changes.md:11` continues to bar encoding fallback scripts, shell workarounds, or silent local or cached fallbacks.

### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; no separate deployment enforcement map exists in this repository, and no deployment-repo coordinator, thread, or owner rules are modified here.
- **Audience**: Contributors and agents working in `academicOps`; Claude Code sessions using `crew`'s `auto-mode.json` drop-in; hosted or web sessions configured from `SURFACE-INIT.md`; and agents invoking `/dump`, `new-project`, or `phoenix` across Claude Code, `agy`, and OpenClaw.
- **Delivery**:
  - `.agents/rules/enforcement-changes.md`: `trigger: always_on` (`read`: lines 1-3), loaded directly in workspace-aware harnesses (`observed`), and linked from [`.agents/CORE.md:6`](../../.agents/CORE.md) (`read`), whose body -- not the body of `enforcement-changes.md` itself -- is injected on `SessionStart` by [`plugins/crew/hooks/handlers.py:722-733,963,1041-1042`](../../plugins/crew/hooks/handlers.py) (`read`); not shipped in `dist/` (`read`: [`build/marketplace.toml`](../../build/marketplace.toml)).
  - `AGENTS.md`: workspace startup file (`read`: [`AGENTS.md:1-14`](../../AGENTS.md), [`specs/agents/startup-core-routing.md:12`](../agents/startup-core-routing.md)), natively ingested by `agy` and OpenClaw (`observed`; `read`: `startup-core-routing.md:12`). `startup-core-routing.md:12` does not establish native Claude Code ingestion of `AGENTS.md` (it documents `@<path>` expansion in `CLAUDE.md`, and no root `CLAUDE.md` or `GEMINI.md` exists in this checkout, `observed`); Claude Code sessions working on this repository therefore rely on `SessionStart`-injected `.agents/CORE.md` (which links to `.agents/rules/enforcement-changes.md:6`), compiled `auto-mode.json`, and invoked skills rather than automatic `AGENTS.md` ingestion.
  - `.github/copilot-instructions.md`: loaded by GitHub Copilot coding agents on this repository (`read`; runtime loading `inferred`).
  - `SURFACE-INIT.md`: manually pasted into non-plugin hosted or web surfaces (`read`: lines 1-3; propagation requires manual refresh, `inferred`).
  - `plugins/crew/manifest/auto-mode.json`: compiled with `plugins/crew/rules/{environment,allow,soft_deny,hard_deny}/*.md` by [`build/clients/claude.py:46-80,124-126`](../../build/clients/claude.py) (`read`) into `dist/crew-claude/auto-mode.json`, active in Claude Code when linked into `managed-settings.d/` after release and install refresh (`read`: [`specs/enforcement/auto-mode-classifier.md:26`](../enforcement/auto-mode-classifier.md); runtime classifier effect `inferred`). Not built for `agy` or OpenClaw (`read`: [`build/clients/agy.py:51-75`](../../build/clients/agy.py), [`build/clients/openclaw.py:29-46`](../../build/clients/openclaw.py)).
  - `plugins/crew/skills/dump/SKILL.md`, `plugins/tools/skills/new-project/instructions/init.md`, `plugins/tools/skills/phoenix/SKILL.md`, `plugins/tools/skills/phoenix/resources/span-store.md`: passed through verbatim to `dist/{crew,tools}-{claude,agy,openclaw}/skills/...` (`read`: [`build/clients/claude.py:15`](../../build/clients/claude.py), [`build/clients/agy.py:14`](../../build/clients/agy.py), [`build/clients/openclaw.py:6`](../../build/clients/openclaw.py), [`build/marketplace.toml:11-22`](../../build/marketplace.toml)); loaded on skill invocation (`inferred`). In polecat bare-container workers (`read`: [`specs/polecat/polecat-system.md:14`](../polecat/polecat-system.md)), `crew`-only plugins (including `dump/SKILL.md` and `crew` `SessionStart` injection) and channel plugins are disabled, while `tools` plugin skills (`new-project`, `phoenix`) ship in the `tools` plugin.
  - **Explicit delivery gap**: Universal axioms (`plugins/crew/rules/soft_deny/halt-on-failure.md`, `none/fail-fast.md`, `allow/exercise-authority.md`) are unedited here, so flattened always-on `rules/*.md` (`read`: [`build/clients/claude.py:130`](../../build/clients/claude.py), [`build/clients/agy.py:74`](../../build/clients/agy.py), [`build/clients/openclaw.py:45`](../../build/clients/openclaw.py)), compiled `autoMode.soft_deny`/`allow`, and `hearsay://rules/axioms` (`read`: [`specs/enforcement/axioms-ownership.md:18`](../enforcement/axioms-ownership.md)) retain pre-ruling axiom wording until the owner revises the axiom files and releases and syncs them.
- **Leakage**:
  - `.agents/rules/enforcement-changes.md`, `AGENTS.md`, `.github/copilot-instructions.md`: **None** outside `academicOps` repo sessions.
  - `SURFACE-INIT.md`: **None** outside hosted surfaces where pasted.
  - `plugins/crew/manifest/auto-mode.json`: Matches the exact Claude Code `crew` auto-mode audience; zero new audience leakage.
  - Skill files (`dump`, `new-project`, `phoenix`): **None** outside sessions invoking those skills.
- **Placement**: In-place edits to each disagreeing file reach each surface's audience with zero duplication and least leakage. Claude Code sessions on this repository receive the rule through `SessionStart`-injected `.agents/CORE.md` linking to `.agents/rules/enforcement-changes.md`, compiled `auto-mode.json`, and invoked skills, while `agy` and OpenClaw also ingest `AGENTS.md` natively. Putting the rule only in `AGENTS.md` or `.agents/rules/enforcement-changes.md` misses `auto-mode.json`, `SURFACE-INIT.md`, and shipped plugin skills; putting it in `plugins/crew/rules/` is the right complement for universal rules and `hearsay://rules/axioms` but is reserved to the owner (`#3972` Limits).

### Post-Step-6 Build Checklist (Execute Only After Step 6 PASS)

- [ ] Apply the non-axiom file edits above with `/craft` (`auto-mode.json:10,12`, `init.md:12,29`, `dump/SKILL.md:14`, `phoenix/SKILL.md:12`, `phoenix/resources/span-store.md:15`, `enforcement-changes.md:11`, `AGENTS.md:9`, `SURFACE-INIT.md:10`, `.github/copilot-instructions.md:67`), leaving `plugins/crew/rules/` untouched.
- [ ] Narrow or close `#3847` to match this ruling.
- [ ] Run `make build`, `make lint`, and `make test`.
- [ ] Flip this record from `status: proposed` to `status: accepted`, update `specs/README.md`, and run Step 10 full independent post-build review before merge.

### Consequences

- Good, because repo rules, startup docs, Claude auto-mode allowlists, and plugin skills align with the owner's 2026-12-25 ruling across the full class of equivalent tools without adding mechanical checks or single-tool carve-outs.
- Good, because legitimate equivalent-tool selection is clearly separated from actual workarounds (custom substitute scripts, guard bypasses, credential swapping, and silent local or cached fallbacks) while preserving broken-tool reporting, repair, and tracking and single-write-path integrity.
- Good, because verification confirms that `#3972`'s `auto-mode.json:18` reverse-fault concern is already resolved by `plugins/crew/rules/soft_deny/data-boundaries.md:10` (since `5f3d8bfa9`), avoiding unnecessary duplicate deny prose.
- Bad, because leaving `plugins/crew/rules/{soft_deny/halt-on-failure,none/fail-fast,allow/exercise-authority}.md` unedited (per `#3972` Limits) leaves a temporary contradiction between clarified non-axiom files and the axiom text enforced by `hearsay://rules/axioms` and compiled `autoMode.soft_deny` until the owner revises the axioms.
- Bad, because equivalent-tool adequacy remains a judgment call without mechanical enforcement, and downstream deployment and configuration repositories plus manually pasted `SURFACE-INIT.md` settings must be refreshed separately.

### What Would Show This Decision Wrong

- An agent using an alternative tool to bypass a guard refusal, hook, test failure, or scope limit.
- An agent switching tools under a different identity or borrowed credential (as in `#3429`), or writing outside a required single write path.
- An agent silently falling back to local files, stale caches, or custom substitute scripts (for example, reading local `.jsonl` logs instead of Phoenix, or writing a custom Python script to stand in for a CLI or MCP tool).
- Broken or disconnected tools or MCP servers going unreported and untracked because agents silently switch tools and drop fault reporting, repair, and tracking.
- Verification checks (`hearsay` claim checker) or Claude Code's auto-mode classifier continuing to object to equivalent-tool completion (such as `gh` after a GitHub MCP disconnect), confirming that the owner's reserved axiom revision is required to close the gap.

## History

- **2026-12-25**: Proposed for `#3972` following the owner's 2026-12-25 tool-choice ruling. Left unbuilt pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-25**: Revised to answer the Step 6 `REVISE` verdict on PR `#3962` (`#issuecomment-8055270414`): restored `fix or track to done` (`fail-fast.md:8`) in proposed edits #8-#10 (and tightened #7), corrected Step 5 delivery for `handlers.py:722-733,963,1041-1042` (injects `.agents/CORE.md`, not `enforcement-changes.md`) and Claude Code `AGENTS.md` ingestion, and incorporated all five non-blocking precision notes (`auto-mode.json:10` protected-branch alignment, force-push allowance, and `data-boundaries.md` label; `"identity"` alignment across #7-#10; `init.md:12,42,46-47` details; `phoenix/resources/span-store.md:15` companion update; `polecat-system.md:14` bare-container boundary; quote ellipses and `exercise-authority.md` `autoMode.allow` note). Remains `status: proposed` and unbuilt pending Step 6 re-review.
