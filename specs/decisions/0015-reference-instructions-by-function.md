---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Reference Components by Function and Tell Agents What to Do

## Context and Problem Statement

Standing instructions across `academicOps` -- agent definitions, skills, workflow seeds, manifests, templates, docs, and agent-instructing specs -- accumulated three recurring defects:

1. **Concrete component coupling**: Hardcoding tool, skill, agent, workflow, and server names (`Write`/`Edit`, `pkb_delete`, `pkb_locate`, `gh`, `git`, `/q`, `/reify`, retired workflow filenames, or deployment-specific servers) breaks or misroutes agents whenever a component is renamed, swapped for an equivalent tool ([ADR 0014](0014-equivalent-tools-are-not-workarounds.md)), or absent on another client (`Write`/`Edit` do not exist on `agy`; `pkb_locate` is not granted to Ida under [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).
2. **Speculative prohibitions and role-to-role exclusions**: Adding defensive `"never / do not / run no"` bans `"just in case"` an agent misbehaves, or restating one component's assigned job as exclusions on every other agent, bloats prompts and fights the harness when permissions enforce boundaries more reliably.
3. **Design worries told to the reader**: Instructions explain or defend how the framework divides work (`"the sole workflow-composition agent, keeping composition isolated from execution"`), or ask the reader to vouch for it (`"confirm the session shares no history or authoring context with the builder"`, `"have a reviewer who did not build the change"`). The workflow already settles who does what, so the reader gains nothing to act on. It repeats the worry in its own output, as when an agent headed a posted review `"The reviewers were separate Claude agents that did not write or build the change."`, and is tempted to add gates that answer it.

On 2026-12-25, the owner directed referencing tools, skills, and features by function to uphold a modular design, and sharpened the conformance standard later that day (paraphrased from the owner's conformance rulings): instructions tell agents what to do while permissions handle restrictions; every kept prohibition and every cross-plugin or MCP-server name requires a strong written case (retiring an earlier catch-all `"sole component for a stated reason"` exception); clarifying limits inside positive directions are not prohibitions; naming who does a job never licenses adding exclusions on other roles; and universal axioms under `plugins/crew/rules/` stay untouched unless the owner directs revision.

On 2026-12-28 the owner directed that every instruction leaking these design anxieties be found and changed, and the authoring standard with them: `"The separation is embedded in the workflows, making agents anxious just adds tokens and tempts them to add extra gates, which i hate."`

How should `academicOps` codify and apply this instruction standard across non-axiom files without losing load-bearing obligations, breaking client adapters or Claude auto-mode classifier cues, or pre-empting [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)?

### Goal, Principles, and Classification

- **Goal**: Establish one governing standard for non-axiom instructions in `academicOps` (codified in `plugins/tools/skills/craft/SKILL.md` and `specs/meta/doc-taxonomy.md` and applied across shipped plugins and specs) so instructions state positive actions and reference collaborators and tools by function unless a narrow structural ground or written case justifies a concrete name or prohibition.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- governs authoring and review of all non-axiom instructions (including `plugins/crew/manifest/auto-mode.json`), with zero hooks, zero mechanical prose linters, and zero unauthorized edits to universal axioms under `plugins/crew/rules/`. The 2026-12-28 change is **`axiom`** class, because it deletes one axiom bullet on the owner's direction. The pattern behind it is the same worry written by its authors into skills, agent definitions, workflow seeds, the change guide and an axiom, and repeated by agents in the reviews posted on two pull requests (#3996, #3997). All of these are in this repository; the axiom bullet is reached by the owner's direction to cover every instruction, not by failures seen in other projects.

## Considered Options

- **Option 1: Change nothing** -- Retains hardcoded tool/skill/server names, stale references, role-to-role exclusions, and unreviewed defensive prohibitions across non-axiom instructions.
- **Option 2: Reference by function with a broad `"sole component for a stated reason"` keep-exception (initial pass, retired)** -- Allowed concrete cross-plugin and server names to survive under routine `"sole component"` rationales and left speculative prohibitions unreviewed against the owner's evening conformance rulings.
- **Option 3: Tell agents what to do, require written cases for prohibitions and cross-plugin/MCP names, allow concrete names only in own definitions/bindings or subject text, and leave universal axioms to owner-directed revision (chosen)** -- Retires the `"sole component"` loophole, distinguishes clarifying limits inside positive directions from standalone prohibitions, bans deriving exclusions on other roles from role assignments, and preserves [ADR 0014](0014-equivalent-tools-are-not-workarounds.md) and universal axioms intact.
- **Option 4: Also rewrite universal axioms under `plugins/crew/rules/` without owner direction** -- Excluded by the owner's axiom reservation (`specs/enforcement/axioms-ownership.md`) and risks Claude auto-mode classifier regressions.
- **Option 5: Enforce naming and prohibition rules with regex linters or blocking hooks** -- Rejected under `judgment-non-delegable`, `no-over-engineering`, and `.agents/rules/enforcement-changes.md`, because distinguishing a clarifying limit from a prohibition or judging a written case is semantic judgment.
- **Option 6: For design worries, change nothing, or keep the axiom bullet** -- The craft skill's need-to-know test already covers text about another component, but not text about why the work is arranged as it is, which is how these lines passed it. Keeping the axiom bullet leaves the worry in every session.
- **Option 7: Remove only the quoted sentence's direct source** -- Fixes the change guide and leaves the same worry in skills, agent definitions and workflow seeds, and nothing to stop authors writing it again.

## Decision Outcome

Chosen option: **Option 3**.

### Governing Instruction Standard

1. **Tell agents what to do (directions vs. prohibitions)**:
   - Start from the assumption that an agent does what it is told; state what the reader does or returns, and leave denials to permissions.
   - Remove standalone prohibitions unless backed by a three-part written case stating: **(a)** what it prevents, **(b)** why it is certainly needed (grounded in observed failures rather than `"an agent could do X"` speculation), and **(c)** why a permission cannot enforce it.
   - Clarifying limits embedded inside positive directions (for example, `"Set its model option explicitly -- never inherit or omit it -- defaulting to mid-tier..."`) stay where they sharpen the direction.
   - Assigning a job to one role or component describes who performs it and never licenses writing exclusions (`"do not run X"`) into other agents' instructions.
2. **Reference by function**:
   - Refer to tools, skills, agents, workflows, commands, servers, plugins, and models by function (for example, `"the task tracker"`, `"the trace store"`, `"the workflow organiser"`), so any authorized component filling that function may perform the job.
   - Concrete component names remain without special justification only where the text is:
     1. **Own definition, manifest, or binding adapter**: the component's own definition, same-plugin skill binding, client manifest, or adapter binding functions to concrete tools (including `plugins/crew/manifest/auto-mode.json`, which binds classifier rules to observable tool names).
     2. **Subject of the text**: the component's own specification, decision record, tests, or changelog.
   - **Cross-plugin and MCP-server references**: rewritten by function unless a written case on the merits justifies keeping the concrete name (such as an exact wire, API, or SQL contract, or a hard runtime binary dependency like `pandoc`/`weasyprint` in `plugins/tools/skills/pdf/SKILL.md`).
   - **Removed or nonexistent components**: rewritten to the underlying function where one exists, or reported as a defect.
3. **Keep design worries out of instructions**:
   - An instruction says what the reader does. The workflow and the tool grants carry the separation of roles, so text that explains, defends or asks the reader to vouch for that separation is cut, and the action it was attached to stays, with the word that makes it work. `"Send the change to a fresh reviewer with this brief"` is an action, and `"fresh"` is what keeps the author from reviewing it, so it stays; `"who did not write it, so nobody approves their own work"` is the worry behind it.
   - A reason stays when it helps the reader decide a case the text does not cover.
   - The reasons for a design live in its decision record.
4. **Preservation and boundaries**: Every functional rewrite preserves the original obligation, authority, and [ADR 0014](0014-equivalent-tools-are-not-workarounds.md) anti-workaround safeguards (`phoenix/SKILL.md`, `auto-mode.json`, `AGENTS.md`, `SURFACE-INIT.md`, `.agents/rules/enforcement-changes.md`). Universal axioms under `plugins/crew/rules/` (26 files total, both before and after the owner-authorized [ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md) revision) remain reserved to the owner. The owner's 2026-12-28 direction covers every instruction, so it reaches one axiom bullet: `explanations-not-reasons` loses `Review gates release, not relay`, which tells every agent that its own account of its work does not release it. Its working half, adding no caveat when relaying, is already in the bullet above it, and the review step belongs to the composed workflow.

### Delivery, Leakage, and Placement

- **Audience**: All sessions loading `academicOps` plugins across Claude Code, Cowork, `agy`, and OpenClaw, workflow-store consumers, contributors and reviewers in `academicOps` (`plugins/tools/skills/craft/SKILL.md`, `specs/FRAMEWORK-CHANGE.md`, `specs/meta/doc-taxonomy.md`), pasted `SURFACE-INIT.md` sessions, and GitHub Copilot agents.
- **Delivery**: Agent definitions and plugin skills built per client via `build/clients/{claude,agy,openclaw}.py` (`read`; runtime `inferred`); `plugins/crew/manifest/auto-mode.json` compiled into `dist/crew-claude/auto-mode.json` (`read`; active after `managed-settings.d/` refresh); workflow seeds in `plugins/crew/skills/library/workflows/wf-*.md` synced to the configured workflow store (`read`/`observed`); `plugins/ida-telegram` instructions/tool schemas served over MCP (`read`); `.agents/CORE.md` and `plugins/crew/CORE.md` injected at `SessionStart` (`read`).
- **Leakage**: None new -- all edits apply in place on existing audience surfaces, while universal axioms under `plugins/crew/rules/` keep any owner-authored concrete names until the owner revises them.
- **Placement**: Codifying the authoring standard in `plugins/tools/skills/craft/SKILL.md`, `specs/meta/doc-taxonomy.md`, and `specs/FRAMEWORK-CHANGE.md` while applying it in place across non-axiom files keeps one standard with zero runtime hooks.

- **For design worries**: the audience, delivery paths and placement are the same, plus the axiom's own paths: each client's flattened `rules/*.md`, the copies built into crew agent definitions, the user-level copies a deployment installs, and `hearsay://rules/axioms`, which the claim-checking service syncs at its container build (`read`: [axioms-ownership.md](../enforcement/axioms-ownership.md)). Each picks up the deletion at its next build. Leakage: None.

### Consequences

- Good, because instructions across `academicOps` tell agents what to do, avoid cross-client tool-name breakage, stop role-to-role exclusion sprawl, and force every surviving prohibition or cross-plugin/MCP name to carry an auditable written case.
- Bad, because concrete names remain inside owner-reserved universal axioms (`plugins/crew/rules/`) until the owner revises them, judging written cases relies on human and agent review rather than automated checks, and edited workflow seeds require keeping the live workflow store in sync.
- **What would show this decision wrong**: Functional rewrites causing agents to misroute tasks or drop [ADR 0017](0017-two-ida-receipt-checking-chain.md) checking obligations, `dist/crew-claude/auto-mode.json` losing observable cues or hitting false-positive denials, removing an unjustified prohibition opening an actual failure class that permissions cannot block, workflow seeds drifting from the workflow store, work released as done without a review its composed workflow calls for, or in-session reviews being run by the author, or with the author's conversation attached, once the reasons for separating them are gone from the text.

## History

- **2026-12-25 (initial pass)**: Proposed as an `axiom`-class pass (`988e7ca75`), narrowed to non-axiom `rule` class leaving all 26 universal axioms untouched (`36f91cf04`), and built across 71 files plus 8 workflow-store records under three keep-exceptions including `"sole component for a stated reason"` (`4d2d16587`).
- **2026-12-25 (conformance amendment)**: Rewritten in place and applied across `feat/v2-conformance` to reflect the owner's evening conformance rulings -- retiring the `"sole component for a stated reason"` exception, requiring three-part written cases for prohibitions and merit cases for cross-plugin/MCP names, protecting clarifying limits inside positive directions, and barring exclusions derived from another component's role assignment.
- **2026-12-28**: Added the third defect and standard 3 on the owner's direction. Before this, the standard said nothing about design reasons, and [ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md) had put `"mechanically read-only where the harness supports it, otherwise strictly read-only by brief"` into every reviewer instruction; `"acting read-only"` now carries that obligation.
