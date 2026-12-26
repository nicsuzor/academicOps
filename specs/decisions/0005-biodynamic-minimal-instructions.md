# Keep Ambient Instructions and Always-Loaded Rules Concise Without Hard Byte Limits

## Context and Problem Statement

Every session pays for ambient startup instructions (`plugins/crew/CORE.md`, `.agents/CORE.md`, agent personas under `plugins/*/agents/*.md`, and always-loaded rules under `plugins/*/rules/`). Dumping verbose procedural prose, duplicated skill instructions, or oversized personas into startup context lowers signal-to-noise ratio and violates progressive disclosure (`plugins/tools/skills/craft/SKILL.md`). At the same time, enforcing hard byte or line ceilings in tests creates brittle failures whenever a genuinely universal rule needs to be always loaded without dropping normative clauses, and build-time axiom `trigger:` filtering adds unnecessary indirection when plugin files can ship directly from `plugins/<plugin>/rules/`. How should startup instructions and always-loaded rules stay lean without mechanical size ceilings or build-time filtering?

### Goal, Principles, and Classification

- **Goal**: Keep ambient startup surfaces (`plugins/crew/CORE.md`, `.agents/CORE.md`, `plugins/*/agents/*.md`, and `plugins/*/rules/`) as short and concise as possible without hard byte or line limits, moving operational mechanics into on-demand skills and shipping `plugins/<plugin>/rules/` directly without build-time `trigger:` filtering.
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (no build-time `trigger:` filtering and no mechanical budget tests), `Govern process, not substance` and `Say what and why, not how` (move execution mechanics out of ambient cores and personas into just-in-time skills), `Core is small; the rest is replaceable`, and `Current state only`.
- **Classification**: **Rule / Mechanism** -- governs authorial brevity across startup surfaces without mechanical byte/line tests, and defers single-source universal axiom storage, flattening, validation, and delivery to `specs/enforcement/axioms-ownership.md` (with classifier rules in `specs/enforcement/auto-mode-classifier.md` and startup-core routing in `specs/agents/startup-core-routing.md`).
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Authorial discipline and review across `CORE.md`, agent personas, and `plugins/*/rules/`; zero mechanical byte or line-count test enforcement and zero build-time `trigger:` filtering.
  - **Surface**: `SessionStart` (`plugins/crew/CORE.md`, `.agents/CORE.md`), agent persona files (`plugins/*/agents/*.md`), and always-loaded plugin rules (`plugins/*/rules/`), delivered per `specs/enforcement/axioms-ownership.md`.
  - **Scope**: Startup-loaded cores, plugin `rules/`, and persona definitions across shipped plugins and `academicOps`.

## Considered Options

- **Option 1: Keep all axioms always loaded uncondensed with verbose cores and personas** -- Retains excessive ambient prompt weight on every session.
- **Option 2: Enforce hard byte and line budgets in tests and filter `trigger:` at build time** -- Rejects any rule promotion or wording clarification that crosses an arbitrary ceiling (such as 2 KB), forces hook-injection workarounds, and adds unnecessary build-time filtering and generated index indirection.
- **Option 3: Concise startup rules placed directly in `plugins/*/rules/` without hard byte limits or build-time filtering (chosen)** --
  - Keep `plugins/crew/CORE.md`, `.agents/CORE.md`, and `plugins/*/agents/*.md` short and focused on identity, invariants, and delegation boundaries, delegating procedural steps to skills.
  - Keep all universal axioms in `plugins/crew/rules/` organized by enforcement tier without build-time `trigger:` filtering or generated index files, per `specs/enforcement/axioms-ownership.md`.
  - Document brevity guidance in `specs/agents/startup-core-routing.md` and `plugins/tools/skills/craft/SKILL.md` with no hard byte/line limit tests in `tests/`.

## Decision Outcome

Chosen option: **Option 3: Concise startup rules placed directly in `plugins/*/rules/` without hard byte limits or build-time filtering**, because it preserves lean startup context through clear authoring standards, avoids build-time `trigger:` filtering and generated index indirection, and delivers universal rules from a single canonical source without arbitrary byte-ceiling failures.

### Delivery, Leakage, and Placement Review

- **Audience**: Interactive and subagent sessions across supported clients loading shipped plugins, plus agents working in `academicOps` reading `.agents/CORE.md`.
- **Delivery**:
  - Universal axioms (`plugins/crew/rules/<tier>/<slug>.md`): Canonical storage, build-time flattening and strict frontmatter validation (`flatten_rules` in `build/tree.py`), local harness delivery (including `crew`-only build-time injection of the closing receiver-check paragraph from `plugins/crew/rules/none/do-one-thing.md` in `build/clients/claude.py` per ADR 0011), and `hearsay://rules/axioms` sync are defined once in `specs/enforcement/axioms-ownership.md`.
  - Classifier compilation and settings-scope delivery (`auto-mode.json`): Defined once in `specs/enforcement/auto-mode-classifier.md`.
  - Startup cores and persona pass-through (`plugins/crew/CORE.md`, `.agents/CORE.md`, `plugins/*/agents/*.md`): Defined once in `specs/agents/startup-core-routing.md`.
- **Leakage**: Zero private PKB/task/session IDs, zero personal hosts, and zero hardcoded endpoints across `CORE.md`, `rules/`, `agents/`, and `.agents/CORE.md` (`specs/meta/doc-taxonomy.md`).
- **Placement**: Ambient session core belongs in `plugins/crew/CORE.md`; universal axioms belong solely in `plugins/crew/rules/` (never in `skills/`, per `specs/enforcement/axioms-ownership.md`); persona identities belong in `plugins/*/agents/*.md`; repo-local rules stay in `.agents/CORE.md`.
- **Briefing rule at the point of use** (owner direction, 2026-12-23): the rule against micromanaging sits in the persona lines that invoke subagents (`plugins/crew/agents/james.md`, `plugins/ida/agents/ida.md`), not only in the general rules. A brief gives the ask and its purpose, paraphrased or not, and adds no steps, detail, method, workflows, or constraints of the briefer's own.

### Consequences

- Good, because startup instructions stay compact without brittle numeric test failures, hook-injection workarounds, or build-time `trigger:` filtering.
- Good, because universal axioms have one canonical home in `plugins/crew/rules/`, with ownership, validation, and delivery documented once in `specs/enforcement/axioms-ownership.md`.
- Bad, because instruction brevity relies on authoring review (`plugins/tools/skills/craft/SKILL.md` and `specs/agents/startup-core-routing.md`) rather than automated byte/line test failures.

### What Would Show This Decision Wrong

- Startup cores, personas, or `plugins/*/rules/` accumulating duplicated skill procedures, incident stories, or non-universal prose instead of staying concise.
- Condensing an always-loaded rule dropping or weakening normative clauses and causing rule regressions.

## History

- **2026-12-14 (`30e29f674`)**: Adopted hard byte/line budgets across startup cores, personas, and always-loaded axioms alongside build-time `trigger:` filtering.
- **2026-12-17 (`d78560125`)**: Dropped hard byte/line ceiling tests while retaining build-time `trigger:` filtering.
- **2026-12-17 (`2e73be630`)**: Dropped build-time `trigger:` filtering and generated index files, leaving a split between five always-loaded universal rules under `plugins/crew/rules/`, on-demand axioms in a separate skill directory, and a build-package rule-sync installer script.
- **2026-12-18 (`5f3d8bfa9`, `d4f2ac6d3`)**: Moved all universal axioms into enforcement-tier subdirectories under `plugins/crew/rules/`, removed the separate axiom skill directory, added `flatten_rules` in `build/tree.py`, compiled `auto-mode.json` from tier folders in `build/clients/claude.py`, and deleted the build-package rule-sync installer script.
- **2026-12-22 (`52295f409`)**: Codified single-source ownership, always-on Turn-1 loading, and hard prohibitions in `specs/enforcement/axioms-ownership.md`.
- **2026-12-23 (`b1e2f50c1`)**: Added the owner-directed point-of-use briefing rule for `plugins/crew/agents/james.md` and `plugins/ida/agents/ida.md`.
- **2026-12-24 (`465e71bc4`, `da79a52e5`)**: Added strict build-time frontmatter validation in `build/tree.py` (`flatten_rules`) and `crew`-only build-time receiver-check injection from `plugins/crew/rules/none/do-one-thing.md` in `build/clients/claude.py` (ADR 0011).
- **2026-12-24 (in-place alignment)**: Rewrote this record in place to remove stale references to the removed axiom skill directory, the deleted rule-sync installer script, and the former five-rule split, pointing ownership, validation, and delivery to `specs/enforcement/axioms-ownership.md`.
