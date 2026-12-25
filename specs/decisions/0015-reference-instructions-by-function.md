---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# Reference Tools, Skills, Agents, and Interfaces by Function Rather Than Name

## Context and Problem Statement

Standing instructions across `academicOps` -- universal axioms, repository rules, agent definitions, skills, workflow seeds, manifests, templates, and agent-instructing specs -- routinely hardcode concrete component names (`Write`/`Edit`, `pkb_delete`, `pkb_locate`, `list_resources`, `gh`, `git`, `bayard`, `/q`, `/reify`, `/dump`, `/madr`, `/craft`, `ops` portal) and retain stale or removed references (such as `agent-mechanic.yml` through `agent-pre-admission-responder.yml`, `premise-check`, `qualitative-review`, the `mem` server, and `the reactor`).

As a class, name-coupled instructions break, misroute agents, or narrow universal guidance to one client whenever a component is renamed, swapped, replaced by an equivalent tool, or absent on a given harness: for example, `Write`/`Edit` do not exist on `agy`, `pkb_locate` is not granted to Ida per [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md), and `hearsay` runs serverless inside `plugins/crew/skills/hearsay/SKILL.md` while still citing `hearsay-<8hex>` check handles as though tied to the `hearsay` server.

On 2026-12-25, the owner directed a modularization standard and full-pass cleanup across the framework repository: standing instructions should reference tools, skills, agents, workflows, commands, servers, plugins, models, or other features by the function they fill rather than by name, upholding modular design, with a recurring scheduled cleanup check workflow and an immediate full pass over this repository (and separately over the user's knowledge base).

How should `academicOps` apply a reference-by-function standard across its standing instructions and universal axioms without losing load-bearing limits, breaking client adapters or classifier recall, or pre-empting [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)?

**Implementation status**: Proposed and **unbuilt**, pending independent Step 6 alignment and axiom review AND Step 7 two-reviewer axiom approval (`specs/FRAMEWORK-CHANGE.md` steps 6-7: two independent reviewers who do not see each other's verdicts, one briefed to argue for leaving the universal axioms unchanged) on PR `#3962`. Zero instruction, rule, or axiom files are modified in this commit.

### Goal, Principles, and Classification

- **Goal**: Apply the reference-by-function standard across every in-scope instruction in `academicOps` so each names the function it needs done rather than the component filling it today, keeping a concrete component name only where one of three keep-exceptions holds and the reason is visible where the name appears:
  1. **Own definition or binding**: the component's own definition, manifest, or adapter that binds functions to concrete components.
  2. **Sole component for a stated reason**: security, single write path, exact leak pattern, external serialization or binary requirement, or another unique capability.
  3. **Subject of the text**: the component's own specification, tests, or changelog.

  Where two or more available components do the job, require none of them. Preserve obligations, limits, and authority exactly; where function-only wording would lose a load-bearing limit, keep the name and state the reason.

- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification (`specs/FRAMEWORK-CHANGE.md` step 2)**: **`axiom`** (heaviest class) -- rewords 11 universal axioms under [`plugins/crew/rules/`](../../plugins/crew/rules/) solely to replace component, tool, and CLI names with functional classes (preserving every obligation, limit, and carve-out), alongside repository rule [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md), Claude auto-mode allowlist [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json), and non-rule instructions across the repository root, `.agents/`, `.github/`, `SURFACE-INIT.md`, `plugins/crew/`, `plugins/ida/`, `plugins/ida-telegram/`, `plugins/tools/`, and agent-instructing `specs/`. Because the owner's 2026-12-25 direction explicitly authorizes this full-pass cleanup across all framework instructions, `specs/FRAMEWORK-CHANGE.md` step 7 authorizes carrying approved changes through steps 8-11 once Step 6 and both independent Step 7 reviewers pass.

### Coordination With ADR 0014 (`#3972`)

This decision preserves a strict boundary with [ADR 0014](0014-equivalent-tools-are-not-workarounds.md):

- **Zero substantive failure-rule or equivalent-tool-policy edits** to [`halt-on-failure.md`](../../plugins/crew/rules/soft_deny/halt-on-failure.md), [`fail-fast.md`](../../plugins/crew/rules/none/fail-fast.md), or [`exercise-authority.md`](../../plugins/crew/rules/allow/exercise-authority.md): ADR 0014's owner-reserved axiom sentence and unsettled PKB CLI fallback edge case (`0014:72`) remain untouched.
- **Left untouched for `#3972`'s own build**: [`AGENTS.md:9`](../../AGENTS.md) and [`.github/copilot-instructions.md:67`](../../.github/copilot-instructions.md).
- **Overlapping files limited strictly to reference-by-function wording** consistent with ADR 0014 while keeping obligations exact: [`plugins/crew/manifest/auto-mode.json:7,10,11,12,13`](../../plugins/crew/manifest/auto-mode.json), [`plugins/tools/skills/new-project/instructions/init.md:12,29`](../../plugins/tools/skills/new-project/instructions/init.md), [`plugins/crew/skills/dump/SKILL.md:14`](../../plugins/crew/skills/dump/SKILL.md), [`plugins/tools/skills/phoenix/SKILL.md:12,14,16`](../../plugins/tools/skills/phoenix/SKILL.md), [`SURFACE-INIT.md:10`](../../SURFACE-INIT.md), and [`.agents/rules/enforcement-changes.md:11`](../../.agents/rules/enforcement-changes.md).

## Considered Options

- **Option 1: Change nothing** -- Leaves client-specific tool names, removed workflow/server/skill references, and hardcoded single-tool instructions active across every client and plugin surface, directly failing the owner's 2026-12-25 modularization direction.
- **Option 2: Rewrite non-axiom instructions only; leave all 26 universal axioms under `plugins/crew/rules/` unchanged** -- Protects compiled `autoMode.soft_deny` shell-token recall and avoids Step 7 axiom churn, but leaves client-specific `Write`/`Edit`, ungranted `pkb_locate`, single-tool `pkb_delete`, ``hearsay `Passed` ``, and `SKILL.md`/`wf-*` hardcoded inside always-on universal axioms shipped to every client and served via `hearsay://rules/axioms`. That defeats the cross-project modularity goal at the highest-leverage layer.
- **Option 3: Full reference-by-function pass across all in-scope non-axiom instructions and the 11 universal axioms naming components, keeping names only under visible keep-exceptions and retaining open-class `(such as ...)` examples only where load-bearing for `autoMode.soft_deny` classifier recall (proposed choice)** -- Aligns every instruction tier to one modular standard, closes single-flag/single-tool literalism, removes stale/ungranted names, keeps all obligations and load-bearing classifier tokens intact, and adds zero mechanical machinery. Accepted cost: triggers Step 7 two-reviewer axiom approval and adds 5 words (+139 characters) across the 11 edited axiom spans due to plain-English functional phrasing plus retained illustrative classifier tokens.
- **Option 4: Add a mechanical linter or hook rejecting component names in instruction files** -- Rejected under [`judgment-non-delegable.md`](../../plugins/crew/rules/environment/judgment-non-delegable.md), [`no-over-engineering.md`](../../plugins/crew/rules/environment/no-over-engineering.md), `Agents judge; mechanisms deliver` (`specs/VISION.md`), and [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md): deciding whether a concrete name satisfies a keep-exception is semantic judgment, not regex matching, and a recurring review workflow handles drift without brittle hooks.

## Decision Outcome

Proposed option: **Option 3: Full reference-by-function pass across all in-scope non-axiom instructions and the 11 universal axioms naming components, keeping names only under visible keep-exceptions and retaining open-class `(such as ...)` examples only where load-bearing for `autoMode.soft_deny` classifier recall** (unbuilt pending Step 6 and both independent Step 7 reviews).

### Exact Proposed Universal Axiom Rewordings (All 11 Files)

Each file below was read in full directly against the current branch (`df6235c84`). Across the 11 edited axiom spans, the change totals **+5 words** (201 -> 206) and **+139 characters** (1,377 -> 1,516) -- near-neutral on word count because plain-English functional terms (`knowledge base`, `version-control`, `skill or workflow instructions`) replace compact acronyms and illustrative `(such as ...)` shell tokens stay where load-bearing for `autoMode.soft_deny` recall. Every edit states a general rule true for every agent in every project and preserves every obligation, carve-out, and limit verbatim.

1. **[`plugins/crew/rules/environment/durable-capture.md:8`](../../plugins/crew/rules/environment/durable-capture.md)** (+3 words, +40 chars)
   - Current: `(such as the PKB via MCP or designated repository files)`
   - Proposed: `(such as the knowledge base through its authoritative interface, or designated repository files)`
2. **[`plugins/crew/rules/environment/explanations-not-reasons.md:8`](../../plugins/crew/rules/environment/explanations-not-reasons.md)** (0 words, +3 chars)
   - Current: ``a hearsay `Passed` verdict``
   - Proposed: `a passing claim-check verdict`
3. **[`plugins/crew/rules/environment/full-observability.md:8`](../../plugins/crew/rules/environment/full-observability.md)** (0 words, +23 chars)
   - Current: `(git commits, PKB notes, or other durable stores)`
   - Proposed: `(version-control commits, knowledge-base notes, or other durable stores)`
4. **[`plugins/crew/rules/environment/glossaries.md:8`](../../plugins/crew/rules/environment/glossaries.md)** (0 words, +11 chars)
   - Current: `Check active workspace and PKB glossaries`
   - Proposed: `Check active workspace and knowledge-base glossaries`
5. **[`plugins/crew/rules/environment/judgment-non-delegable.md:8`](../../plugins/crew/rules/environment/judgment-non-delegable.md)** (+1 word, +9 chars)
   - Current: ``(`Write`/`Edit` of mechanical prose checkers, compliance classifiers, or Argdown syntax enforcers is prohibited;``
   - Proposed: `(writing or editing mechanical prose checkers, compliance classifiers, or argument-markup syntax enforcers is prohibited;`
   - Keep: `deterministic JSON/YAML/TOML/frontmatter parsing` stays under Exception 2 (external serialization standards with determinism as the visible reason).
6. **[`plugins/crew/rules/environment/mcp-instructions.md:8`](../../plugins/crew/rules/environment/mcp-instructions.md)** (-2 words, -24 chars)
   - Current: ``read that server's `instructions.md` if present; otherwise call `list_resources` for that server once``
   - Proposed: `read that server's instructions if present; otherwise list its resources once`
   - Keep: `MCP` stays under Exception 3 (the MCP handshake protocol is the subject of the rule).
7. **[`plugins/crew/rules/environment/no-over-engineering.md:8`](../../plugins/crew/rules/environment/no-over-engineering.md)** (+4 words, +20 chars)
   - Current: ``equipped with instructions (`SKILL.md`, `wf-*`) and tools``
   - Proposed: `equipped with instructions (such as skill or workflow instructions) and tools`
8. **[`plugins/crew/rules/hard_deny/evidence-immutable.md:8`](../../plugins/crew/rules/hard_deny/evidence-immutable.md)** (+1 word, +33 chars)
   - Current: ``(via `Write`, `Edit`, `mv`, `rm`, `sed -i`, redirection, or in-place scripts)``
   - Proposed: `(through any file-writing or editing tool, move/delete/in-place-edit command, redirection, or in-place script)`
   - Keep: `tests/` and `scratch/` stay under Exception 2 (load-bearing fixture path boundary).
9. **[`plugins/crew/rules/soft_deny/costly-ops-approval.md:8`](../../plugins/crew/rules/soft_deny/costly-ops-approval.md)** (-1 word, -15 chars)
   - Current: ``or bulk permanent deletions (`pkb_delete`) of pre-existing knowledge-base records``
   - Proposed: `or bulk permanent deletions of pre-existing knowledge-base records`
10. **[`plugins/crew/rules/soft_deny/halt-on-failure.md:8`](../../plugins/crew/rules/soft_deny/halt-on-failure.md)** (+7 words, +40 chars)
    - Current: ``MCP server, or validation fails. Fail loud on an unreachable PKB -- never silently fall back (e.g. to local files, CLI fallbacks, or cached assumptions). Never mask errors, swallow failures (`|| true`, `2>/dev/null` on checks), bypass locks, or use `--no-verify`, `--force`, `--override`, or `--skip` past a failing hook``
    - Proposed: ``server, or validation fails. Fail loud on an unreachable knowledge base -- never silently fall back (e.g. to local files, CLI fallbacks, or cached assumptions). Never mask errors, swallow failures (such as `|| true` or `2>/dev/null` on checks), bypass locks, or use bypass flags (such as `--no-verify`, `--force`, `--override`, or `--skip`) past a failing hook``
    - Rationale: preserves `CLI fallbacks` verbatim (ADR 0014:72 unsettled edge case) and turns closed token lists into open-class wording while keeping illustrative shell tokens for `autoMode.soft_deny` classifier recall.
11. **[`plugins/crew/rules/soft_deny/no-random-search.md:2,8`](../../plugins/crew/rules/soft_deny/no-random-search.md)** (line 2: 0 words, +7 chars; line 8: -8 words, -8 chars)
    - Line 2 current: `with broad find or grep sweeps`
    - Line 2 proposed: `with broad search or directory sweeps`
    - Line 8 current: ``including `find /`, broad `find` or `grep -r` scans from `/` or `$HOME`, or chained exploratory shell guesses (such as `cd $HOME; ls; find / ...; ls ...`). Use the official route instead: PKB search or `pkb_locate`, documented script paths, workspace-scoped lookup, or dispatch tools. Carve-out: bounded searches inside the active repository or working directory (`git grep`, `rg`, `find .`) for known project files or symbols.``
    - Line 8 proposed: ``including broad file-location or recursive content scans from `/` or `$HOME` (such as `find /` or `grep -r`), or chained exploratory directory-listing and search commands. Use the official route instead: knowledge-base search or lookup, documented script paths, workspace-scoped lookup, or dispatch tools. Carve-out: bounded searches inside the active repository or working directory for known project files or symbols.``
    - Rationale: keeps illustrative root-scan shell tokens for `autoMode.soft_deny` recall, generalizes both the prohibition and the carve-out, and drops ungranted `pkb_locate` ([ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).

**Unchanged universal axioms (15 of 26)**: `allow/exercise-authority.md`, `none/{closure,do-one-thing,fail-fast}.md`, `soft_deny/data-boundaries.md` (`data-boundaries.md:10` keeps literal `Task-Id:`/`Session-Id:` trailers under Exception 2 as exact leak patterns), and the 10 remaining `environment/` files (`categorical-imperative.md`, `cite-sources.md`, `delay-decisions.md`, `excellence.md`, `honest-epistemics.md`, `human-readability-first.md`, `proportionate.md`, `reasons.md`, `single-source-of-truth.md`, `standard-you-walk-by.md`) require zero edits.

### Non-Axiom Proposed Build Scope (Shards 1, 3, 4, 5, 6, 7)

All non-axiom target files not read directly in this pre-build drafting commit must be read in full immediately before editing during Step 8. Line numbers below marked `(read)` were verified directly in this session; remaining shard summaries carry the planned audit inventory for Step 8 execution.

- **Shard 1 -- repository instructions, `.agents/`, `.github/`, `SURFACE-INIT.md`, `plugins/crew/CORE.md`, `plugins/crew/manifest/auto-mode.json`**:
  - Rewrite `PKB`, single-tool, named-agent, and stale references across these files, including: removing stale `agent-mechanic.yml` through `agent-pre-admission-responder.yml` in [`.github/workflows/claude.yml:105-107`](../../.github/workflows/claude.yml) `(read)`, replacing stale `pkb --version` in [`.github/ISSUE_TEMPLATE/bug_report.yml:49`](../../.github/ISSUE_TEMPLATE/bug_report.yml) `(read)`, updating the stale plugin list in [`.github/copilot-instructions.md:42`](../../.github/copilot-instructions.md) `(read)`, aligning [`SURFACE-INIT.md:18`](../../SURFACE-INIT.md) `(read)` handback format with [`plugins/crew/CORE.md:3`](../../plugins/crew/CORE.md) `(read)` (any format rather than requiring plain Argdown), generalizing [`plugins/crew/manifest/auto-mode.json:7,10,11,12,13`](../../plugins/crew/manifest/auto-mode.json) `(read)`, and replacing `canonical MCP server` with `canonical tool or server` in [`.agents/rules/enforcement-changes.md:11`](../../.agents/rules/enforcement-changes.md) `(read)` without pre-empting ADR 0014's substantive equivalent-tool rule.
  - Keep under Exception 1: [`plugins/crew/hooks/handlers.py:645`](../../plugins/crew/hooks/handlers.py) `(read)` XML tag (asserted by tests), `cope_hooks_disabled/` / `COPE_USER_RULES_DIR` (referenced in `tests/policy.toml`), and [`.agents/CORE.md:7`](../../.agents/CORE.md) `(read)` `$POLECAT_BASE`. Keep CI toolchain references in `.github/copilot-instructions.md` under Exceptions 2/3. Leave `AGENTS.md:9` and `.github/copilot-instructions.md:67` untouched for ADR 0014 (`#3972`).
- **Shard 3 -- agent definitions, `plugins/ida/`, `plugins/ida-telegram/`, `plugins/telegram-group-channel/`**:
  - Rewrite cross-agent, cross-skill, portal, and tool references in `bayard.md`, `james.md`, `pauli.md`, `ida/manifest/plugin.json`, `ida-telegram/instructions/instructions.md`, `ida-telegram/skills/menu-proposal/SKILL.md` (including the non-existent `qualitative-review` example at line 27 `(read)`), and `ida-telegram/skills/telegram/SKILL.md`.
  - Keep component-own definitions and adapters (`headless-bare.agy.md`, `worker.claude.md`, `ida.agy.yaml`, `telegram-ida.md`, `ida-telegram` references and manifests), adding visible Exception 1/2 reasons where names stay: [`plugins/ida/agents/ida.md:41,45,54,64-68`](../../plugins/ida/agents/ida.md) `(read)` (own accommodations skill `ida:rewrite`, sole granted claim checker `verify_claims`, and twin role-routing table `crew:pauli`/`crew:james`/`crew:bayard` -- also preserving [`build/clients/agy.py:40,269`](../../build/clients/agy.py) `(read)` prefix-stripping and [`tests/test_build.py:1912-1924`](../../tests/test_build.py) `(read)`), [`plugins/ida/skills/rewrite/SKILL.md:62`](../../plugins/ida/skills/rewrite/SKILL.md) `(read)` (`prose_style_guide`), [`plugins/ida-telegram/instructions/instructions.md:3`](../../plugins/ida-telegram/instructions/instructions.md) `(read)` (`telegram-ida`), [`plugins/ida-telegram/src/mcp/tools.ts:789`](../../plugins/ida-telegram/src/mcp/tools.ts) `(read)` (`HEARSAY_URL`), and [`plugins/crew/agents/pauli.md:13`](../../plugins/crew/agents/pauli.md) `(read)` (`pkb://guides/capture`).
- **Shard 4 -- `plugins/crew/` skills and workflow seeds**:
  - Rewrite cross-skill, tool, agent, and stale references across 12 skill/reference files and 8 workflow seeds, including: removing `james` beside `or a fresh reviewer` in [`plugins/crew/skills/q/SKILL.md:30`](../../plugins/crew/skills/q/SKILL.md) `(read)`, replacing undocumented `the reactor` in [`plugins/crew/skills/library/workflows/wf-dispatch.md:14`](../../plugins/crew/skills/library/workflows/wf-dispatch.md) `(read)`, replacing brittle `Exception 1/3/4` numbering in [`plugins/crew/skills/library/workflows/wf-research-output.md`](../../plugins/crew/skills/library/workflows/wf-research-output.md) `(read)`, replacing the `ssh`/`scp`/`docker`/`kubectl` list in [`plugins/crew/skills/pull/SKILL.md:19`](../../plugins/crew/skills/pull/SKILL.md) `(read)`, removing the `hearsay-` server prefix from `hearsay-<8hex>` check-handle examples in serverless [`plugins/crew/skills/hearsay/SKILL.md:27,52`](../../plugins/crew/skills/hearsay/SKILL.md) `(read)`, removing the `crew CORE.md` cross-plugin reference in [`plugins/crew/skills/argdown-toulmin/SKILL.md:42`](../../plugins/crew/skills/argdown-toulmin/SKILL.md) `(read)`, and replacing `/phoenix` in [`plugins/crew/skills/library/workflows/wf-research.md:11`](../../plugins/crew/skills/library/workflows/wf-research.md) `(read)`.
  - Add visible Exception 1/2 reasons for sole-owner `bayard` in `library`, `reify`, `pull`, and `q`; canonical MCP server guides (`pkb://...`, `polecat://...`); tracker-split native edge APIs (`needs`/`addBlockedBy`/`addSubIssue`); and `wf-dispatch`'s adapter role.
- **Shards 5 and 6 -- `plugins/tools/skills/**`**:
  - Rewrite `PKB`, `gh`, `git`, `uv`, `pdftotext`, `grep`, `duckdb`, and `dbt`/`streamlit` cross-references across `analyst`, `argument-map` (`argdown-toulmin`/`@argdown/cli`), `craft` (`PKB`/`Obsidian`/`polecat`), `dbt` (`DuckDB`/`Quarto`/`uv`), `deep-research` (`Gemini`/`ChatGPT Pro`/`Perplexity`/stale `mem` server), `diagram` (`PKB`), `new-project` (`PKB`/`gh`/`git`/`.claude/settings.json`/`uv`, aligned with ADR 0014 on `init.md:12,29` `(read)`), `pdf` (`pandoc`/`weasyprint`/`uv` description and command), `peer-review` (`pdftotext`/`grep`/`uv`/`PKB`), and `phoenix` (`tmux`/`ops`/`portal_codemode_*`/`PKB`, aligning [`phoenix/SKILL.md:12`](../../plugins/tools/skills/phoenix/SKILL.md) `(read)` and [`phoenix/resources/span-store.md:15`](../../plugins/tools/skills/phoenix/resources/span-store.md) `(read)` to an authorized Phoenix interface rather than MCP-only while retaining the local `.jsonl` integrity ban).
  - Add visible Exception 2 reasons where single tools stay (`pkb-excalidraw`, `pandoc`/`weasyprint` binary requirement in [`plugins/tools/skills/pdf/SKILL.md:52`](../../plugins/tools/skills/pdf/SKILL.md) `(read)`, `rclone`/`gdrive` in `deep-research`). Sync `pyproject.toml` `tool.refcheck.allow` entries if any rewritten skill drops an allowed path.
- **Shard 7 -- agent-instructing `specs/`**:
  - Rewrite cross-component, skill, tool, and stale references in `FRAMEWORK-CHANGE.md`, `README.md`, `VISION.md`, `agents/agy-headless.md`, `agents/mcp-server-instructions.md`, [`enforcement/evidence-contract.md`](../../specs/enforcement/evidence-contract.md) (fixing the `:19` vs `:29` contradiction `(read)` and adding a visible Exception 2 reason for `telegram-ida` at `:20` `(read)`), `enforcement/task-contract.md`, `meta/doc-taxonomy.md`, [`observability/observability.md:17`](../../specs/observability/observability.md) `(read)` (replacing the retired `premise-check` span reference with generic verdict spans), and [`polecat/spec-partial-work-tight-loop-delivery.md:8,12`](../../specs/polecat/spec-partial-work-tight-loop-delivery.md) `(read)`. Leave component-own specs untouched under Exception 3.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Lightest-first justification and cited basis**: Wording modularization only. Adds zero hooks, zero scripts, zero mechanical checkers, zero new `autoMode` slots, zero re-introduced mechanisms, and zero fallback routes. Driven by the owner's 2026-12-25 modularization direction and observed cross-client/stale-name defects (`Write`/`Edit` absent on `agy`; `pkb_locate` ungranted to Ida per ADR 0012; retired or mismatched references remaining in live instructions -- `premise-check`, `qualitative-review`, `agent-mechanic.yml` through `agent-pre-admission-responder.yml`, and server-prefixed `hearsay-<8hex>` examples in the serverless `hearsay` skill).
- **Trigger, surface, and scope**:
  - _Trigger_: `trigger: always_on` for the 11 axioms under `plugins/crew/rules/` and [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md); per-tool-call Claude auto-mode classifier for [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json) compiled into `dist/crew-claude/auto-mode.json`.
  - _Surface_: Universal axiom markdown, one repository rule, one Claude auto-mode manifest, and non-rule instruction/skill/workflow/spec files. Zero hooks or executable enforcement code.
  - _Scope_: Framework process and modular instruction hygiene (referencing capabilities by function rather than concrete component), never domain workflow substance.
- **Zero free-text or agent-name hooks; zero re-introduced mechanisms; zero prohibited fallback routes**: Confirmed.

### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and no deployment-repo coordinator, thread, or owner rules are modified here.
- **Audience**: All sessions loading `academicOps` plugins (Claude Code, `agy`, OpenClaw), `hearsay://rules/axioms` consumers, contributors and agents working in `academicOps`, hosted surfaces configured from `SURFACE-INIT.md`, and GitHub Copilot agents on this repository.
- **Delivery** (each path marked `observed`, `read`, or `inferred`):
  - **Universal axioms (`plugins/crew/rules/{environment,hard_deny,soft_deny}/*.md`)**: Canonical single source ([`specs/enforcement/axioms-ownership.md:15-18`](../enforcement/axioms-ownership.md), `read`). Flattened into each client's always-on `rules/*.md` channel by [`build/clients/claude.py:130`](../../build/clients/claude.py) (`read`), [`build/clients/agy.py:74`](../../build/clients/agy.py) (`read`), and [`build/clients/openclaw.py:45`](../../build/clients/openclaw.py) (`read`); compiled with [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json) into `dist/crew-claude/auto-mode.json` by [`build/clients/claude.py:46-80,124-126`](../../build/clients/claude.py) (`read`; not built for `agy` or OpenClaw per [`build/clients/agy.py:51-75`](../../build/clients/agy.py) and [`build/clients/openclaw.py:29-46`](../../build/clients/openclaw.py), `read`); and synced one-way at container build time into `hearsay://rules/axioms` (`read`: `axioms-ownership.md:18`). Note: `plugins/crew/rules/none/do-one-thing.md` is unchanged, so [`build/clients/claude.py:128-130,139-193`](../../build/clients/claude.py) (`read`) receiver-check injection is unaffected. Runtime classifier recall after rewording is **inferred** and requires post-build validation.
  - **Agent definitions (`plugins/*/agents/*.md`)**: Resolved and carried through by [`build/clients/claude.py:129,139-193`](../../build/clients/claude.py) (`read`), [`build/clients/agy.py:40,239,269,323-327`](../../build/clients/agy.py) (`read`, stripping `ida:`/`crew:` prefixes and prepending `# Agent System Instructions`), and [`build/clients/openclaw.py:44,54-107`](../../build/clients/openclaw.py) (`read`). Runtime routing behaviour is **inferred**.
  - **Plugin skills, workflows, and manifests**: Listed in [`build/marketplace.toml:11-43`](../../build/marketplace.toml) (`read`: `crew`, `tools`, and `ida` across clients; `ida-telegram` and `telegram-group-channel` Claude-only) and passed through verbatim (`read`: [`build/clients/claude.py:15`](../../build/clients/claude.py), [`build/clients/agy.py:14`](../../build/clients/agy.py), [`build/clients/openclaw.py:6`](../../build/clients/openclaw.py)); loaded on invocation (`inferred`). Bare polecat containers disable `crew`-only and channel plugins while retaining `tools` ([`specs/polecat/polecat-system.md:14`](../polecat/polecat-system.md), `read`).
  - **Workspace and `SessionStart` files**: `.agents/rules/enforcement-changes.md` (`trigger: always_on`, `read`), `.agents/CORE.md` (injected on `SessionStart` by [`plugins/crew/hooks/handlers.py:722-733,1041-1042`](../../plugins/crew/hooks/handlers.py), `read`), and `plugins/crew/CORE.md` (injected conditionally on interactive Ida / `crew`-role sessions by [`plugins/crew/hooks/handlers.py:963-977`](../../plugins/crew/hooks/handlers.py), `read`; [`specs/agents/startup-core-routing.md:22`](../agents/startup-core-routing.md), `read`). `AGENTS.md` is ingested natively by `agy` and OpenClaw (`read`: `startup-core-routing.md:12`), `.github/copilot-instructions.md` loads in GitHub Copilot (`read`; runtime loading `inferred`), and `SURFACE-INIT.md` requires manual paste refresh (`read`; propagation `inferred`).
- **Leakage**: **None** new -- zero files are moved between audiences, and every in-place edit reaches only the surface already consuming that file.
- **Placement**: In-place edits to each canonical source file reach the whole audience with zero duplication and least leakage. Leaving `plugins/crew/rules/` unedited (Option 2) fails to reach universal always-on rules and `hearsay://rules/axioms`; adding a separate style rule misses existing hardcoded names and duplicates guidance.
- **Step 9 enforcement map update**: N/A (no delivery path, leakage boundary, or mechanism changes).

### Post-Step-6/7 Build Checklist (Execute Only After Step 6 and Both Step 7 Reviews PASS)

- [ ] Apply the exact 11 universal axiom rewordings above under `plugins/crew/rules/{environment,hard_deny,soft_deny}/` (keeping the other 15 axioms untouched).
- [ ] Read every target file in Shards 1, 3, 4, 5, 6, and 7 in full immediately before editing, and apply the reference-by-function edits with visible keep-exception reasons (leaving `AGENTS.md:9` and `.github/copilot-instructions.md:67` untouched for ADR 0014 / `#3972`).
- [ ] Verify `pyproject.toml` `tool.refcheck.allow` entries stay synchronized if any rewritten skill drops an allowed path.
- [ ] Run `make build`, `make lint`, `make test`, `uv run python scripts/no_em_dashes.py`, and `uv run python scripts/check_refs.py`.
- [ ] Flip this record from `status: proposed` to `status: accepted`, update [`specs/README.md`](../README.md), and run Step 10 full independent post-build review before merge.

### Consequences

- Good, because universal axioms, rules, agents, skills, workflow seeds, manifests, and specs uphold one modular standard across clients, eliminating non-portable names (`Write`/`Edit` on `agy`), ungranted tool names (`pkb_locate`), and retired references (`agent-mechanic.yml`..`agent-pre-admission-responder.yml`, `premise-check`, `qualitative-review`, `mem`, `the reactor`, `hearsay-<8hex>`).
- Good, because keep-exceptions make every surviving concrete name visibly justified (definition/binding, sole component with reason, or subject of the text) without adding hooks, scripts, or mechanical checkers.
- Good, because coordination with ADR 0014 avoids double-editing `AGENTS.md:9` and `.github/copilot-instructions.md:67` and leaves ADR 0014's reserved axiom sentence and PKB CLI fallback edge case untouched.
- Bad, because the 11 universal axiom edits add +5 words (+139 characters) net across edited spans, trading a small length increase for plain-English generality plus retained shell tokens (`|| true`, `2>/dev/null`, `--no-verify`, `--force`, `--override`, `--skip`, `find /`, `grep -r`) for `autoMode.soft_deny` recall.
- Bad, because replacing concrete tool names in axioms and skills carries a non-zero risk of weaker classifier recall or less concrete model grounding until validated across Claude Code, `agy`, OpenClaw, and `hearsay://rules/axioms`.

### What Would Show This Decision Wrong

- Claude Code's `autoMode.soft_deny` classifier missing bulk deletions, root filesystem sweeps, or bypass-flag evasions after the axiom rewordings generalize the prose.
- An agent on Claude Code, `agy`, or OpenClaw misrouting a task, omitting a load-bearing security or single-write-path limit, or invoking an unauthorized tool because a concrete name was removed without keeping a visible exception reason.
- Build or test regressions from broken prefix-stripping (`build/clients/agy.py:40,269`), mismatched `handlers.py:645` XML tags, missing `pyproject.toml` refcheck allowlist updates, or stale references reintroduced by later edits.

## History

- **2026-12-25**: Proposed as the pre-build decision record for the owner-directed full-pass reference-by-function cleanup across `academicOps` (`#3962`). Left unbuilt pending Step 6 independent alignment and axiom review and Step 7 two-reviewer axiom approval (`specs/FRAMEWORK-CHANGE.md`).
