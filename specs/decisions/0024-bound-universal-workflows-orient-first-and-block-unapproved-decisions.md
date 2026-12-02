---
status: "proposed"
date: 2026-12-02
decision-makers: ["framework-owner"]
---

# Bound Universal Workflows, Orient First, and Block Unapproved Decisions

## Context and Problem Statement

User-level knowledge-base workflows were treated as temporary shadows awaiting wholesale promotion into universal plugin templates and retirement, sending domain- and user-specific conventions toward shared plugin files. Meanwhile, tasks opened without checking settled user rulings first, and an agent-written record marked "Accepted by build team (live on PKB; open for principal review)" drove execution because nothing kept unapproved agent-authored decisions from setting scope or blocking downstream tasks. How should the framework bound what enters universal workflows, ensure orientation on agreed rulings before scoping or acting, and keep unapproved decisions awaiting user review from driving execution?

## Considered Options

- **Option 1: Change nothing.** Rely on existing `closure`, ADR-0019, and tier wording without an explicit universal admission boundary, proportional orientation, or `status: proposed` discipline.
- **Option 2: Clarify tier naming and ADR `status: proposed` wording only.** Rename tier 2 to `user-level` and restrict agent-authored ADR status to `proposed` without embedding proportional orientation into intake, composition, and execution or tying user-boundary holds to `needs` prerequisites.
- **Option 3: Bound universal admission, embed proportional orientation across intake/composition/execution, and pair `status: proposed` discipline with `needs`-wired `status: review` tasks at user boundaries (Recommended).** Applies `Instructions` and existing `Process` / graph `needs` prerequisites (`specs/enforcement/enforcement.md`) without adding a new template, hook, or user approval holds on directed work.
- **Option 4: Ship a separate universal orientation template plus a JIT hook or structural prose check.** Add a dedicated universal orientation template alongside a hook reminder or server check blocking claims or records containing `"open for principal review"`.

## Decision Outcome

Chosen option: **Option 3 (proposed for user decision)**, serving [`specs/VISION.md`](../VISION.md) ("Simple wins", "Subtract before adding", "General, never specific", "Authority is what was asked", "Know before changing") and [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md).

1. **Universal-tier admission rule (`Instructions`):** Extending [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) and `plugins/crew/skills/craft/references/workflow-templates.md`, name the projectless knowledge-base tier (`project: null`) the **user-level** tier across `library` (`plugins/bayard/skills/library/SKILL.md`), `reify` (`plugins/bayard/skills/reify/SKILL.md`), and [`specs/workflows/workflow.md`](../workflows/workflow.md) (replacing `_PKB_` / `General`). User-level templates are permanent defaults across one user's work, never staging copies awaiting promotion or retirement; `library` `seed` copies missing universal defaults into `project: null` without overwriting user-level templates and never promotes user-level templates upstream. Universal templates (`plugins/bayard/skills/library/workflows/`) admit only domain- and user-independent procedures; when user work exposes a genuine generic gap, edit only that generic clause upstream.
2. **Proportional universal orientation (`Instructions`):** Embed orientation into existing intake, composition, and runtime entry surfaces rather than adding a separate template (Option 4) or misclaiming that one base template reaches every task:
   - At intake and composition (`/q` and `/reify`), proportionally when tasks touch scope, strategy, design, policy, or prior rulings (skipping routine single-skill fast paths or asks whose basis is already supplied), inspect parent chain, project specs/decision records, and recent sibling tasks, take the newest user ruling on conflict, and place the settled rulings and status in the existing `## Context` section (`specs/enforcement/task-contract.md`).
   - At runtime entry (`/pull`, alongside existing ADR-0019 decision-record orientation and reconciling `wf-task-base`'s base-coverage scope in `plugins/bayard/skills/library/workflows/wf-task-base.md`), read `## Context` and authoritative project records before acting and halt rather than contradicting an agreed ruling. Non-authority of unapproved records rests on `closure` without restating it across files.
3. **Block unapproved agent-authored decisions at user boundaries (`Instructions` + existing `Process` / graph `needs`):**
   - _Escalation options pass (`enforcement.md`):_ Use `Instructions` and existing `needs` wiring on `status: review` (`assignee: user`) tasks before any JIT hook or structural prose check (Option 4), avoiding unmeasured hook overhead and prohibited free-text matching.
   - Restrict agent-authored records in [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md) to `status: proposed`, forbid hybrid status strings (such as `"Accepted ... (open for principal review)"`), and reserve `status: accepted` for cited user rulings (aligned with [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) and the pending `closure` clarification).
   - Strictly where a decision crosses `exercise-authority` Exceptions 1-4, requires axiom/rule-level user approval, or lacks user direction (preserving agent authority to decide and execute user-directed design/implementation work without pre-build holds per [`specs/workflows/default-planning.md`](../workflows/default-planning.md) and [`specs/meta/naming-and-decisions.md`](../meta/naming-and-decisions.md)), close the existing gap by recording the recommendation on a `status: review` (`assignee: user`) task and wiring dependent tasks with `needs` prerequisites against it so dispatch and reconciliation hold them until the user rules. Composition and review stages rely on `closure` to treat unapproved `proposed` records as non-authoritative without restating `closure`.

**What would show this choice wrong:** If, after adoption across sessions, agents still push user-specific workflows into universal templates, scope work from unapproved `proposed` decision records, or dispatch downstream work before a required user-boundary ruling clears, escalating to a structural check blocking execution tasks linked to `proposed` records would be warranted.

### Consequences

- Good, because user-level workflows stay permanent and universal templates stay generic without duplicating or retiring personal templates.
- Good, because proportional orientation uses existing intake, composition, and `## Context` surfaces without adding another template or unconditional MCP lookup cost.
- Good, because blocking unapproved decisions uses native `needs` edges and `status: review` (`assignee: user`) only at real user boundaries without eroding agent execution authority.
- Bad, because until `architectural-decision-records.md`, `doc-taxonomy.md`, `library`, `reify`, `q`, `pull`, `workflow.md`, and `wf-task-base` are updated after user approval, compliance rests on `closure` and this record stays `proposed`.

## History

- 2026-12-02: Proposed universal-tier admission rule, proportional orientation placement, and `needs`-wired user-boundary blocking for unapproved `proposed` decisions following wholesale promotion attempts and execution from an unapproved agent-authored record (the user, 2026-12-02). Awaiting user ruling; effect not measured.
