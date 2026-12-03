---
status: "proposed"
date: 2026-12-03
decision-makers: ["framework-architect"]
---

# Bind All Instruction Texts to Axioms at Session Start and Restore Craft Review

## Context and Problem Statement

Agent-authored subordinate texts--rules, tasks and their acceptance criteria, briefs, agent definitions, skills, and workflow templates--can purport to authorise an axiom breach (for example, granting an alternate route or conditional fallback when a primary tool is unavailable). This failure class recurred across two projects (`#3672`, `#3845`, `#3846`). Placing the rule only in `plugins/crew/skills/axioms/SKILL.md` leaves it undelivered at session start because `SKILL.md` lacks `trigger: always_on` and loads only on demand (`#3848` map check). Meanwhile, `wf-qa` lost its `craft` quality bar for agent-facing instruction text in `9ba0d3cc5` (`#3847`).

**Goal and principles served** (`specs/VISION.md`): _Fail fast_, _Right work, done well_, _Subtract before adding_, _General, never specific_, and _Nothing certifies itself_.

**Classification**: **axiom**. Moving the two rule lines into `plugins/crew/skills/axioms/closure.md` modifies an always-on universal axiom file (`plugins/crew/skills/axioms/*.md` other than `SKILL.md`).

## Considered Options (Regulatory Pyramid Options Pass)

1. **Change nothing**: Leave the two lines in on-demand `plugins/crew/skills/axioms/SKILL.md`.
2. **Inject via `plugins/crew/CORE.md` (Instructions, SessionStart hook)**: Place the lines in `CORE.md`, which `session_start` injects. Violates `specs/agents/startup-core-routing.md` ("Does not repeat axiom bodies") and relies on a hook rather than native client rule loading.
3. **Mark `plugins/crew/skills/axioms/SKILL.md` `trigger: always_on` (Instructions)**: Causes `build/axioms.py` to emit `rules/SKILL.md`, mixing skill-index instructions into every session's rules.
4. **Place the lines in `plugins/crew/skills/axioms/closure.md` (`trigger: always_on`) and remove the duplicate from `SKILL.md` (Axiom + Process)**: `closure` defines valid sources of authority; adding the lines there delivers them at session start via native client rules alongside `wf-rbg` _vires_ (`ADR-0012`) and `wf-qa` `craft` review.
5. **Mechanical / structural content check**: Add a hook or linter blocking fallback phrases in instruction files. Violates `specs/enforcement/enforcement.md` ("No blocking on mechanical matches of free text") and `judgment-non-delegable`.

## Delivery and Leakage Check

- **Audience**: Every agent session in every project (main sessions, subagents, container workers).
- **Delivery**:
  - `build/axioms.py` (`load_always_on_axioms`) selects `plugins/crew/skills/axioms/*.md` with `trigger: always_on` (**read**: `build/axioms.py:19-52`).
  - `agy`: `build/clients/agy.py:73-80` copies `always_on` files to `rules/<source_file>` (**read**); container sessions load `~/.gemini/config/plugins/crew/rules/closure.md` into `<user_rules>` at start (**observed**).
  - `claude`: `build/clients/claude.py:61-72` copies `always_on` files to `rules/<source_file>` and writes `axioms.jsonl` (**read**); synced plugin `rules/closure.md` and `axioms.jsonl` exist in the container (**observed**); Claude Code loads plugin `rules/*.md` into sessions (**inferred**, pending container field test).
  - `openclaw`: `build/clients/openclaw.py:46-48` writes `always_on` axioms to `axioms.jsonl` (**read**).
- **Leakage**: None. Every session reached is an agent session, and universal axioms bind every agent.
- **Placement**: `plugins/crew/skills/axioms/closure.md` (`trigger: always_on`). It reaches the whole audience across all clients and container workers with zero leakage, whereas `SKILL.md` (on-demand) misses sessions that do not load the skill, `SKILL.md` (`always_on`) leaks skill-router text into `rules/`, and `CORE.md` violates `specs/agents/startup-core-routing.md`.

## Decision Outcome

Chosen option: **4 (Place the lines in `closure.md` and remove the duplicate from `SKILL.md`)**, because it delivers the rule to every session at start using the existing always-on axiom mechanism without new files, hooks, or `CORE.md` bloat.

**What would show this decision wrong**: If a container field test shows fresh sessions do not receive `closure.md` at start, or if the added lines cause false-positive `FAIL` verdicts on normal executable code error handling.

### Consequences

- **Good**: Every session receives the _ultra vires_ rule at start across all clients; single source of truth maintained.
- **Bad**: Modifies a universal axiom file, requiring two independent reviews and user approval of the exact wording before merging.

## History

- 2026-12-03: Initial decision record (academicOps `#3845`, `#3846`, `#3847`; recurring `#3672`). Placed the scope lines in `axioms/SKILL.md` and restored `wf-qa` `craft` check (`#3848`). Effect not measured.
- 2026-12-03: Proposed update to move the two approved lines into `closure.md` (`trigger: always_on`) after `#3848` map check showed `SKILL.md` is not injected at session start. Effect not measured.
