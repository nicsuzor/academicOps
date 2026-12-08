# Headless Intake Decision Recording and Context

## Context and Problem Statement

Headless intake workflows (email triage and mobile captures) currently classify candidate items using a four-way obligation gate (`noise`, `reference`, `opportunity`, `action`), but they do not require recording an explicit per-candidate disposition in their output, nor do they require prepared `opportunity` decision tasks to include strategic plan fit, sourced context on the people involved, or a sourced quality judgement beyond the extracted ask. Without these, the user cannot tell which candidate emails were evaluated and discarded, and cannot decide on prepared `opportunity` tasks without re-reading raw sources or manually looking up people and strategic alignment.

How should headless intake workflows record candidate dispositions and prepare decision context across all mailboxes and capture sources?

## Classification and Enforcement Level

- **Class:** Rule (adds behavioral obligations to headless intake instructions).
- **Enforcement level:** Instructions only (`.agents/rules/enforcement-changes.md`). Assessing plan fit, people context, and opportunity quality requires qualitative judgment by capable agents; no hooks, scripts, or mechanical checks are warranted.
- **Template gaps on this base branch:** `specs/meta/architectural-decision-records.md`, `specs/enforcement/enforcement.md`, `specs/ENFORCEMENT-MAP.md`, and `specs/enforcement/enforcement-map.md` do not exist on `refactor/slim`; this record follows `plugins/tools/skills/madr/SKILL.md`, `specs/meta/doc-taxonomy.md`, and `.agents/rules/enforcement-changes.md` instead, and documents delivery and leakage inline below.

## Considered Options

- **Option 1: Change nothing.** Leave `plugins/crew/skills/q/SKILL.md` §4 as-is. Rejected: candidate items can be silently skipped without an audit trail, and `opportunity` tasks lack the context needed for a decision.
- **Option 2: Add the rules only to deployment-specific PKB notes/templates.** Rejected: duplicates and fragments the four-way obligation gate already defined in `plugins/crew/skills/q/SKILL.md` §4, failing to fix the governing class across deployments.
- **Option 3: Clarify and extend `plugins/crew/skills/q/SKILL.md` §4 (`Headless Intake`) and point per-mailbox workflow templates to it.** Add explicit per-candidate disposition recording and required decision-context elements (plan fit, people context, quality judgement, recommendation) to `plugins/crew/skills/q/SKILL.md` §4, keeping `status: "review"`, `assignee: "user"`, `classification: "opportunity"` (matching `plugins/crew/skills/library/workflows/wf-reconcile.md`). Update deployment per-mailbox templates and shared triage notes in the PKB to reference `/q` §4 rather than restating the gate.

## Decision Outcome

Chosen option: **"Option 3: Clarify and extend `plugins/crew/skills/q/SKILL.md` §4 (`Headless Intake`) and point per-mailbox workflow templates to it"**, because it fixes the entire class of headless intake in one canonical location (`specs/VISION.md` principles 2–3, Single Source of Truth) without duplicating rules across per-mailbox templates.

### Delivery and Leakage

- **Audience:** Sessions and subagents executing headless intake (email processing and mobile capture) in `crew`-equipped deployments.
- **Delivery paths (read from repo):**
  - `plugins/crew/skills/q/SKILL.md` is built into `dist/crew/skills/q/SKILL.md` via `make build` and installed into client plugin directories; agents load it when invoking `/q` (`crew:q`).
  - Deployment-specific email workflow templates in the PKB currently run inline without invoking `/q`; once updated to point to `/q` §4 (`crew:q` Headless Intake), every email-reading workflow routes through this single rule.
- **Leakage:** None outside `crew` plugin users; `## 4. Headless Intake` is explicitly scoped to headless email and mobile captures, so interactive `/q` asks are unaffected.
- **Placement:** `plugins/crew/skills/q/SKILL.md` §4 already owns the four-way obligation gate and `status: "review"` / `assignee: "user"` contract, reaching all headless intake workflows with zero duplication.

### Consequences

- Good, because every candidate email/capture gets an auditable one-line disposition (`task added`, `existing task updated`, or `no task` with reason) in workflow output.
- Good, because every prepared `opportunity` task gives the user plan fit, sourced people context, a sourced quality judgement, and a reasoned recommendation before surfacing at `status: "review"`.
- Bad, because preparing decision context requires additional PKB/public lookups per `opportunity` candidate.
