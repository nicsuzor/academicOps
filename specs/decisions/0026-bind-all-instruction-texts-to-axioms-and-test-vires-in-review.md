---
status: "accepted"
date: 2026-12-03
decision-makers: ["framework-architect"]
---

# Bind All Instruction Texts to Axioms and Restore Craft Review

## Context and Problem Statement

Agent-authored subordinate texts--tasks, acceptance criteria, briefs, agent definitions, skills, and workflow templates--can purport to authorise an axiom breach (for example, granting an alternate route or conditional fallback when a primary tool is unavailable). Because `plugins/crew/skills/axioms/SKILL.md` names only "other rules" in its scope section, authors and reviewers treat intermediate texts as valid authority (`#3845`, `#3846`). Meanwhile, `wf-qa` lost its `craft` quality bar for agent-facing instruction text in `9ba0d3cc5` (`#3847`). (The corresponding changes to compliance review `wf-rbg` and the `craft` single-route standard are recorded in [ADR-0012](0012-audit-deletions-as-well-as-additions-in-compliance-review.md).)

**Goal and principles served** (`specs/VISION.md`): _Fail fast_, _Right work, done well_, _Subtract before adding_, _General, never specific_, and _Nothing certifies itself_.

**Classification**: **rule** (not **axiom**). Existing axioms (`fail-fast`, `halt-on-failure`) already prohibit alternate routes and instructing another agent to bypass a guard. No universal axiom file (`plugins/crew/skills/axioms/*.md` other than `SKILL.md`) is added, removed, or reworded; `axioms/SKILL.md` clarifies scope across all instruction texts, and `wf-qa` restores `craft` evaluation for agent-facing instruction text.

## Considered Options (Regulatory Pyramid Options Pass)

1. **Change nothing**: Leave `axioms/SKILL.md` and `wf-qa` as-is.
2. **Clarify instructions and restore existing process review (Instructions + Process)**:
   - Clarify `plugins/crew/skills/axioms/SKILL.md` scope so every text an agent writes or follows takes its authority from the axioms, any line purporting to authorise a breach is _ultra vires_ and void, and authors are bound in what they write for others as in what they do.
   - Restore `craft` evaluation for agent-facing instruction text in `wf-qa` (paired with the _vires_ test in `wf-rbg` and single-route standard in `craft` under [ADR-0012](0012-audit-deletions-as-well-as-additions-in-compliance-review.md)).
3. **Add or reword a universal axiom**: Create a new universal axiom in `plugins/crew/skills/axioms/`.
4. **Mechanical / structural content check**: Add a hook or linter blocking fallback phrases in instruction files.

## Decision Outcome

Chosen option: **2 (Clarify instructions and restore existing process review)**, because it is the lightest intervention on the regulatory pyramid (`specs/enforcement/enforcement.md`) that closes the failure class across `#3845`, `#3846`, `#3847`, and `#3672`. Option 1 leaves the scope ambiguity and `wf-qa` regression open. Option 3 violates _Subtract before adding_ and `specs/enforcement/enforcement.md` ("A breach of an existing rule is not a new failure class"). Option 4 violates `specs/enforcement/enforcement.md` ("No blocking on mechanical matches of free text") and `judgment-non-delegable`.

Note on delivery: `plugins/crew/skills/axioms/SKILL.md` does not carry `trigger: always_on`, so `build/axioms.py` ships it as an on-demand skill rather than auto-injecting it into every session's rules. The `wf-rbg` _vires_ test ([ADR-0012](0012-audit-deletions-as-well-as-additions-in-compliance-review.md)) and `wf-qa` `craft` check carry the enforcement load at review time.

**What would show this decision wrong**: If blind `wf-rbg` or `wf-qa` runs on PR #3841's diff fail to flag its Skill-fallback line, or if the _vires_ test produces false-positive `FAIL` verdicts on normal executable code error handling.

### Consequences

- **Good**: Closes the _ultra vires_ authority gap across all subordinate texts without adding hooks, scripts, or new universal axioms; restores `craft` quality review on instruction changes.
- **Bad**: `axioms/SKILL.md` loads on demand rather than in every session, so enforcement relies on review (`wf-rbg` and `wf-qa`) when authors omit reading the skill.

## History

- 2026-12-03: Initial decision record (academicOps #3845, #3846, #3847; recurring #3672). Narrowed to `axioms/SKILL.md` scope and `wf-qa` `craft` restoration; `wf-rbg` _vires_ and `craft` single-route updates folded into ADR-0012 (academicOps #3848). Effect not measured.
