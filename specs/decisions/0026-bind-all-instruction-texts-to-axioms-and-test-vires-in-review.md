---
status: "accepted"
date: 2026-12-03
decision-makers: ["framework-architect"]
---

# Bind All Instruction Texts to Axioms and Test Vires in Review

## Context and Problem Statement

Agent-authored subordinate texts--tasks, acceptance criteria, briefs, agent definitions, skills, and workflow templates--can purport to authorise an axiom breach (for example, granting an alternate route or conditional fallback when a primary tool is unavailable). Because `plugins/crew/skills/axioms/SKILL.md` names only "other rules" in its scope section, authors and reviewers treat intermediate texts as valid authority. Meanwhile, `wf-rbg` checks the author's authority to edit a file rather than the _vires_ of what the text grants (recurring `#3672` in `#3846`), `craft` lacks a single-route standard, and `wf-qa` lost its `craft` bar for instruction text in `9ba0d3cc5` (`#3847`).

**Goal and principles served** (`specs/VISION.md`): _Fail fast_, _Right work, done well_, _Subtract before adding_, _General, never specific_, and _Nothing certifies itself_.

**Classification**: **rule** (not **axiom**). Existing axioms (`fail-fast`, `halt-on-failure`) already prohibit alternate routes and instructing another agent to bypass a guard. No universal axiom file (`plugins/crew/skills/axioms/*.md` other than `SKILL.md`) is added, removed, or reworded; `axioms/SKILL.md` clarifies scope across all instruction texts, while `wf-rbg`, `craft`, and `wf-qa` strengthen review and authoring rules.

## Considered Options (Regulatory Pyramid Options Pass)

1. **Change nothing**: Leave `axioms/SKILL.md`, `wf-rbg`, `craft`, and `wf-qa` as-is.
2. **Clarify instructions and strengthen existing process reviews (Instructions + Process)**:
   - Clarify `plugins/crew/skills/axioms/SKILL.md` scope so every text an agent writes or follows takes its authority from the axioms, any line purporting to authorise a breach is _ultra vires_ and void, and authors are bound in what they write for others as in what they do.
   - Add a _vires_ test to `wf-rbg` covering every instruction the work writes or relies on (including task acceptance criteria).
   - Add a single-route, halt-and-report quality standard (no conditional alternate routes) to `craft`, and restore `craft` evaluation for agent-facing instruction text in `wf-qa`.
3. **Add or reword a universal axiom**: Create a new universal axiom in `plugins/crew/skills/axioms/`.
4. **Mechanical / structural content check**: Add a hook or linter blocking fallback phrases in instruction files.

## Decision Outcome

Chosen option: **2 (Clarify instructions and strengthen existing process reviews)**, because it is the lightest intervention on the regulatory pyramid (`specs/enforcement/enforcement.md`) that closes the failure class across `#3845`, `#3846`, `#3847`, and `#3672`. Option 1 leaves the recurring _vires_ blind spot open. Option 3 violates _Subtract before adding_ and `specs/enforcement/enforcement.md` ("A breach of an existing rule is not a new failure class"). Option 4 violates `specs/enforcement/enforcement.md` ("No blocking on mechanical matches of free text") and `judgment-non-delegable`.

**What would show this decision wrong**: If blind `wf-rbg` or `wf-qa` runs on PR #3841's diff fail to flag its Skill-fallback line, or if the _vires_ test produces false-positive `FAIL` verdicts on normal executable code error handling.

### Consequences

- **Good**: Closes the _ultra vires_ authority gap across all subordinate texts without adding hooks, scripts, or new universal axioms; restores `craft` quality review on instruction changes.
- **Bad**: Adds one explicit _vires_ check to `wf-rbg`, one quality standard to `craft`, and `craft` review on instruction-text changes in `wf-qa`.

## History

- 2026-12-03: Initial decision record (academicOps #3845, #3846, #3847; recurring #3672). Effect not measured.
