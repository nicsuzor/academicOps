# Trim Ambient Instructions to Biodynamic Budgets and Narrow Always-On Axiom Loading

## Context and Problem Statement

Ambient startup instructions on `origin/beta` impose ~30 KB of front-loaded context before any user prompt or task runs: `plugins/crew/CORE.md` is 11 lines totaling 3,075 bytes (dense multi-sentence bullets up to ~500 bytes each), all 23 universal rule files in `plugins/crew/skills/axioms/` carry `trigger: always_on` totaling 26,166 bytes raw (`exercise-authority.md` at 4,506 bytes and `data-boundaries.md` at 3,882 bytes alone exceed 8 KB, while 10 files exceed 1 KB each), agent personas span 19 to 45 lines (`plugins/crew/agents/worker.claude.md` 45L / 3,574B, `marsha.md` 29L, `ida.md` 28L, `james.md` 27L, `pauli.md` 26L, `bayard.md` 23L, `headless-bare.agy.md` 19L, plus `plugins/ida-telegram/agents/telegram-ida.md` 23L / 2,272B), and `.agents/CORE.md` is 21 lines (1,550 bytes). As a class, injecting verbose rule prose, duplicated skill procedures, and oversized agent definitions into every session bloats startup context, lowers instruction signal-to-noise ratio, and violates progressive disclosure (`plugins/tools/skills/craft/SKILL.md:20,30`). How should ambient cores, personas, and `always_on` axiom loading be bounded without diluting or altering universal axiom rules?

### Goal, Principles, and Classification

- **Goal**: Apply Biodynamic minimal instruction budgets across ambient startup surfaces (`plugins/crew/CORE.md` `<= 12` lines and `< 1.2 KB`, `plugins/crew/skills/axioms/` `always_on` payload `< 2 KB` by setting `trigger: off` on verbose axiom files while keeping every axiom's wording intact, `plugins/crew/agents/*.md` and `plugins/ida-telegram/agents/telegram-ida.md` `<= 20` lines each, and `.agents/CORE.md` `<= 15` lines).
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (cut startup bloat before adding reminders), `Govern process, not substance` and `Say what and why, not how` (move execution mechanics out of ambient cores/personas into just-in-time skills), `Core is small; the rest is replaceable`, and `Current state only`.
- **Classification**: **Rule / Mechanism** -- **NOT an `axiom` change**. Every axiom rule body in `plugins/crew/skills/axioms/*.md` keeps identical wording; only frontmatter load triggers (`trigger: always_on` changed to `trigger: off` on verbose files), `CORE.md` / `.agents/CORE.md` startup summaries, and agent persona line budgets change.
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Changes frontmatter trigger loading (`trigger: off` vs `trigger: always_on`) parsed by `build/axioms.py:19-52`, and trims `SessionStart` and agent-invocation instruction payloads; adds zero new hooks or mechanical enforcement.
  - **Surface**: `SessionStart` (`plugins/crew/CORE.md`, `.agents/CORE.md`), build-time client rule outputs (`rules/*.md` and `axioms.jsonl` via `build/clients/{claude,agy,openclaw}.py`), and agent persona files (`plugins/crew/agents/*.md`, `plugins/ida-telegram/agents/telegram-ida.md`).
  - **Scope**: Startup-loaded cores, `always_on` rule projections, and persona definitions across `crew`, `ida-telegram`, and `academicOps`. Full text of every axiom file remains shipped in `plugins/crew/skills/axioms/` for on-demand loading (`crew:axioms`).

## Considered Options

- **Option 1: Change nothing** -- Keep `plugins/crew/CORE.md` at 3,075 bytes, all 23 `always_on` axioms at 26,166 bytes, agent definitions up to 45 lines, and `.agents/CORE.md` at 21 lines. Retains ~30 KB of ambient prompt weight on every session.
- **Option 2: Clarify or cut existing `CORE.md` and persona prose only** -- Trim `plugins/crew/CORE.md`, `.agents/CORE.md`, and `agents/*.md` while leaving `trigger: always_on` on all 23 axiom files. Cuts less than 15% of startup bytes because the 26,166-byte `always_on` axiom dump remains wired into `rules/*.md` and `axioms.jsonl`.
- **Option 3: Biodynamic minimal budgets + `< 2 KB` `always_on` trigger narrowing with intact axiom text (chosen)** --
  - Trim `plugins/crew/CORE.md` to `<= 12` lines and `< 1.2 KB` (down from 11 lines / 3,075 bytes).
  - Narrow `plugins/crew/skills/axioms/*.md` `always_on` footprint to `< 2 KB` (`< 2,048` bytes) by setting `trigger: off` on verbose axiom files while keeping all axiom rule text verbatim and updating `plugins/crew/skills/axioms/README.md` plus `tests/test_shipped_hooks.py:875-905` to enforce the `< 2 KB` ceiling instead of forcing all 23 files into `always_on`.
  - Trim every file in `plugins/crew/agents/*.md` (`7` files) and `plugins/ida-telegram/agents/telegram-ida.md` to `<= 20` lines each, delegating procedural detail to skills.
  - Trim `.agents/CORE.md` to `<= 15` lines (down from 21 lines / 1,550 bytes), updating `specs/agents/startup-core-routing.md:27` to reflect the tighter budgets during implementation.
- **Option 4: Rewrite or delete verbose axiom bodies to fit `< 2 KB`** -- Condense or remove normative clauses in `exercise-authority.md` (4,506 bytes), `data-boundaries.md` (3,882 bytes), and other verbose axioms so all 23 stay `always_on` under 2 KB. Rejected because modifying axiom wording weakens edge-case constitutional rules (`plugins/crew/skills/axioms/SKILL.md:16`) instead of preserving exact axiom text behind `trigger: off`.

## Decision Outcome

Chosen option: **Option 3: Biodynamic minimal budgets + `< 2 KB` `always_on` trigger narrowing with intact axiom text**, because it cuts ambient startup injection by `> 90%` on `always_on` axioms (26,166 bytes to `< 2 KB`) and `> 60%` on `plugins/crew/CORE.md` (3,075 bytes to `< 1.2 KB`) while keeping every universal axiom's wording intact in `plugins/crew/skills/axioms/` for just-in-time loading and keeping agent personas under `<= 20` lines.

### Delivery, Leakage, and Placement Review

- **Audience**: Interactive and subagent sessions across Claude Code, `agy`, and OpenClaw loading `crew` or `ida-telegram`, plus agents working in `academicOps` reading `.agents/CORE.md`.
- **Delivery**:
  - `plugins/crew/CORE.md` (`read`): Injected at `SessionStart` for interactive Ida/`crew`-role sessions by `plugins/crew/hooks/handlers.py:857-871` (`read`, gated by `_should_inject_ida_core`; `observed` in session startup).
  - `plugins/crew/skills/axioms/*.md` (`read`): `build/axioms.py:19-52` (`read`) admits only `trigger: always_on`; `build/clients/claude.py:61-72` (`read`) writes `axioms.jsonl` and `rules/*.md`; `build/clients/agy.py:73-80` (`read`) writes `rules/*.md`; `build/clients/openclaw.py:46-51` (`read`) writes `axioms.jsonl`; `build/build.py:115` (`read`) copies the full `skills/axioms/` directory (including `trigger: off` files) into every built client (`observed` in `build/build.py`). `tests/test_shipped_hooks.py:875-905` (`read`) currently asserts all 23 slugs are `always_on` and requires alignment to the `< 2 KB` ceiling.
  - `plugins/crew/agents/*.md` and `plugins/ida-telegram/agents/telegram-ida.md` (`read`): Passed through with client frontmatter adaptation (`build/clients/claude.py:75-143`, `build/clients/agy.py:231-338`, `build/clients/openclaw.py:54-122`, `read`).
  - `.agents/CORE.md` (`read`): Referenced by root `AGENTS.md:3` (`read`) for `agy`/OpenClaw and injected at `SessionStart` by `plugins/crew/hooks/handlers.py:713-724,929-930` (`read`, `observed` at startup).
  - Runtime adherence and context-token savings after trimming are `inferred` from byte/line budget cuts and progressive-disclosure principles (`plugins/tools/skills/craft/SKILL.md`, `read`), pending live run verification.
- **Leakage**: Zero private PKB/task/session IDs, zero personal hosts, and zero hardcoded endpoints across `CORE.md`, `axioms/`, `agents/`, and `.agents/CORE.md` (`data-boundaries`, `specs/meta/doc-taxonomy.md`).
- **Placement**: Ambient session core belongs in `plugins/crew/CORE.md`; universal axiom rules stay in `plugins/crew/skills/axioms/` (single source of truth); persona identities belong in `plugins/*/agents/*.md`; repo-local rules stay in `.agents/CORE.md`.

### Consequences

- Good, because `always_on` axiom payload shrinks from 26,166 bytes across 23 files to `< 2 KB`, `plugins/crew/CORE.md` shrinks from 3,075 bytes to `< 1.2 KB` (`<= 12` lines), all 8 agent definitions shrink to `<= 20` lines, and `.agents/CORE.md` shrinks from 21 lines to `<= 15` lines.
- Good, because every axiom's full wording stays untouched in `plugins/crew/skills/axioms/` for on-demand reads and `build/axioms.py` already supports `trigger != "always_on"` without new build code.
- Bad, because sessions no longer receive full prose for `trigger: off` verbose axioms (`exercise-authority`, `data-boundaries`, `no-over-engineering`, `proportionate`) unless agents load `crew:axioms` JIT or hit curated `plugins/crew/manifest/auto-mode.json` rules (`specs/enforcement/auto-mode-classifier.md`).
- Bad, because `plugins/crew/skills/axioms/README.md`, `tests/test_shipped_hooks.py:875-905`, and `specs/agents/startup-core-routing.md:27` must be updated in the implementation commits to match the `< 2 KB` `always_on` and tighter `CORE.md` budgets.

### What Would Show This Decision Wrong

- Any build ships `always_on` axioms totaling `>= 2 KB`, `plugins/crew/CORE.md` exceeding `12` lines or `1.2 KB`, any persona in `plugins/crew/agents/*.md` or `plugins/ida-telegram/agents/telegram-ida.md` exceeding `20` lines, or `.agents/CORE.md` exceeding `15` lines.
- Any axiom file under `plugins/crew/skills/axioms/` has its rule body deleted or altered instead of changing only `trigger: off` frontmatter.
- Moving verbose axioms to `trigger: off` causes measurable rule regressions (such as `data-boundaries` or `exercise-authority` breaches) in sessions where `crew:axioms` and `auto-mode.json` were expected to cover them.
