---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, project threads, crew and polecat workers, and pull request reviews, agents repeatedly treat a user ask or fault as a mandate to patch only the concrete instance, symptom, or surface named. That pattern produced closed or rejected pull requests (`academicOps#3815`, `#3817`, `#3818`, `#3841`) and recurring handoff and thread narrowing errors even though [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) is always loaded. Existing workflow instructions pull the opposite way: `wf-rbg` anchors reviewers on "the smallest proportionate remedy" (`do-one-thing`), `wf-code-task-base` directs workers to "Make the smallest change", `learn` tells agents to "prefer lowest effective tier", and `wf-task-base` sets scope bounds without reminding writers or workers to raise the class upwards without leakage.

This change serves [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md) and [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md). Classification: **rule** (adds workflow instructions and a compliance-review check holding agents to an axiom, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md), without altering universal axiom files).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Change nothing.** Rely on `categorical-imperative`, existing `reify`/`craft` generality notes, and `plugins/crew/CORE.md` startup rules. Rejected: the failure pattern occurred with `categorical-imperative` loaded, and unmerged `academicOps#3851` on `beta` was reopened to narrow its `crew` `CORE.md` rules rather than covering general task shaping, execution, or PR reviews.
2. **Clarify or cut existing text alone.** Sharpen existing class-generality lines in [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md) (`Ask & generality`) and [`craft/SKILL.md`](../../plugins/crew/skills/craft/SKILL.md) (`Quality Standards`), or soften the narrow phrasing in `wf-rbg` ("smallest proportionate remedy"), `wf-code-task-base` ("Make the smallest change"), and `learn` ("prefer lowest effective tier"), without adding upward-abstraction checks across the remaining task entry points (`wf-task-base`, `wf-interactive`, `q`, `pull`, `strategic-review`). Rejected as sole remedy: `reify` skips `wf-task-base` on `Single-skill fast-path`, `pull` skips `reify` on pre-composed tasks, `q` writes initial task scope before `reify`, and `craft` loads only when writing instructions.
3. **Add upward-abstraction instructions and review check across task, diagnosis, and review workflows (`Instructions` + `Process`).** Place a concise reminder--name the abstract class the ask belongs to, raised as high as it goes without reaching unintended cases or sessions, and when fixing a fault or changing a rule, fix at what should have prevented it rather than patching the instance--across the workflow stages that shape, compose, execute, diagnose, or review tasks, fixes, or rules (`wf-task-base`, `wf-code-task-base`, `wf-interactive`, `reify`, `q`, `pull`, `learn`, `wf-rbg`, `strategic-review`), and update the `Categorical imperative` row of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md).
4. **Structural or mechanical enforcement.** Hook or classifier blocking instance-scoped diffs or tasks. Rejected: judging abstraction level without leakage is qualitative semantic judgment ([`judgment-non-delegable`](../../plugins/crew/skills/axioms/judgment-non-delegable.md)), and workflow instructions have not yet been measured (`specs/enforcement/enforcement.md` escalation rules).

## Delivery and Leakage Check

- **Audience**: Every session shaping, composing, executing, diagnosing, or reviewing a task, fix, or rule (universal across projects for raising the class without leakage; conditional on fixing a fault or changing a rule for fixing what should have prevented it).
- **Delivery paths**:
  - [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md): read by `bayard` during task composition ([`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md) § `2. Compose Workflows`, **read**) and compiled into `Goal`, `Acceptance`, and `Instructions`, reaching **polecat workers** in their seeded prompt ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), **read**) and **crew workers** via [`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md) (**read**).
  - [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md): read on tracked composition including `Single-skill fast-path` and untracked `In-session ask`s (**read**), covering composed tasks and interactive asks even when `wf-task-base` is skipped.
  - [`wf-code-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-code-task-base.md): read for repository changes (**read**), reaching crew and polecat workers making fixes or rule changes.
  - [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md): read for interactive sessions and coordinator briefs composed via `bayard` (**read**).
  - [`q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md), [`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md), and [`learn/SKILL.md`](../../plugins/crew/skills/learn/SKILL.md): loaded on demand in `crew`-enabled sessions when capturing tasks (`/q`, **read**), executing tasks whose pre-written `## Instructions` skip `/reify` (`/pull`, **read**), or diagnosing faults (`/learn`, **read**). `build/marketplace.toml` declares `crew` and `bayard` in the plugin set (**read**); `crew` `SessionStart` injection is **read** in `plugins/crew/hooks/handlers.py` and **observed** in this `agy` container (`~/.gemini/config/plugins/crew`). Sync of `crew` without `bayard` in cloud coordinator sessions is **inferred** from deployment setup.
  - [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) and [`strategic-review/SKILL.md`](../../plugins/crew/skills/strategic-review/SKILL.md): loaded during **pull request reviews** and compliance checks (**read**).
  - **Template shadowing & release propagation**: Checked `.agents/templates/` (absent in this repository, **observed**) and active knowledge-base `type: template` entries (none shadows `wf-task-base`, `wf-code-task-base`, `wf-interactive`, or `wf-rbg`, **observed**). Under [`specs/build-and-install.md`](../build-and-install.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md) (**read**), edits on `dev` reach baked container images, auto-updating hosts, and cloud-synced sessions only after merge, release publish to `main`, and image rebuild or client sync.
- **Coverage of session kinds where ledger instances arose**:
  - **Crew and polecat workers**: Reached (`wf-task-base`, `wf-code-task-base`, and `reify` compile into polecat prompts, which run without PKB access or `/pull` per `specs/workflows/workflow.md` and `specs/ENFORCEMENT-MAP.md` § `Shared baseline` noting container axiom specs disagree; `q`, `pull`, `learn`, `reify`, `wf-task-base`, and `wf-code-task-base` reach crew workers). By client, `plugins/crew/manifest/hooks.json` registers `SessionStart` on both `claude` and `agy` and omits `SubagentStart` on `claude` (**read**): Claude Code subagents receive no `crew` `SessionStart` or `SubagentStart` hook (**read**, [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md)), whereas `agy` subagents receive `SessionStart` (**observed**). Both subagent types still depend on the caller's composed brief/task for workflow rules.
  - **Pull request reviews**: Reached (`wf-rbg` compliance lens and `strategic-review` coordinator test upward abstraction without leakage against `categorical-imperative`).
  - **Coordinator handoffs**: Partly reached (`wf-interactive` covers `bayard`-composed briefs and `/q` covers task creation; direct coordinator handoffs to subagents or peer threads that bypass `bayard` and `/q` remain uncovered beyond `categorical-imperative` where loaded).
  - **Project threads**: Partly reached (threads invoking `/q`, `/pull`, `/learn`, `bayard`, or the framework-change workflow pass through it; cloud project threads without `bayard` (**inferred**) acting in-session outside `/q`, `/pull`, `/learn`, or the framework-change workflow remain uncovered, noting `academicOps#3851` on `beta` was reopened to narrow its `crew` `CORE.md` rules rather than standing as settled startup coverage).
- **Leakage**: **None.** Universal class generalisation binds every task under `categorical-imperative`, the fault/rule clause is stated conditionally (`enforcement-map.md` § `4. How leakage is assessed`), and review or diagnosis instructions load only when review or `/learn` runs.
- **Placement**: Placing the reminder across these nine shared task, diagnosis, and review workflow entry points reaches every workflow that shapes, runs, diagnoses, or reviews a fix or rule without bloating `plugins/crew/CORE.md` beyond its 20-line startup budget (`specs/agents/startup-core-routing.md`). Coordinator persona files (`plugins/ida/agents/ida.md`) are excluded because singling out one agent persona or surface directory breaches `categorical-imperative` and the ask's workflow mandate while missing non-`ida` surfaces; un-workflowed direct handoffs and threads are accepted as residual gaps for Option 3 until measured. Placing in `wf-task-base.md` alone loses because `/q`, pre-composed `/pull` tasks, `/learn`, `Single-skill fast-path`, `wf-code-task-base`, `wf-interactive`, and PR reviews (`wf-rbg`, `strategic-review`) bypass `wf-task-base`.

## Decision Outcome

Chosen option: **Option 3 (Workflow instructions and compliance-review check)**. Updates `wf-task-base`, `wf-code-task-base`, `wf-interactive`, `reify`, `q`, `pull`, `learn`, `wf-rbg`, and `strategic-review`, and updates `Categorical imperative` in [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) from `Shared baseline only.` on `dev` to list the workflow-composition instruction and compliance-review process check (coordinating integration with pending/reopened `academicOps#3851` on `beta` by adding beside its narrowed `crew` rules rather than replacing them).

### Consequences

- Good, because every workflow shaping, executing, diagnosing, or reviewing a fix or rule balances `do-one-thing` / lowest-tier defaults with `categorical-imperative` upward abstraction without leakage.
- Good, because polecat containers lacking PKB access receive the reminder compiled into their task prompt via `wf-task-base`, `wf-code-task-base`, and `reify`.
- Bad, because instruction and review steps remain probabilistic and span nine files; un-workflowed direct handoffs and cloud project threads bypassing `/q`, `/pull`, `/learn`, `bayard`, and the framework-change workflow remain uncovered until measured.

### What Would Show This Decision Wrong

If post-deployment tasks, `/learn` remedies, PRs, or reviews passing through these workflows continue to produce instance-only fixes or leak rules to unintended surfaces, or if reviewers raise false-positive blocks demanding unwarranted generalisation on single-instance domain tasks (such as drafting one reply or reading one named source).

## History

- 2026-12-03: Proposed after repeated instance-level fixes across handoffs, project threads, workers, and PR reviews (`academicOps#3815`, `#3817`, `#3818`, `#3841`). Effect not measured.

## Next review

After four weekly counts of instance-only corrections following deployment to active surfaces: keep workflow instructions if the weekly rate falls and workflowed tasks/reviews catch narrow fixes; otherwise evaluate adding a scoped non-failure reminder to startup or coordinator workflows (`plugins/crew/CORE.md` or coordinator handoff workflows).
