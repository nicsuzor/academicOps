# Keep Ambient Instructions and Always-Loaded Rules Concise Without Hard Byte Limits

## Context and Problem Statement

Every session pays for ambient startup instructions (`plugins/crew/CORE.md`, `.agents/CORE.md`, agent personas under `plugins/*/agents/*.md`, and directly placed rules under `plugins/*/rules/*.md`). Dumping verbose procedural prose, duplicated skill instructions, or oversized personas into startup context lowers signal-to-noise ratio and violates progressive disclosure (`plugins/tools/skills/craft/SKILL.md`). At the same time, enforcing hard byte or line ceilings in tests creates brittle failures whenever a genuinely universal rule (such as `exercise-authority`) needs to be always loaded without dropping normative clauses, and build-time axiom filtering (`build/axioms.py`, `axioms.jsonl`) adds unnecessary indirection when plugin files can ship directly from `plugins/<plugin>/rules/`. How should startup instructions and always-loaded rules stay lean without mechanical size ceilings or build filtering?

### Goal, Principles, and Classification

- **Goal**: Keep ambient startup surfaces (`plugins/crew/CORE.md`, `.agents/CORE.md`, `plugins/*/agents/*.md`, and `plugins/*/rules/*.md`) as short and concise as possible without hard byte or line limits, moving operational mechanics into on-demand skills (`plugins/crew/skills/axioms/` and skill directories) and shipping `plugins/<plugin>/rules/` directly without build-time filtering.
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (eliminate `build/axioms.py` filtering and mechanical budget tests), `Govern process, not substance` and `Say what and why, not how` (move execution mechanics out of ambient cores/personas into just-in-time skills), `Core is small; the rest is replaceable`, and `Current state only`.
- **Classification**: **Rule / Mechanism** -- governs direct placement of always-loaded rules in `plugins/*/rules/*.md` (carrying `trigger: always_on` YAML frontmatter for `agy plugin validate`, ignored by Claude Code) vs on-demand frontmatter-free axioms in `plugins/crew/skills/axioms/*.md` and authorial brevity across startup surfaces without mechanical byte/line tests.
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Authorial discipline and review across `CORE.md`, agent personas, `plugins/*/rules/*.md` (`trigger: always_on` frontmatter), and `plugins/crew/skills/axioms/*.md`; zero mechanical byte or line-count test enforcement and zero build-time `trigger:` filtering.
  - **Surface**: `SessionStart` (`plugins/crew/CORE.md`, `.agents/CORE.md`), direct `plugins/*/rules/*.md` pass-through to `dist/<plugin>-{claude,agy,openclaw}/rules/*.md` (natively loaded by `agy` from installed plugins, and synced from `dist/*-claude/rules/**/*.md` into `~/.claude/rules/aops/<plugin>/` by `build/install.py`), and agent persona files (`plugins/*/agents/*.md`).
  - **Scope**: Startup-loaded cores, plugin `rules/*.md`, and persona definitions across `crew`, `ida-telegram`, and `academicOps`. Full text of on-demand reference axioms ships without frontmatter in `plugins/crew/skills/axioms/` for just-in-time loading (`crew:axioms`).

## Considered Options

- **Option 1: Keep all 23 axioms always loaded uncondensed with verbose cores and personas** -- Retains ~30 KB of ambient prompt weight on every session.
- **Option 2: Enforce hard byte and line budgets in tests and filter `trigger:` at build time (`build/axioms.py`, `test_instruction_budgets.py`, `always_on_max_bytes`)** -- Rejects any rule promotion or wording clarification that crosses an arbitrary ceiling (such as 2 KB), forces hook-injection workarounds, and duplicates/filters `skills/axioms/` into `rules/` and `axioms.jsonl` at build time.
- **Option 3: Concise startup rules placed directly in `plugins/*/rules/*.md` without hard byte limits or build filtering (chosen)** --
  - Keep `plugins/crew/CORE.md`, `.agents/CORE.md`, and `plugins/*/agents/*.md` short and focused on identity, invariants, and delegation boundaries, delegating procedural steps to skills.
  - Place always-loaded rules directly in `plugins/*/rules/*.md` with `trigger: always_on` YAML frontmatter (so `agy plugin validate` passes while Claude Code ignores unknown frontmatter keys), and pass `rules/` and `skills/` straight through in `build/build.py` with zero `build/axioms.py` filtering or `axioms.jsonl` generation.
  - Place on-demand reference axioms in `plugins/crew/skills/axioms/*.md` without YAML frontmatter (preserving `SKILL.md` frontmatter) for just-in-time loading via `crew:axioms`.
  - Document brevity guidance in `specs/agents/startup-core-routing.md` and `plugins/crew/skills/axioms/README.md` with no hard byte/line limit tests in `tests/`.

## Decision Outcome

Chosen option: **Option 3: Concise startup rules placed directly in `plugins/*/rules/*.md` without hard byte limits or build filtering**, because it preserves lean startup context through clear authoring standards, removes build-time `trigger:` filtering and `axioms.jsonl` indirection, and delivers universal rules directly across both `agy` and Claude Code without arbitrary byte-ceiling failures.

### Delivery, Leakage, and Placement Review

- **Audience**: Interactive and subagent sessions across Claude Code, `agy`, and OpenClaw loading `crew` or `ida-telegram`, plus agents working in `academicOps` reading `.agents/CORE.md`.
- **Delivery**:
  - `plugins/crew/CORE.md`: Injected at `SessionStart` for interactive Ida/`crew`-role sessions by `plugins/crew/hooks/handlers.py` (gated by `_should_inject_ida_core`).
  - `plugins/*/rules/*.md`: Passed through verbatim by `build/build.py:115` into `dist/<plugin>-{claude,agy,openclaw}/rules/*.md`; `agy` loads `rules/*.md` natively from installed plugins, and `build/install.py` (`install_rules` / `uninstall_rules`) syncs `dist/*-claude/rules/**/*.md` into `~/.claude/rules/aops/<plugin>/` without touching `~/.claude/settings.json`. `tests/test_shipped_hooks.py` verifies `rules/*.md` and `skills/axioms/*.md` pass-through, `cope_hooks_disabled/rules.py` compatibility, and `README.md` location index parity without byte limits.
  - `plugins/crew/skills/axioms/*.md`: Shipped verbatim without frontmatter by `build/build.py:115` for on-demand loading via `crew:axioms` (`SKILL.md` retains its skill frontmatter).
  - `plugins/*/agents/*.md`: Passed through with client frontmatter adaptation (`build/clients/{claude,agy,openclaw}.py`).
  - `.agents/CORE.md`: Referenced by `AGENTS.md` and injected at `SessionStart` by `plugins/crew/hooks/handlers.py`.
- **Leakage**: Zero private PKB/task/session IDs, zero personal hosts, and zero hardcoded endpoints across `CORE.md`, `rules/`, `axioms/`, `agents/`, and `.agents/CORE.md` (`data-boundaries`, `specs/meta/doc-taxonomy.md`).
- **Placement**: Ambient session core belongs in `plugins/crew/CORE.md`; always-loaded rules live directly in `plugins/*/rules/*.md` (the 5 universal rules in `plugins/crew/rules/`); on-demand universal axioms live in `plugins/crew/skills/axioms/`; persona identities belong in `plugins/*/agents/*.md`; repo-local rules stay in `.agents/CORE.md`.
- **Briefing rule at the point of use** (owner direction, 2026-12-23): the rule against micromanaging sits in the persona lines that invoke subagents (`plugins/crew/agents/james.md`, `plugins/ida/agents/ida.md`), not only in the general rules. A brief gives the ask and its purpose, paraphrased or not, and adds no steps, detail, method, workflows, or constraints of the briefer's own.

### Consequences

- Good, because startup instructions stay compact without brittle numeric test failures, hook-injection workarounds, or build-time axiom filtering.
- Good, because plugins declare always-loaded rules directly in `plugins/<plugin>/rules/*.md` (identical source across Claude Code and `agy`), while on-demand axioms live cleanly in `plugins/crew/skills/axioms/`.
- Bad, because instruction brevity relies on authoring review (`plugins/tools/skills/craft/SKILL.md` and `specs/agents/startup-core-routing.md`) rather than automated byte/line test failures.

### What Would Show This Decision Wrong

- Startup cores, personas, or `plugins/*/rules/*.md` accumulating duplicated skill procedures, incident stories, or non-universal prose instead of staying concise.
- Condensing an always-loaded rule dropping or weakening normative clauses and causing rule regressions.
