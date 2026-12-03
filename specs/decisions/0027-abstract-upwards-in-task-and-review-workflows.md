---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, project threads, crew and polecat workers, and pull request reviews, agents repeatedly treat a user ask or fault as a mandate to patch only the concrete instance, symptom, or surface named. That pattern produced closed or rejected pull requests (`academicOps#3815`, `#3817`, `#3818`, `#3841`) and recurring handoff and thread narrowing errors even though [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) is always loaded. Existing instructions pull the opposite way: `wf-rbg` anchors reviewers on "the smallest proportionate remedy" (`do-one-thing`), `wf-code-task-base` directs workers to "Make the smallest change", and `wf-task-base` states bounds without reminding writers or workers to raise the class upwards without leakage. Startup lines in `plugins/crew/CORE.md` (`academicOps#3851`) cover self-owned failures and enforcement changes, leaving ordinary task shaping, execution, and pull request reviews uncovered.

This change serves [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md) and [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md). Classification: **rule** (adds workflow instructions and a compliance-review check holding agents to an axiom, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md), without altering universal axiom files).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Change nothing.** Rely on `categorical-imperative` and `plugins/crew/CORE.md` startup rules for self-owned failures. Rejected: the failure pattern occurred with the axiom loaded, and `CORE.md` failure rules do not trigger on non-failure asks, task shaping, or PR reviews.
2. **Clarify or cut existing text alone.** Reword `categorical-imperative.md` or trim `do-one-thing` constraints in `wf-task-base` without adding upward-abstraction workflow checks across shaping, execution, and review. Rejected as sole remedy: changing universal axiom text requires cross-project axiom review before testing workflow placement, cloud project threads load only a pointer to `crew:axioms`, and `wf-rbg` and `wf-code-task-base` still bias reviewers and workers toward narrow changes unless balanced in place.
3. **Add upward-abstraction instructions and review check across task and review workflows (`Instructions` + `Process`).** Place a concise reminder--name the abstract class the ask belongs to, raised as high as it goes without reaching unintended cases or sessions, and when fixing a fault or changing a rule, fix at what should have prevented it rather than patching the instance--across the workflow stages that shape, compose, execute, or review tasks, fixes, or rules (`wf-task-base`, `wf-code-task-base`, `wf-interactive`, `reify`, `q`, `pull`, `wf-rbg`, `strategic-review`), and add the mechanism to [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md).
4. **Structural or mechanical enforcement.** Hook or classifier blocking instance-scoped diffs or tasks. Rejected: judging abstraction level without leakage is qualitative semantic judgment ([`judgment-non-delegable`](../../plugins/crew/skills/axioms/judgment-non-delegable.md)), and workflow instructions have not yet been measured (`specs/enforcement/enforcement.md` escalation rules).

## Delivery and Leakage Check

- **Audience**: Every session shaping, composing, executing, or reviewing a task, fix, or rule (universal across projects for raising the class without leakage; conditional on fixing a fault or changing a rule for fixing what should have prevented it).
- **Delivery paths**:
  - [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md): read by `bayard` during task composition ([`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md) § `2. Compose Workflows`, **read**) and compiled into `Goal`, `Acceptance`, and `Instructions`, reaching **polecat workers** in their seeded prompt ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), **read**) and **crew workers** via [`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md) (**read**).
  - [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md): read on tracked composition including `Single-skill fast-path` and untracked `In-session ask`s (**read**), covering composed tasks and interactive asks even when `wf-task-base` is skipped.
  - [`wf-code-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-code-task-base.md): read for repository changes (**read**), reaching crew and polecat workers making fixes or rule changes.
  - [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md): read for interactive sessions and coordinator briefs composed via `bayard` (**read**).
  - [`q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md) and [`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md): loaded on demand in `crew`-enabled sessions when capturing tasks (`/q`, **read**) or executing claimed tasks whose `## Instructions` skip `/reify` (`/pull`, **read**). `crew` installation is **observed** in this `agy` container and **read** in [`build/marketplace.toml`](../../build/marketplace.toml); cloud app coordinator sync of `crew` without `bayard` is **inferred** from deployment plugin configuration.
  - [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) and [`strategic-review/SKILL.md`](../../plugins/crew/skills/strategic-review/SKILL.md): loaded during **pull request reviews** and compliance checks (**read**).
- **Coverage of session kinds where ledger instances arose**:
  - **Crew and polecat workers**: Reached (`wf-task-base`, `wf-code-task-base`, and `reify` compile into polecat prompts; `q`, `pull`, `reify`, `wf-task-base`, and `wf-code-task-base` reach crew workers). Subagents receive no `SessionStart` hook (**inferred** from `plugins/crew/manifest/hooks.json`), relying on the caller's composed brief.
  - **Pull request reviews**: Reached (`wf-rbg` compliance lens and `strategic-review` coordinator check upward abstraction without leakage).
  - **Coordinator handoffs**: Partly reached (`wf-interactive` covers `bayard`-composed briefs and `/q` covers task capture; direct coordinator briefs bypassing `bayard` and `/q` rely on `categorical-imperative` where loaded or `crew` startup rules).
  - **Project threads**: Partly reached (threads invoking `/q`, `/pull`, `bayard`, or the framework-change workflow pass through it; cloud threads without `bayard` (**inferred**) acting in-session outside `/q`, `/pull`, `/learn`, or the framework-change workflow rely on `crew` startup rules for rule changes and self-owned failures).
- **Leakage**: **None.** Universal class generalisation binds every task under `categorical-imperative`, the fault/rule clause is stated conditionally (`enforcement-map.md` § `4. How leakage is assessed`), and review instructions load only on review.
- **Placement**: Placing the reminder across these shared task and review workflow entry points reaches every workflow that shapes, runs, or reviews a fix or rule without singling out one agent or surface folder and without expanding `plugins/crew/CORE.md` past its 20-line startup budget (`specs/agents/startup-core-routing.md`). Placing it in `wf-task-base.md` alone loses because `/q`, pre-composed `/pull` tasks, `Single-skill fast-path`, `wf-code-task-base`, `wf-interactive`, and PR reviews (`wf-rbg`) bypass `wf-task-base`.

## Decision Outcome

Chosen option: **Option 3 (Workflow instructions and compliance-review check)**. Adds the upward-abstraction reminder across `wf-task-base`, `wf-code-task-base`, `wf-interactive`, `reify`, `q`, `pull`, `wf-rbg`, and `strategic-review`, and updates the `Categorical imperative` row in [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) (when integrated alongside `academicOps#3851`, appended beside its two `crew` instruction lines rather than replacing them).

### Consequences

- Good, because every workflow shaping, executing, or reviewing a fix or rule balances `do-one-thing` bounds with `categorical-imperative` upward abstraction without leakage.
- Good, because polecat containers without PKB or plugin composition receive the reminder compiled into their task instructions via `wf-task-base`, `wf-code-task-base`, and `reify`.
- Bad, because instruction and review steps remain probabilistic and touch eight workflow/skill files; un-workflowed coordinator handoffs or project threads bypassing `/q`, `/pull`, `bayard`, and the framework-change workflow remain uncovered outside self-owned failures.

### What Would Show This Decision Wrong

If post-deployment tasks, PRs, or reviews passing through these workflows continue to produce instance-only fixes or leak rules to unintended surfaces, or if reviewers raise false-positive blocks demanding unwarranted generalisation on single-instance domain tasks (such as drafting one reply or reading one named source).

## History

- 2026-12-03: Proposed after repeated instance-level fixes across handoffs, project threads, workers, and PR reviews (`academicOps#3815`, `#3817`, `#3818`, `#3841`). Effect not measured.

## Next review

After four weekly counts of instance-only corrections following deployment to active surfaces: keep workflow instructions if the weekly rate falls and workflowed tasks/reviews catch narrow fixes; otherwise evaluate adding a non-failure reminder to startup or coordinator instructions (`plugins/crew/CORE.md` or coordinator brief rules).
