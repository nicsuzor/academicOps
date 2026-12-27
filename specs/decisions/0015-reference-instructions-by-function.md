---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Reference Instructions by Function and Tell Agents What to Do

## Context and Problem Statement

Standing instructions across `academicOps` -- agent definitions, skills, workflow seeds, manifests, templates, repository docs, and agent-instructing specs -- routinely accumulated two defects:

1. **Concrete component coupling**: Hardcoding component names (`Write`/`Edit`, `pkb_delete`, `pkb_locate`, `gh`, `git`, `bayard`, `/q`, `/reify`, `/dump`, `/madr`, `/craft`, deployment-specific portal names) and keeping stale or removed references (such as retired workflow filenames, `premise-check`, `qualitative-review`, the `mem` server, and `the reactor`). Name-coupled instructions break, misroute agents, or narrow guidance to one client whenever a component is renamed, swapped, replaced by an equivalent tool, or absent on a harness (for example, `Write`/`Edit` do not exist on `agy`, and `pkb_locate` is not granted to Ida per [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).
2. **Speculative prohibitions**: Accumulating defensive "never / do not / run no" restrictions across agents "just in case" an agent misbehaves, or restating one component's assigned job as exclusions on every other agent, rather than relying on clear positive instructions and permissions.

On 2026-12-25, the owner first directed a modularization standard and cleanup pass: `"create a workflow for a scheduled cleanup check of all instructions that reference tools or skills or other featuers by name and make sure we only ever reference by function, upholding a modular design"`. The initial PR `#3962` build applied that standard under three keep-exceptions, including a catch-all "sole component for a stated reason" exception.

Later on 2026-12-25 (paraphrased from the owner's conformance rulings), the owner sharpened the standard across all non-axiom instructions while keeping universal axioms untouched:

- Instructions tell agents what to do, starting from the default assumption that an agent does what it is told; permissions are a better boundary than lists of restrictions, and defensive "just in case" prohibitions do not belong in framework instructions.
- Every prohibition requires explicit justification unless removed; a clarifying limit inside a positive direction (such as specifying explicit options when directing an action) is not a prohibition.
- Assigning a job to one agent or component describes who performs that job and gives no license to add exclusions on every other agent.
- Cross-plugin references and MCP server references are rewritten by function unless a written case justifies keeping the concrete name -- dropping the earlier blanket "sole component for a stated reason" exception.
- Universal axioms under `plugins/crew/rules/` stay untouched.

How should `academicOps` codify and apply this unified instruction-conformance standard across non-axiom instructions without losing genuine load-bearing obligations, breaking client adapters or Claude auto-mode classifier recall, touching owner-reserved universal axioms, or pre-empting [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)?

**Implementation status**: **Accepted** and amended in place on 2026-12-25. The initial PR `#3962` Option 2 reference-by-function pass (71 non-axiom files plus `pyproject.toml` refcheck allowlist sync and 8 workflow-store records) passed Step 6 re-review (`#issuecomment-8056641448`) and Step 10 full independent post-build review on `4d2d16587` (`#pullrequestreview-6504559675`). The same-day conformance-pass amendment (dropping the "sole component for a stated reason" exception, adding the prohibition and cross-plugin/MCP written-case standard, and auditing every listed prohibition, limit, and cross-reference across `feat/v2-conformance`) is integrated on `feat/v2-conformance` and awaits independent review before merge.

### Governing Standard

- **Tell agents what to do (prohibitions vs directions)**:
  - Assume the agent does what it is told. Remove prohibitions unless certainly needed; speculative "an agent could do X" reasoning never justifies keeping one.
  - Any kept prohibition carries a written case stating:
    1. **what it prevents**,
    2. **why it is certainly needed**, and
    3. **why a permission cannot enforce that**.
  - Clarifying limits embedded inside positive directions stay where they aid clarity and are not removed merely for stating a boundary.
  - Naming which component performs a job never authorizes adding exclusions on other components.
- **Reference by function**:
  - Refer to tools, skills, agents, workflows, commands, servers, plugins, models, and other features by the function they fill (for example, "the task tracker", "the trace store", "a review of the diff"). Any available component filling that function may do the job.
  - Concrete component names stay structurally only where the text is:
    1. **Own definition, manifest, or binding adapter**: the component's own definition, manifest, or adapter binding functions to concrete components (including Claude's auto-mode classifier adapter `plugins/crew/manifest/auto-mode.json`, which binds permission rules to observable tool names).
    2. **Subject of the text**: the component's own specification, tests, or changelog.
  - **Dropped catch-all exception**: the earlier "sole component for a stated reason" keep-exception is retired.
  - **Cross-plugin and MCP server references**: rewrite by function unless a written case justifies keeping the concrete name on the merits (for example, an exact wire, API, or executable SQL contract, or a hard runtime binary dependency such as `pandoc`/`weasyprint` in `plugins/tools/skills/pdf/SKILL.md:50` where removing the name breaks invocation or troubleshooting).
  - **Non-existent components**: rewrite to the underlying function where one exists, or report the defect where no function can be identified.
- **Exact preservation**: Every rewrite carries the original obligation, limit, and authority over unchanged.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification (`specs/FRAMEWORK-CHANGE.md` step 2)**: **`rule`** (heaviest class applicable) -- governs non-axiom instruction surfaces including [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json) (compiled into Claude Code's auto-mode classifier). **Zero edits are made under `plugins/crew/rules/`** or `.agents/rules/enforcement-changes.md`, so Step 7 two-reviewer axiom approval is not triggered.

### Coordination With ADR 0014 and Universal Axioms

- [ADR 0014](0014-equivalent-tools-are-not-workarounds.md) (`#3972`, accepted and built at `6c7f07e3c`) governs equivalent tools, keeping prohibitions on silent local/cached fallbacks, guard bypasses, credential swaps, and substitute scripts intact (including `plugins/tools/skills/phoenix/SKILL.md:12`, `plugins/tools/skills/phoenix/resources/span-store.md:15`, `.agents/rules/enforcement-changes.md:11`, `AGENTS.md:9`, `.github/copilot-instructions.md:67`, `SURFACE-INIT.md:10`, `plugins/crew/skills/dump/SKILL.md:14`, `plugins/tools/skills/new-project/instructions/init.md:12,29`, and `plugins/crew/manifest/auto-mode.json:10,12`).
- All **26 universal axioms** under [`plugins/crew/rules/`](../../plugins/crew/rules/) remain **unchanged** under the owner's standing reservation. Concrete names remaining in axioms (and therefore in flattened `rules/*.md` and `hearsay://rules/axioms`) stay until the owner directs otherwise.
- Note on `hearsay`: `hearsay` is a live MCP claim-checking server ([`evidence-contract.md:25-32`](../enforcement/evidence-contract.md)); only the standalone skill [`plugins/crew/skills/hearsay/SKILL.md`](../../plugins/crew/skills/hearsay/SKILL.md) runs serverless.
- Note on [ADR 0017](0017-two-ida-receipt-checking-chain.md): rewriting session-topology references by function preserves ADR 0017's locked-goal, receipt-checking, and peer-crew routing obligations without adding exclusions on other agents.

## Considered Options

- **Option 1: Change nothing (retain the initial 3-exception Option 2 rule)** -- Keeps the blanket "sole component for a stated reason" catch-all exception and leaves speculative prohibitions unreviewed across non-axiom instructions. Contradicts the owner's 2026-12-25 conformance rulings.
- **Option 2: Supersede ADR 0015 with a new ADR number** -- Splits one topic ("how non-axiom instructions reference components and state rules") across two ADRs, inviting drift and stale cross-links from ADRs `0016` and `0017`.
- **Option 3: Amend ADR 0015 in place to drop the "stated reason" exception, require written cases for prohibitions and cross-plugin/MCP names, and keep universal axioms untouched (chosen)** -- Matches the repository's current-state ADR convention (used in ADRs `0009`, `0011`, `0012`, `0016`, and `0017`), preserves a single canonical source, honors the owner's axiom reservation and ADR 0014 boundary, and moves the earlier 3-exception wording to `## History`.
- **Option 4: Also edit universal axioms under `plugins/crew/rules/`** -- Rejected: explicitly excluded by the owner's 2026-12-25 rulings and risks classifier recall regressions against Claude Code's denial budget ([`specs/enforcement/auto-mode-classifier.md`](../enforcement/auto-mode-classifier.md)).
- **Option 5: Enforce naming or prohibition bans with a mechanical linter or hook** -- Rejected under `judgment-non-delegable.md`, `no-over-engineering.md`, `Agents judge; mechanisms deliver`, and `.agents/rules/enforcement-changes.md`: deciding whether a line is a clarifying limit vs a prohibition, or whether a written case justifies a concrete name, requires semantic judgment, not regex matching.

## Decision Outcome

Chosen option: **Option 3: Amend ADR 0015 in place to drop the "stated reason" exception, require written cases for prohibitions and cross-plugin/MCP names, and keep universal axioms untouched.**

Every in-scope non-axiom instruction, skill, agent definition, workflow seed, template, and agent-instructing spec in `academicOps` is evaluated item by item and classified as removed, rewritten as a positive instruction, rewritten by function, kept as a clarifying limit inside a direction, kept as its own definition/binding or subject text, or kept with a full written case (three-part case for prohibitions; concrete-necessity case for cross-plugin/MCP names). The earlier PR `#3962` `plugins/crew/manifest/auto-mode.json` edits (lines 7, 11, and 13, alongside ADR 0014's lines 10 and 12) remain active under structural ground 1 (binding adapter for Claude Code's auto-mode classifier).

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Lightest-first justification and cited basis**: Instruction- and spec-level conformance only. Adds zero hooks, zero scripts, zero mechanical checkers, zero new `autoMode` slots, zero re-introduced mechanisms, and zero fallback routes. Touches zero files under `plugins/crew/rules/` and leaves `.agents/rules/enforcement-changes.md` unchanged. Grounded in the owner's 2026-12-25 rulings and observed failure classes (non-portable client tool names, retired server/workflow references, and speculative "just in case" prohibitions).
- **Trigger, surface, and scope**:
  - _Trigger_: per-tool-call Claude auto-mode classifier for `plugins/crew/manifest/auto-mode.json`, compiled into `dist/crew-claude/auto-mode.json`.
  - _Surface_: one Claude auto-mode manifest plus non-rule instructions, agent definitions, skills, workflow seeds, templates, and specs. Zero universal axioms, zero repository rules, zero hooks, and zero executable enforcement code.
  - _Scope_: framework process and modular instruction conformance, never domain workflow substance.
- **Zero free-text or agent-name hooks; zero re-introduced mechanisms; zero prohibited fallback routes**: Confirmed.

### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md`, Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map.
- **Audience**: All sessions loading `academicOps` plugins (Claude Code, `agy`, OpenClaw), workflow-store consumers, contributors and agents working in `academicOps`, hosted surfaces configured from `SURFACE-INIT.md`, and GitHub Copilot agents on this repository.
- **Delivery**:
  - **Universal axioms (`plugins/crew/rules/**`)**: Unchanged. Flattened `rules/*.md`, compiled `autoMode.hard_deny` / `autoMode.soft_deny`, and `hearsay://rules/axioms` carry zero edits.
  - **`plugins/crew/manifest/auto-mode.json`**: Compiled into `dist/crew-claude/auto-mode.json` (`read`: `build/clients/claude.py`; not built for `agy` or OpenClaw). Active in Claude Code when linked into `managed-settings.d/` after release/install refresh.
  - **Universal workflow seeds (`plugins/crew/skills/library/workflows/wf-*.md`)**: Shipped as seed files; agents read live workflows from the single configured workflow store (`specs/meta/doc-taxonomy.md`, `plugins/crew/skills/library/SKILL.md`), so edited seeds require syncing matching store records from a store-capable crew session.
  - **Agent definitions (`plugins/*/agents/*.md`) and plugin skills (`plugins/*/skills/**`)**: Built per client by `build/clients/{claude,agy,openclaw}.py` (`read`; runtime loading `inferred`). Bare polecat containers disable `crew`-only and channel plugins while retaining `tools` (`specs/polecat/polecat-system.md`).
  - **MCP server instructions/tool descriptions**: `plugins/ida-telegram/instructions/instructions.md` and `src/mcp/tools.ts` are served over MCP (`read`; runtime `inferred`).
  - **Workspace, `SessionStart`, and repo-only files**: `.agents/CORE.md` and conditional `plugins/crew/CORE.md` inject on `SessionStart`; `AGENTS.md` loads natively on `agy`/OpenClaw (not Claude Code); `specs/` and `.github/` live only in this repository (`read`).
- **Leakage**: None new -- all edits occur in place on existing audience surfaces.
- **Placement**: In-place edits to each canonical source file (plus syncing modified workflow seeds to the configured workflow store) reach the whole audience with zero duplication.

### Consequences

- Good, because instructions across `academicOps` tell agents what to do and rely on permissions for denials rather than accumulating speculative "just in case" prohibitions or role-to-role exclusions.
- Good, because retiring the blanket "sole component for a stated reason" exception forces every surviving cross-plugin reference, MCP reference, and prohibition to earn its place with an explicit, auditable written case.
- Good, because amending ADR 0015 in place keeps one canonical decision record and preserves all 26 universal axioms and ADR 0014's boundary untouched.
- Bad, because concrete component names remain in `plugins/crew/rules/` (and thus flattened `rules/*.md` and `hearsay://rules/axioms`) until the owner directs axiom edits.
- Bad, because evaluating prohibitions and written cases requires human/agent semantic judgment during review rather than automated checks, and edited workflow seeds still require keeping the live workflow store in sync.

### What Would Show This Decision Wrong

- Compiled `dist/crew-claude/auto-mode.json` losing observable cues or triggering false-positive denials against Claude Code's denial budget (`specs/enforcement/auto-mode-classifier.md`).
- Removing a prohibition or concrete component name causing an actual failure class that permissions or functional wording cannot prevent (indicating a missing written case or missing permission boundary).
- Agents on Claude Code, `agy`, or OpenClaw misrouting tasks, dropping ADR 0017 obligations, or invoking unauthorized tools after functional rewrites.
- Workflow seed files drifting from their corresponding records in the configured workflow store.

## History

- **2026-12-25**: Proposed as the pre-build decision record (Option 3, `axiom` class) for PR `#3962` (`988e7ca75`), covering 11 universal axiom rewordings plus Shards 1, 3, 4, 5, 6, and 7. Left unbuilt pending Step 6 and Step 7 reviews.
- **2026-12-25**: Revised to **Option 2 (`rule` class; zero edits to `plugins/crew/rules/**`)** answering both `REVISE` verdicts on `988e7ca75` (PR `#3962` comments `#issuecomment-8056427115` and `#issuecomment-8056427790`): dropped the 11 universal axiom edits (recording 4 owner candidates), excluded the scheduled cleanup workflow and knowledge-base pass, aligned the ADR 0014 boundary, added exact `plugins/crew/manifest/auto-mode.json` edits under Exception 1, corrected `hearsay` standing, and completed Step 5 delivery review.
- **2026-12-25**: Rebased onto `origin/feat/v2-conformance` (`6c7f07e3c`, accepting and building ADR 0014 / `#3972`), resolved the adjacent `specs/README.md` conflict, narrowed `auto-mode.json` edits to lines 7, 11, and 13, and marked all `6c7f07e3c`-updated lines untouched.
- **2026-12-25**: Step 6 re-review of `36f91cf04` returned `PASS` (PR `#3962` `#issuecomment-8056641448`). Applied Option 2 across 71 files under the 3 keep-exceptions (own definition/binding, sole component for a stated reason, subject of the text), pruned `.claude/settings.json` from `pyproject.toml` `tool.refcheck.allow`, synced all 8 edited universal workflow records in the workflow store, verified `dist/crew-claude/auto-mode.json`, ran build/test/lint/refcheck checks (`453` Python tests, `268` `ida-telegram` tests), flipped status to `accepted`, and updated `specs/README.md`.
- **2026-12-25**: Step 10 full independent post-build review of `4d2d16587` returned `PASS` (PR `#3962` `#pullrequestreview-6504559675`). Applied follow-up precision fixes across 10 files plus `specs/README.md:26`.
- **2026-12-25 (conformance-pass amendment)**: Rewrote this record in place (Option 3) to reflect the owner's evening conformance rulings: dropped the earlier blanket "sole component for a stated reason" keep-exception (leaving two structural keep-grounds: own definition/binding and subject of the text); required cross-plugin and MCP references to be rewritten by function unless supported by a written case on the merits; required non-axiom instructions to tell agents what to do (removing speculative prohibitions and role-to-role exclusions, keeping clarifying limits inside directions, and requiring a three-part written case -- prevents / certainly needed / why a permission cannot enforce it -- for any kept prohibition); fixed the `pdf/SKILL.md:52` citation to `:50`; and kept all 26 universal axioms untouched and ADR 0014's boundary intact. Integrated on `feat/v2-conformance`; awaits independent review before merge.
