# Reverse-Reify Mid-Flight Asks, Enforce Actionable Single-Session Cuts, and Review Task Plans Before Minting

## Context and Problem Statement

Four structural defects recur when agents create tracked tasks (whether in the personal knowledge base or in repository GitHub Issues):

1. **Unanchored mid-flight asks**: When an ask enters after initial work already happened (for example, "review this proposal" or "ship this draft"), intake and composition place a single leaf task with no governing parent objective and without checking whether the parent's backbone workflow required earlier stages (such as competing options, classification, or delivery-and-leakage analysis) before the requested stage.
2. **Retroactive closed stubs**: Agents sometimes mint and immediately close stub tasks to represent research or drafting already finished in the current session, cluttering the tracker instead of linking committed artifact pointers on the parent and first open task.
3. **Unactionable and over-split tasks**: Task plans create placeholder tasks that only wait on human replies, external access, or approval (or "present reviewed plan for decision" tasks), pre-mint post-fork implementation tasks before an unresolved decision fork settles, or split work one executor can finish in one session on one surface into separate sibling issues. Review tasks also drift into promising downstream task spawning that belongs to the dispatcher rather than the reviewer.
4. **Unreviewed tracker writes**: Task-creating workflows write directly to the PKB or GitHub Issues without an independent in-session check of the proposed task plan before minting, so tracker defects are discovered only after the graph is already populated.

Observed failure baseline (2026-12-22 audit of 67 newly created GitHub Issues across 10 repositories): in a 5-issue mid-flight proposal review tree, 1 issue was an unactionable post-fork wait placeholder, 1 was an unnecessary retroactive closed stub for work already finished in-session, 1 review issue assigned downstream task-spawning to the reviewer, and initial un-reversed intake missed the governing parent objective and upstream option/delivery-leakage stage. Across all 67 issues, 14 to 18 open issues (21% to 27%; 15 to 19 items, 22% to 28%, including the closed stub) were over-split same-session/same-surface siblings or unactionable placeholders.

### Goal, Principles, and Classification

- **Goal**: Ensure every task-creating workflow (across personal knowledge-base tasks and software-repository GitHub Issues) places mid-flight asks under a governing parent with any missed upstream backbone stages reconstructed, keeps tasks actionable and consolidated to single-session units stopping dependent branches at unresolved forks, and obtains one independent in-session review of the proposed task plan before writing to the tracker.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **Rule / Mechanism** (adds workflow-level rules and one in-session pre-mint independent review gate per tracker-write batch; zero universal axiom changes under `plugins/crew/rules/`).
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**: Lightest-first intervention using instructions and an in-session agent review gate rather than mechanical hooks or prose-parsing validators, justified by the 2026-12-22 67-issue failure baseline above. Mechanical DAG/body validators cannot judge whether a draft satisfies upstream strategic invariants or whether two work items belong in one session, and fail `Agents judge; mechanisms deliver`.
  - **Trigger**: Task-intake, objective-decomposition, workflow-composition, task-creating universal workflow, and `/craft` instructions whenever a tracker-write batch is prepared.
  - **Surface**: `plugins/crew/agents/{pauli,bayard}.md`, `plugins/crew/skills/{q,decompose,reify,dump}/SKILL.md`, `plugins/crew/skills/library/workflows/wf-{deliberate,reconcile,research-output}.md`, `plugins/tools/skills/craft/SKILL.md`, `plugins/tools/skills/craft/references/workflow-templates.md`, `SURFACE-INIT.md`, and `plugins/crew/README.md`.
  - **Scope**: Creation of tracked PKB tasks and GitHub Issues across personal/academic and software-repository work, with zero changes to universal axioms (`plugins/crew/rules/`) and zero mechanical prose-parsing hooks.

## Considered Options

- **Option 1: Change nothing** -- Leaves mid-flight asks unanchored, keeps waiting/post-fork placeholders and over-split siblings entering trackers, and relies on manual user audits after creation.
- **Option 2: Clarify intake prose without a pre-mint plan review** -- Improves single-file guidance but leaves no independent check before writes land, failing `Nothing certifies itself` for the exact class of planning errors documented in the 2026-12-22 baseline.
- **Option 3: Add mechanical task-body or DAG validation hooks** -- Attempts to enforce actionability, session sizing, and upstream stage completeness with deterministic scripts or hooks, violating `Agents judge; mechanisms deliver` and missing semantic defects.
- **Option 4: Reverse-reify mid-flight asks, enforce actionable single-session cuts, align `/craft`, and require one independent in-session task-plan review per mint batch (chosen)** -- Encodes consistent placement, Reverse Reify, consolidation, dependent-branch stop-at-fork, and single pre-mint review rules across intake, decomposition, composition, task-creating universal workflows, `/craft`, and `SURFACE-INIT.md`, with zero mechanical hooks and zero universal axiom changes.

## Decision Outcome

Chosen: **Option 4**.

### Core Design Rules

- **Tracker boundary and native graph edges**: Personal and academic tasks -- and whole-framework auditing, which is the owner's own knowledge-base work -- live in the personal knowledge base (`parent`, `depends_on`/`needs`, parent-only `serves`). Software work completes in its owning repository's GitHub issue (using native GraphQL `addSubIssue` and `addBlockedBy` edges for software-repository tasks, bugs, and parked backlogs); GitHub issues are the audit's output once the solution is determined. Stage cross-cutting or pre-approval deliberations in a private repository before minting scrubbed public-repository issues (respecting `data-boundaries`).
- **Reverse Reify for mid-flight asks and role separation (`0007`)**: Never mint an unanchored downstream leaf task. Intake (`pauli`, `/q`), decomposition (`/decompose`), and planning coordinators perform artifact reconnaissance strictly when Reverse-Reifying a mid-flight ask claiming upstream stages are already complete (fresh intake stops after duplicate, parent, and rule-conflict search with outcome-level `## Ask`, `## Goal`, `## Acceptance`, `## Output`, and `## Pointers` -- no primary-file pre-solving; composition follows placement). On mid-flight asks, they locate or reconstruct the governing parent objective, separate the **parent backbone workflow** (governing the objective end to end) from **child leaf workflows** (filling individual stages), and insert open prerequisite tasks for any unmet upstream invariants before the requested downstream task. `bayard` (`/reify`) stays strictly workflow-only per `specs/decisions/0007-template-only-workflow-composition.md` (zero subject file reads or commands): it pairs parent backbone and child leaf `type: workflow` definitions, orders caller-flagged unmet upstream stages before the requested stage up to the next unresolved fork, and places caller-supplied durable artifact pointers into `## Context` or `## Pointers`. Record already-completed work as committed artifact pointers -- never mint retroactive closed stub tasks.
- **Actionable single-session consolidation and dependent-branch stop-at-fork**:
  - Fold steps one executor finishes in one session on one surface (same repository, branch, and privilege boundary) into checklist subtasks inside one task. Split into separate tasks only across distinct repositories, privilege or host boundaries, author versus independent reviewer (`specs/VISION.md` Principle 9), empirical `probe` blockers, or multi-session scope.
  - Stop task expansion **on the dependent branch** at unresolved decision forks, external waits, or reserved-action approval gates (`exercise-authority`), while letting independent non-dependent work proceed. Never create tasks or acceptance items that only wait on replies, access, or approval, never create "present reviewed plan for decision" placeholders, and never pre-mint post-fork implementation tasks before the decision settles. Record any reserved decision on the task preparing or hitting the gate (or on the governing parent when planning stops before any child task runs) as `exercise-authority` directs.
  - Promise only executor deliverables: review tasks end at emitting and recording the grounded verdict (`PASS`, `REVISE`, or `FAIL`); the dispatcher owns routing any `REVISE` round and spawning follow-on tasks.
- **One independent in-session task-plan review per multi-item batch or mid-flight tree**: Run **one** independent in-session review of the assembled task plan right before calling task or issue creation tools for batches of `>= 2` tasks/issues or mid-flight Reverse Reify trees (never minting a tracker task to review a task plan, preventing infinite recursion).
  - `/q` (or `pauli`) writes intake sections only (preserving `## Ask`) and runs the single in-session plan review before writing a batch or mid-flight tree. Every task it creates carries no steps until `bayard` composes them onto it after placement, and it reports each as needing that before dispatch, because the server may already mark the task ready ([ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md)).
  - Callers routing creation through `/q` (such as reconciliation) rely on `/q`'s pre-mint review rather than duplicating it beforehand.
  - `/decompose` callers and direct initiative decomposers run the single review once on the assembled batch before writing, and `/decompose` reports the nodes it mints as needing composition the same way. `/reify` creates no tasks, so it runs none.
  - Depth scales with plan size (a focused check for small batches; a full DAG, stage, and consolidation audit for multi-task trees or sweep batches). Check: (a) right tracker and privacy boundary, (b) governing parent and any missed Reverse Reify upstream stages (zero retroactive closed stubs), (c) same-session/same-surface steps folded into checklists rather than over-split siblings, and (d) every task immediately actionable or cleanly blocked by an actionable agent task, with zero waiting or post-fork placeholders. Revise the plan until it passes before writing. Single atomic fresh-intake captures and `/dump`'s single retroactive `done` wrap-up record are exempt.

### Scope of Changes in This Repository

- **Intake**: `plugins/crew/agents/pauli.md` (narrowing its state-changing command ban to permit GitHub Issue and GraphQL tracker mutations while keeping project code execution, craft judging, and local log reads banned) and `plugins/crew/skills/q/SKILL.md` (removing its MCP-and-`Skill` `allowed-tools` restriction, which excluded shell/`gh` CLI and subagent review dispatch, so `/q` covers GitHub Issues and pre-mint plan review).
- **Decomposition**: `plugins/crew/skills/decompose/SKILL.md`.
- **Workflow composition (`0007`-compliant)**: `plugins/crew/agents/bayard.md` and `plugins/crew/skills/reify/SKILL.md` (composing onto placed tasks up to the next unresolved fork and describing any further task for `/q` to create, never creating tasks itself, keeping `bayard` strictly workflow-only with zero subject investigation, and carrying caller-supplied committed upstream artifact pointers into `## Context` / `## Pointers` without line-level micro-management in `## Instructions`).
- **Task-creating universal workflows and session exit**: `plugins/crew/skills/library/workflows/wf-deliberate.md`, `plugins/crew/skills/library/workflows/wf-reconcile.md`, `plugins/crew/skills/library/workflows/wf-research-output.md`, and `plugins/crew/skills/dump/SKILL.md`.
- **Authoring standard alignment**: `plugins/tools/skills/craft/SKILL.md` (Principle 7) and `plugins/tools/skills/craft/references/workflow-templates.md` (`Headless execution and approval boundaries`), removing the conflicting instruction to pre-mint blocked post-decision `needs` tasks (and `partial` release wording) in favor of stopping only the dependent branch and recording reserved decisions per `exercise-authority`.
- **Non-plugin intake and component docs**: `SURFACE-INIT.md` (`## MCP Discovery and Intake Boundary`, noting pasted non-subagent surfaces file raw `inbox` intake asks reviewed before composition/dispatch) and `plugins/crew/README.md` (`pauli` and `q` rows updated for PKB and GitHub Issues).

### Explicit Exclusions

- Review-execution templates (the review workflows under `plugins/crew/skills/library/workflows/`) and `specs/FRAMEWORK-CHANGE.md`: reviewers emit verdicts only; dispatchers route `REVISE` follow-on tasks.
- Worker execution and dispatch docs (`plugins/crew/skills/pull/SKILL.md` and deployment dispatch rules): handled separately in dispatch instructions.
- Legacy CI workflow `.github/workflows/issue-sweep.yml`: references a removed triage skill path (`${{ github.workspace }}/_aops/.agents/skills/triage/SKILL.md`) and writes repository task files directly without crew skills; tracked separately for retirement/repoint and out of scope here.
- Universal axioms under `plugins/crew/rules/`: unchanged.
- Personal workflows stored in the user's PKB: updated separately in the live PKB store outside this repository.

### Delivery, Leakage, and Placement Review

- **Audience**: Task-intake agents (`pauli`, `/q`), objective decomposers (`/decompose`), workflow composers (`bayard`, `/reify`), coordinators running deliberation/reconciliation/research-output workflows, session-exit agents running `/dump`, instruction/workflow authors using `/craft`, and non-plugin pasted surfaces using `SURFACE-INIT.md`.
- **Delivery**:
  - `plugins/crew/agents/{pauli,bayard}.md`, `plugins/crew/skills/{q,decompose,reify,dump}/SKILL.md`, `plugins/tools/skills/craft/SKILL.md`, `plugins/tools/skills/craft/references/workflow-templates.md`, and `plugins/crew/README.md`: `read` in full on `origin/rc/v2`; delivery to sessions is `inferred` via plugin build and install (`specs/decisions/0005-biodynamic-minimal-instructions.md`) after `rc/v2` publishes and installs refresh.
  - `plugins/crew/skills/library/workflows/wf-{deliberate,reconcile,research-output}.md`: `read` in full on `origin/rc/v2`; ship inside the `crew` plugin bundle and serve as canonical `universal` `type: workflow` seeds for deployments syncing universal workflows into their configured workflow store (`observed`: the live PKB workflow store holds `personal` workflows updated separately and zero separate copies of `wf-{deliberate,reconcile,research-output}`).
  - `SURFACE-INIT.md`: `read` in full on `origin/rc/v2`; external paste/sync into non-plugin surfaces is `inferred`.
  - `.github/workflows/issue-sweep.yml`: `read` directly (`lines 145-190`); explicitly excluded as a broken legacy workflow pending separate retirement/repoint.
  - External `pkb://guides/{capture,task-graph}`: live in the external PKB server repository (`inferred`, already aligned on forbidding waiting tasks).
- **Leakage**:
  - **Non-audience session reach (`specs/FRAMEWORK-CHANGE.md` Step 5)**: skill and agent frontmatter `description` routers load on crew sessions even on non-minting turns, and `plugins/crew/agents/pauli.md`, `plugins/crew/agents/bayard.md`, `plugins/crew/skills/dump/SKILL.md`, `craft`, and `SURFACE-INIT.md` load on non-minting lookup, in-session composition, authoring, or wrap-up turns (`inferred`). Detailed Reverse Reify and pre-mint review obligations stay inside task-minting sections rather than `plugins/crew/rules/` to minimize non-audience weight.
  - **Public/private data-boundary leakage (`data-boundaries`)**: `None`. No private repository names, personal names, hostnames, private domains, deployment-only agent names, model codenames, or PKB/task/session/verdict IDs appear in this record or in the edited plugin files.
- **Placement**: Putting Reverse Reify, actionability, and single-batch pre-mint plan review rules directly in intake, decomposition, composition, task-creating workflows, `/craft`, and `SURFACE-INIT.md` reaches the exact sessions that mint or author tasks without bloating ambient startup rules in `plugins/crew/rules/` for non-minting workers. Keeping `bayard` workflow-only preserves `0007`, and running one review per tracker-write batch prevents both recursive review tasks and duplicate serial reviews.

### Consequences

- Good: Mid-flight asks land anchored under a governing parent with missing upstream backbone stages caught before review or build tasks run.
- Good: Trackers stop accumulating retroactive closed stubs, waiting placeholders, unapproved post-fork tasks, and over-split same-session siblings.
- Good: `/craft`, `exercise-authority`, `0007`, and `0008` stay mutually consistent with dependent-branch stopping and zero pre-minted post-fork tasks.
- Good: One in-session pre-mint review per tracker-write batch scales proportionally to plan size without infinite recursion or duplicate reviews across placement and composition.
- Bad: Every task-creating batch pays the modest latency and token cost of one fresh in-session review before writing to the tracker.
- Bad: Enforcement remains judgment-based rather than mechanically blocked at API write time; direct ad-hoc calls bypassing `/q`, `/decompose`, and these workflows remain possible unless corrected at review.
- Bad: Removing `allowed-tools` from `plugins/crew/skills/q/SKILL.md` (which previously restricted `/q` to MCP tools and `Skill`, excluding shell/`gh` CLI and subagent review dispatch) and narrowing `pauli.md`'s command ban widen their declared tool surface; callers rely on rule boundaries (`data-boundaries`, `costly-ops-approval`, `exercise-authority`) rather than a narrow tool allowlist.

### What Would Show This Decision Wrong

- Created GitHub Issues or PKB tasks continue to include unanchored mid-flight review tasks, retroactive closed stubs for intermediate drafts, waiting/post-fork placeholders, or same-session/same-surface siblings that should be checklists.
- In-session pre-mint plan reviews trigger infinite recursion (creating tracker tasks to review task plans), fire duplicatively across placement and composition, or add disproportionate latency to trivial single-task captures.
- Reviewers begin spawning follow-on `Revise` / `Re-review` tasks instead of returning verdicts to the dispatcher.
- `bayard` begins reading subject artifacts or running commands in violation of `0007`.
- Public-repository issue creation leaks private identifiers or skips private staging on cross-cutting pre-approval deliberations.

## History

- **2026-12-25**: Amended by [ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md): only placement (`/q`, and `/decompose` for an objective's nodes) creates tasks; each is reported as needing composition and `bayard` composes onto it after placement; `/reify` creates no tasks and so runs no pre-mint review. Earlier position: `/q` obtained `bayard` steps before writing, and `/reify` could write actionable children and batches directly, running the review when it did.
