# Keep Ambient Instructions and Always-On Axioms Concise Without Hard Byte Limits

## Context and Problem Statement

Every session pays for ambient startup instructions (`plugins/crew/CORE.md`, `.agents/CORE.md`, agent personas under `plugins/*/agents/*.md`, and `trigger: always_on` files in `plugins/crew/skills/axioms/`). Dumping verbose procedural prose, duplicated skill instructions, or oversized personas into startup context lowers signal-to-noise ratio and violates progressive disclosure (`plugins/tools/skills/craft/SKILL.md`). At the same time, enforcing hard byte or line ceilings in tests creates brittle failures whenever a genuinely universal rule (such as `exercise-authority`) needs to be compactly `always_on` without dropping normative clauses. How should startup instructions and `always_on` axioms stay lean without mechanical size ceilings?

### Goal, Principles, and Classification

- **Goal**: Keep ambient startup surfaces (`plugins/crew/CORE.md`, `.agents/CORE.md`, `plugins/*/agents/*.md`, and `always_on` axioms in `plugins/crew/skills/axioms/`) as short and concise as possible without hard byte or line limits, moving operational mechanics into on-demand skills and keeping verbose non-universal axioms behind `trigger: off`.
- **Principles served (`specs/VISION.md`)**: `Simple wins` and `Subtract before adding` (cut startup bloat without adding mechanical checks), `Govern process, not substance` and `Say what and why, not how` (move execution mechanics out of ambient cores/personas into just-in-time skills), `Core is small; the rest is replaceable`, and `Current state only`.
- **Classification**: **Rule / Mechanism** -- governs `trigger: always_on` vs `trigger: off` loading parsed by `build/axioms.py:19-52` and authorial brevity across startup surfaces without mechanical byte/line tests.
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**:
  - **Trigger**: Authorial discipline and review across `CORE.md`, agent personas, and `plugins/crew/skills/axioms/*.md` (`trigger: always_on` vs `trigger: off`); zero mechanical byte or line-count test enforcement.
  - **Surface**: `SessionStart` (`plugins/crew/CORE.md`, `.agents/CORE.md`), build-time client rule outputs (`rules/*.md` and `axioms.jsonl` via `build/clients/{claude,agy,openclaw}.py`), and agent persona files (`plugins/*/agents/*.md`).
  - **Scope**: Startup-loaded cores, `always_on` rule projections, and persona definitions across `crew`, `ida-telegram`, and `academicOps`. Full text of every axiom file ships in `plugins/crew/skills/axioms/` for on-demand loading (`crew:axioms`).

## Considered Options

- **Option 1: Keep all 23 axioms `always_on` uncondensed with verbose cores and personas** -- Retains ~30 KB of ambient prompt weight on every session.
- **Option 2: Enforce hard byte and line budgets in tests (`test_instruction_budgets.py`, `always_on_max_bytes`)** -- Rejects any `always_on` promotion or wording clarification that crosses an arbitrary ceiling (such as 2 KB), forcing awkward workarounds like hook-based axiom injection.
- **Option 3: Concise startup rules and compact `always_on` axioms without hard byte limits (chosen)** --
  - Keep `plugins/crew/CORE.md`, `.agents/CORE.md`, and `plugins/*/agents/*.md` short and focused on identity, invariants, and delegation boundaries, delegating procedural steps to skills.
  - Keep `always_on` axioms (`plugins/crew/skills/axioms/`) concise without losing normative clauses, and keep non-startup axioms at `trigger: off` for just-in-time loading via `crew:axioms`.
  - Document brevity guidance in `specs/agents/startup-core-routing.md` and `plugins/crew/skills/axioms/README.md` with no hard byte/line limit tests in `tests/`.

## Decision Outcome

Chosen option: **Option 3: Concise startup rules and compact `always_on` axioms without hard byte limits**, because it preserves lean startup context through clear authoring standards while avoiding arbitrary byte-ceiling failures and hook-injection workarounds when a universal rule belongs in `always_on`.

### Delivery, Leakage, and Placement Review

- **Audience**: Interactive and subagent sessions across Claude Code, `agy`, and OpenClaw loading `crew` or `ida-telegram`, plus agents working in `academicOps` reading `.agents/CORE.md`.
- **Delivery**:
  - `plugins/crew/CORE.md`: Injected at `SessionStart` for interactive Ida/`crew`-role sessions by `plugins/crew/hooks/handlers.py` (gated by `_should_inject_ida_core`).
  - `plugins/crew/skills/axioms/*.md`: `build/axioms.py:19-52` admits `trigger: always_on` into client `rules/*.md` and `axioms.jsonl` (`build/clients/{claude,agy,openclaw}.py`); `build/build.py:115` copies all `skills/axioms/` files (including `trigger: off`) into every built client. `tests/test_shipped_hooks.py` verifies `always_on` wiring and `README.md` trigger parity without byte limits.
  - `plugins/*/agents/*.md`: Passed through with client frontmatter adaptation (`build/clients/{claude,agy,openclaw}.py`).
  - `.agents/CORE.md`: Referenced by `AGENTS.md` and injected at `SessionStart` by `plugins/crew/hooks/handlers.py`.
- **Leakage**: Zero private PKB/task/session IDs, zero personal hosts, and zero hardcoded endpoints across `CORE.md`, `axioms/`, `agents/`, and `.agents/CORE.md` (`data-boundaries`, `specs/meta/doc-taxonomy.md`).
- **Placement**: Ambient session core belongs in `plugins/crew/CORE.md`; universal axioms stay in `plugins/crew/skills/axioms/` (single source of truth); persona identities belong in `plugins/*/agents/*.md`; repo-local rules stay in `.agents/CORE.md`.

### Consequences

- Good, because startup instructions stay compact without brittle numeric test failures or hook-injection workarounds.
- Good, because every universal axiom ships in `plugins/crew/skills/axioms/` and genuinely universal rules can be concisely promoted to `trigger: always_on`.
- Bad, because instruction brevity relies on authoring review (`plugins/tools/skills/craft/SKILL.md` and `specs/agents/startup-core-routing.md`) rather than automated byte/line test failures.

### What Would Show This Decision Wrong

- Startup cores, personas, or `always_on` axioms accumulating duplicated skill procedures, incident stories, or non-universal prose instead of staying concise.
- Condensing an `always_on` axiom dropping or weakening normative clauses and causing rule regressions.
