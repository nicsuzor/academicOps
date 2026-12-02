---
status: "proposed"
date: 2026-12-02
decision-makers: ["framework-owner"]
---

# Bound Universal Workflows, Orient First, and Block Unapproved Decisions

## Context and Problem Statement

User-level knowledge-base workflows were treated as temporary shadows awaiting wholesale promotion into universal plugin templates and retirement, shipping domain- and user-specific conventions toward shared plugin files. Meanwhile, tasks scoped work without checking settled rulings first, and an agent-written record marked "Accepted by build team (live on PKB; open for principal review)" drove execution because nothing kept unapproved decisions from setting scope or blocking downstream tasks. How should the framework bound what enters universal workflows, require orientation on agreed rulings before scoping or acting, and keep decisions awaiting user review from driving execution?

## Considered Options

- **Option 1: Change nothing.** Leave tier descriptions without an explicit universal admission rule, keep orientation only in user-level templates, and rely on existing `closure` wording and the ADR spec as written.
- **Option 2: Clarify existing text only.** Clarify tier permanence in `library` / `specs/workflows/workflow.md` and restrict agent-authored ADR status to `proposed` without adding universal orientation to `wf-task-base` and `reify` or graph-level `needs` blocking on review tasks.
- **Option 3: Bound universal admission, embed orientation in universal entry surfaces, and block unapproved decisions via `proposed` status plus `needs`-wired user review tasks (Recommended).** Use `Instructions` and existing `Process` / graph `needs` prerequisites without adding a new template or hook.
- **Option 4: Ship a separate universal orientation template plus a JIT hook or mechanical gate.** Add a dedicated universal orientation template alongside a hook warning or mechanical check blocking claims or prose matching `"open for principal review"`.

## Decision Outcome

Chosen option: **Option 3 (proposed for user decision)**, serving [`specs/VISION.md`](../VISION.md) ("Simple wins", "Subtract before adding", "General, never specific", "Authority is what was asked", "Know before changing") and the escalation rules in [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md).

1. **Universal-tier admission rule (`Instructions`):** Name the projectless knowledge-base tier (`project: null`) the **user-level** tier -- permanent workflows applying across one user's work, never staging copies awaiting promotion or retirement. Admit a template or edit to the universal tier (`plugins/bayard/skills/library/workflows/`, `library`, and `specs/workflows/workflow.md`) only when the procedure is generic across users, domains, and projects and carries no personal, venue, pipeline, or formatting conventions. User-level workflows remain in the user-level tier and override universal slugs when needed; when user work reveals a genuine generic gap, edit only that generic clause upstream.
2. **Universal orientation step (`Instructions`):** Embed orientation into the two universal surfaces every task passes through rather than adding a separate template (Option 4):
   - In `reify` (`plugins/bayard/skills/reify/SKILL.md`): before scoping or selecting templates, orient on parent chain, project strategy/specs, decision records, and recent sibling tasks; treat only user-ruled decisions as agreed (never `proposed`, draft, or agent-accepted records), take the newest user ruling on conflict, and write the settled agreed basis into the task body.
   - In `wf-task-base` (`plugins/bayard/skills/library/workflows/wf-task-base.md`): read the stated agreed basis and authoritative repository records before acting, treat only user-approved rulings as settled, and halt rather than relying on an unapproved decision or contradicting an agreed one.
3. **Block execution on `"open for principal review"` decisions (`Instructions` + existing `Process` / graph `needs`):**
   - _Escalation options pass (`enforcement.md`):_ Apply `Instructions` and existing `Process` / graph `needs` wiring before any JIT hook or mechanical gate (Option 4), avoiding unmeasured hook cost and prohibited free-text matching on phrases such as `"open for principal review"`.
   - Restrict agent-authored decision records in [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md) to `status: proposed` (forbidding hybrid `"Accepted ... (open for principal review)"` labels and reserving `status: accepted` for cited user rulings), aligned with [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) and the pending `closure` clarification.
   - When an unapproved decision gates downstream work, place its prepared recommendation on a knowledge-base task at `status: review` assigned to `user` (unifying legacy user-name aliases) so it surfaces in the user's review queue, and wire dependent execution or retirement tasks with `needs` prerequisites against that review task so dispatch and reconciliation hold them until the user rules. At composition and review (`reify`, `wf-rbg`, `wf-strategic-fit`), treat any record lacking user acceptance as non-authoritative.

**What would show this choice wrong:** If, after adoption across sessions, agents still push user-specific workflows into universal templates, scope work from `proposed` or `"open for principal review"` records, or dispatch downstream tasks before user rulings clear, escalating to a structural check blocking execution tasks linked to `proposed` records would be warranted.

### Consequences

- Good, because user-level workflows remain permanent and universal templates stay generic without duplicating or retiring personal templates.
- Good, because orientation reaches every composed and executed task through existing base surfaces without adding another template or always-loaded rule bloat.
- Good, because blocking unapproved decisions uses native `needs` edges and the existing user-review surface rather than bespoke hooks or prose-matching guards.
- Bad, because until `architectural-decision-records.md`, `doc-taxonomy.md`, `library`, `reify`, `workflow.md`, and `wf-task-base` are updated after user approval, compliance rests on existing `closure` rules and this record stays `proposed`.

## History

- 2026-12-02: Proposed universal-tier admission rule, universal orientation placement, and blocking mechanism for decisions awaiting user review following wholesale promotion attempts and execution from an agent-accepted record (the user, 2026-12-02). Awaiting user ruling; effect not measured.
