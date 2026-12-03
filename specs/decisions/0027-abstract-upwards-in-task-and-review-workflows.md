---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, project threads, crew and polecat workers, and pull request reviews, agents repeatedly treat an ask or fault as a mandate to patch only the concrete instance, symptom, or surface named. Closed or rejected pull requests (`academicOps#3815`, `#3817`, `#3818`, `#3841`) and recurring handoff narrowing errors show that [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alone is insufficient when existing workflows pull the opposite way: `wf-rbg` anchors reviewers on "the smallest proportionate remedy" (`do-one-thing`), `wf-code-task-base` directs workers to "Make the smallest change", `learn` says "prefer lowest effective tier", and `wf-task-base` omits upward class framing.

This change serves [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md) and [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md). Classification: **rule** (adds workflow instructions and a compliance-review check holding agents to an axiom, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md), without altering universal axiom files).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Change nothing.** Rely on `categorical-imperative`, existing `reify`/`craft` generality notes, and `plugins/crew/CORE.md` startup rules. Rejected: instance-level patches persisted with the axiom loaded, and `plugins/crew/CORE.md` startup rules cover only self-owned failures rather than ordinary task shaping, execution, or PR review.
2. **Clarify or cut existing text alone.** Sharpen class-generality lines in [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md) (`Ask & generality`) and [`craft/SKILL.md`](../../plugins/crew/skills/craft/SKILL.md) (`Quality Standards`), or soften narrow phrasing in `wf-rbg`, `wf-code-task-base`, and `learn` without adding checks to other workflow entry points. Rejected as sole remedy: `reify` skips `wf-task-base` on `Single-skill fast-path`, `pull` skips `reify` on pre-composed tasks, `q` writes initial scope before `reify`, and `craft` loads only when authoring instructions.
3. **Add upward-abstraction instructions and compliance review across nine shared workflows (`Instructions` + `Process`).** Place one concise rule--frame the ask's general class as high as it goes without reaching unintended cases or sessions, and for a fault or rule fix what should have prevented it rather than patching the instance--across the shared entry points for task shaping, execution, fault diagnosis, and compliance review, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md):
   - _Shaping & composition_: [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md), [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md), [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md), [`q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md)
   - _Execution & diagnosis_: [`wf-code-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-code-task-base.md), [`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md), [`learn/SKILL.md`](../../plugins/crew/skills/learn/SKILL.md)
   - _Compliance review_: [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md), [`strategic-review/SKILL.md`](../../plugins/crew/skills/strategic-review/SKILL.md)
4. **Structural or mechanical enforcement.** Hook or classifier blocking instance-scoped diffs or tasks. Rejected: judging abstraction level without leakage is qualitative semantic judgment ([`judgment-non-delegable`](../../plugins/crew/skills/axioms/judgment-non-delegable.md)), and workflow instructions have not yet been tried (`specs/enforcement/enforcement.md` escalation rules).

## Delivery and Leakage Check

- **Audience**: Every session shaping, composing, executing, diagnosing, or reviewing a task, fix, or rule (universal across projects for generalising an ask's class; conditional on fixing a fault or changing a rule for fixing what should have prevented it).
- **Delivery paths**:
  - _Composed task prompts_: `bayard` reads `wf-task-base.md` and `wf-code-task-base.md` during [`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md) (**read**) and compiles them into `Goal`, `Acceptance`, and `Instructions`, reaching polecat workers in their prompt ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), **read**; `specs/ENFORCEMENT-MAP.md` § `Shared baseline` notes container axiom specs disagree) and crew workers via `/pull` (**read**).
  - _Direct composition & interactive sessions_: `reify/SKILL.md` covers `In-session ask`s and `Single-skill fast-path` where `wf-task-base` is skipped (**read**); `wf-interactive.md` covers `bayard`-composed interactive sessions and coordinator briefs (**read**).
  - _Crew intake, execution & diagnosis_: `q/SKILL.md`, `pull/SKILL.md`, and `learn/SKILL.md` load on demand in `crew`-enabled sessions (**read**; `build/marketplace.toml` declares `crew` and `bayard` (**read**), `plugins/crew/hooks/handlers.py` delivers `SessionStart` (**read**), and `crew` plugin installation is **observed** in the active `agy` container). Cloud coordinator sync of `crew` without `bayard` is **inferred** from deployment setup.
  - _Reviews_: `wf-rbg.md` and `strategic-review/SKILL.md` load during pull request and compliance reviews (**read**).
  - _Shadowing & propagation_: `.agents/templates/` is absent in this repository (**observed**), and none of the active knowledge-base `type: template` entries shadows `wf-task-base`, `wf-code-task-base`, `wf-interactive`, or `wf-rbg` (**observed**). Under [`specs/build-and-install.md`](../build-and-install.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md) (**read**), changes reach baked containers, hosts, and cloud sessions only after merge to `dev`, release publish to `main`, and image rebuild or sync.
- **Coverage of ledger session kinds**:
  - _Crew and polecat workers_: Reached across task prompts, `/q`, `/pull`, `/learn`, and `reify`. By client, `plugins/crew/manifest/hooks.json` registers `SessionStart` on `claude` and `agy` and omits `SubagentStart` on `claude` (**read**): Claude Code subagents get no `crew` `SessionStart` or `SubagentStart` hook (**read**, [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md)), whereas `agy` subagents get `SessionStart` (**observed**); both rely on the caller's composed brief/task.
  - _Pull request reviews_: Reached (`wf-rbg` and `strategic-review` test upward class abstraction without leakage).
  - _Coordinator handoffs_: Partly reached (`wf-interactive` covers `bayard`-composed briefs and `/q` covers task creation; direct handoffs bypassing `bayard` and `/q` remain uncovered beyond `categorical-imperative` where loaded).
  - _Project threads_: Partly reached (threads invoking `/q`, `/pull`, `/learn`, `bayard`, or the framework-change workflow pass through it; cloud threads without `bayard` (**inferred**) acting outside those skills remain uncovered, as `academicOps#3851` on `beta` was reopened rather than standing as settled startup coverage).
- **Leakage**: **None.** Universal class framing binds every task under `categorical-imperative`, the fault/rule clause is conditional (`enforcement-map.md` § `4. How leakage is assessed`), and review or diagnosis skills load only on review or `/learn`.
- **Placement**: Placing the rule across these nine shared workflow entry points reaches every workflow that shapes, runs, diagnoses, or reviews a fix or rule without exceeding `plugins/crew/CORE.md`'s 20-line budget (`specs/agents/startup-core-routing.md`). Coordinator persona files (`plugins/ida/agents/ida.md`) are excluded because singling out one persona or surface directory violates `categorical-imperative` and the workflow ask while missing other surfaces. Placing in `wf-task-base.md` alone loses because `/q`, pre-composed `/pull` tasks, `/learn`, `Single-skill fast-path`, `wf-code-task-base`, `wf-interactive`, and reviews bypass it.

## Decision Outcome

Chosen option: **Option 3 (Workflow instructions and compliance review)**. Updates the nine workflow/skill entry points listed above and replaces `Shared baseline only.` in the `Categorical imperative` row of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) (coordinating integration with pending/reopened `academicOps#3851` on `beta` by adding beside its narrowed `crew` lines rather than replacing them).

### Consequences

- Good, because every workflow shaping, executing, diagnosing, or reviewing a fix or rule balances `do-one-thing` / lowest-tier defaults with upward abstraction without leakage.
- Good, because polecat containers lacking PKB access inherit the rule compiled into their task prompt.
- Bad, because instruction and review steps remain probabilistic and span nine files, leaving un-workflowed direct handoffs and non-workflowed cloud threads uncovered until measured.

### What Would Show This Decision Wrong

If post-deployment tasks, `/learn` remedies, PRs, or reviews passing through these workflows continue producing instance-only patches or leaking rules to unintended surfaces, or if reviewers block single-instance domain tasks (such as drafting one reply or reading one source) over unneeded generalisation.

## History

- 2026-12-03: Proposed after repeated instance-level fixes across handoffs, project threads, workers, and PR reviews (`academicOps#3815`, `#3817`, `#3818`, `#3841`). Effect not measured.

## Next review

After four weekly counts of instance-only corrections following deployment to active surfaces: keep workflow instructions if the weekly rate falls and workflowed tasks/reviews catch narrow fixes; otherwise evaluate adding a scoped non-failure reminder to startup or coordinator workflows (`plugins/crew/CORE.md` or coordinator handoff workflows).
