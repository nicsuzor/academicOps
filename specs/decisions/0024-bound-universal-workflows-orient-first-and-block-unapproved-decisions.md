---
status: "proposed"
date: 2026-12-02
decision-makers: ["framework-owner"]
---

# Bound Universal Workflows, Orient First, and Block Unapproved Decisions

## Context and Problem Statement

User-level knowledge-base workflows were treated as temporary shadows awaiting wholesale promotion into universal plugin templates and retirement, sending domain- and user-specific conventions toward shared plugin files. Meanwhile, tasks opened without checking settled user rulings first, and an agent-written record marked "Accepted by build team (live on PKB; open for principal review)" drove execution because nothing kept unapproved agent-authored decisions from setting scope or blocking downstream tasks. How should the framework bound what enters universal workflows, ensure orientation on agreed rulings before scoping or acting, and keep unapproved decisions awaiting user review from driving execution?

## Considered Options

- **Option 1: Change nothing.** Keeps the framework free of extra rules, but leaves the projectless knowledge-base tier unnamed as user-level, skips orientation on universal entry paths, and permits hybrid agent-accepted statuses to drive execution.
- **Option 2: Clarify tier naming and ADR `status: proposed` wording only.** Lowers editorial touch, yet leaves orientation out of universal task flows and leaves unapproved user-boundary decisions unwired from downstream prerequisite checks.
- **Option 3: Bound universal admission, embed proportional orientation, and wire user-boundary reviews via `needs` (Recommended).** Separates universal from user-level workflows, scales orientation to tasks that touch strategy or rulings, and uses existing `status: review` (`assignee: user`) and `needs` mechanics without new hooks or templates.
- **Option 4: Ship a dedicated universal orientation template plus a JIT hook or structural prose check.** Enforces orientation and blocks records carrying `"open for principal review"`, at the cost of a new template, unmeasured hook overhead, and prohibited free-text matching.

## Decision Outcome

Chosen option: **Option 3 (proposed for user decision)**, serving [`specs/VISION.md`](../VISION.md) ("Simple wins", "Subtract before adding", "General, never specific", "Authority is what was asked", "Know before changing"). By [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md), Option 3 selects `Instructions` and existing `Process` / graph `needs` wiring over hooks or free-text checks.

1. **Universal-tier admission rule (`Instructions`):**
   - _Tier naming and permanence:_ Name the projectless knowledge-base tier (`project: null`) the **user-level** tier -- permanent defaults across one user's work, never staging copies awaiting promotion or retirement (extending [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) and [`workflow-templates.md`](../../plugins/crew/skills/craft/references/workflow-templates.md); replacing `_PKB_` / `General` in [`library`](../../plugins/bayard/skills/library/SKILL.md), [`reify`](../../plugins/bayard/skills/reify/SKILL.md), and [`specs/workflows/workflow.md`](../workflows/workflow.md)).
   - _Seed directionality:_ Keep `library` `seed` strictly one-way (populating missing universal defaults into `project: null` without overwriting user-level templates or promoting them upstream).
   - _Universal admission boundary:_ Admit a template or edit to the universal library (`plugins/bayard/skills/library/workflows/`) only when the procedure is domain- and user-independent; when user work exposes a generic gap, edit only that generic clause upstream.
2. **Proportional universal orientation (`Instructions`):** Embed orientation into existing entry surfaces rather than adding a new template:
   - _Intake and composition ([`/q`](../../plugins/crew/skills/q/SKILL.md), [`/reify`](../../plugins/bayard/skills/reify/SKILL.md)):_ Inspect the parent chain, project specs/decision records, and recent sibling tasks whenever a task touches scope, strategy, design, policy, or prior rulings (skipping routine single-skill fast paths or supplied-basis asks); take the newest user ruling on conflict and place settled rulings with their status in `## Context` ([`specs/enforcement/task-contract.md`](../enforcement/task-contract.md)).
   - _Runtime entry ([`/pull`](../../plugins/crew/skills/pull/SKILL.md)):_ Read `## Context` and authoritative project records before acting and halt rather than contradicting an agreed ruling (alongside ADR-0019 decision-record orientation, and clarifying in [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md) that `wf-task-base` applies only when selected).
3. **Block unapproved agent-authored decisions at user boundaries (`Instructions` + existing `Process` / graph `needs`):**
   - _Status discipline:_ Restrict agent-authored records in [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md) to `status: proposed`, forbid hybrid status strings (such as `"Accepted ... (open for principal review)"`), and reserve `status: accepted` for cited user rulings (aligned with [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) and [`closure`](../../plugins/crew/skills/axioms/closure.md)).
   - _User-boundary blocking:_ Record the prepared recommendation on a `status: review` (`assignee: user`) task and wire dependent downstream tasks with `needs` prerequisites whenever a decision crosses `exercise-authority` Exceptions 1-4, requires pre-build user approval (such as axiom changes, user-level rules, or new mechanical enforcement per [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md)), or lacks user direction -- preserving agent execution authority on directed design and repository-rule work ([`default-planning.md`](../workflows/default-planning.md), [`naming-and-decisions.md`](../meta/naming-and-decisions.md)).
   - _Composition and review reliance:_ Rely on [`closure`](../../plugins/crew/skills/axioms/closure.md) so composition and review treat any unapproved `proposed` record as non-authoritative.

**What would show this choice wrong:** If, after adoption across sessions, agents still push user-specific workflows into universal templates, scope work from unapproved `proposed` decision records, or dispatch downstream work before a required user-boundary ruling clears, escalating to a structural check blocking execution tasks linked to `proposed` records would be warranted.

### Consequences

- Good, because user-level workflows stay permanent and universal templates stay generic without duplicating or retiring personal templates.
- Good, because proportional orientation uses existing intake, composition, and `## Context` surfaces without adding another template or unconditional lookup cost.
- Good, because blocking unapproved decisions uses native `needs` edges and `status: review` (`assignee: user`) only at real user boundaries without eroding agent execution authority.
- Bad, because until the listed meta-specs, skills, and workflow templates are updated after user approval, compliance rests on `closure` and this record stays `proposed`.

## History

- 2026-12-02: Proposed universal-tier admission rule, proportional orientation placement, and `needs`-wired user-boundary blocking for unapproved `proposed` decisions following wholesale promotion attempts and execution from an unapproved agent-authored record (the user, 2026-12-02). Awaiting user ruling; effect not measured.
