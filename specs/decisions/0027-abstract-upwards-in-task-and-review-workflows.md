---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, project threads, crew and polecat workers, and pull request reviews, agents repeatedly treat an ask or fault as a mandate to patch only the concrete instance or symptom named. Existing [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) text alone has failed to prevent instance-only fixes because active workflow templates pull the opposite way: `wf-rbg` anchors compliance reviewers on "the smallest proportionate remedy" under `do-one-thing`, `wf-task-base` omits upward class framing, and `wf-interactive` accepts quoting part of an ask verbatim, allowing truncated handoff slices to drop broader context.

This change serves [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md), [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md), and [`single-source-of-truth`](../../plugins/crew/skills/axioms/single-source-of-truth.md). Classification: **rule** (adds workflow instructions and a compliance-review check holding agents to an axiom, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md)).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Change nothing.** Rely on `categorical-imperative`, existing class notes in `reify`, `craft`, and `learn`, and startup rules. Rejected: instance-only patches persisted across coordinator handoffs, project threads, workers, and reviews with the axiom loaded.
2. **Clarify or cut existing text alone.** Sharpen class phrasing in `reify`, `craft`, or `learn` without fixing the missing task-base rule, compliance-review parity, or truncated handoff briefs. Rejected: `wf-task-base` still lacked the rule, `wf-rbg` still lacked an instance-only parity check, and `wf-interactive` still allowed handoff slices.
3. **Add upward-abstraction rules across nine workflow and skill files.** Rejected on coordinator review (`academicOps#3852` `#issuecomment-7367801621`): duplicating one rule across nine files breaches `single-source-of-truth` and _Subtract before adding_, introduces three competing versions in `reify` alongside existing class text, and duplicates `learn`'s existing instance-generalisation step.
4. **One definition in `wf-task-base` plus one-line locus checks in `wf-rbg` and `wf-interactive`.** State the abstract-upwards rule once in [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md) (which every composed task carries), add one check line in [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) Step 2 judging instance-only patches as strictly as going beyond the baseline or unrequested deletions, and fix [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md) (`## The brief`) so coordinator briefs carry the user's whole message attached rather than a slice or restatement alone.
5. **Structural or mechanical enforcement.** Hook or classifier rejecting instance-scoped diffs or tasks. Rejected: abstraction level without leakage is qualitative semantic judgment ([`judgment-non-delegable`](../../plugins/crew/skills/axioms/judgment-non-delegable.md)), and consolidated workflow instructions have not yet been measured.

## Delivery and Leakage Check

- **Audience**: Task writers and executors (`wf-task-base`), compliance reviewers (`wf-rbg`), and coordinator handoffs (`wf-interactive`) across all projects for class framing, conditional on fixing a fault or changing a rule for fixing what should have prevented it.
- **Delivery paths**:
  - _Composed tasks (`wf-task-base.md`)_: `bayard` reads `wf-task-base.md` during `/reify` (**read**) and writes its rules into composed tasks, reaching polecat containers via their seeded prompt ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), **read**), crew workers via `/pull` (**read**), and `bayard`-composed in-session asks (**read**).
  - _Compliance review (`wf-rbg.md`)_: Reviewers read `wf-rbg.md` when compliance review is composed or dispatched (**read**).
  - _Coordinator handoffs (`wf-interactive.md`)_: `bayard` reads `wf-interactive.md` when composing interactive sessions (**read**), reaching coordinator sessions (interactive main sessions delegating via briefs) and any interactive main session composed with it.
  - _Plugin packaging, shadowing & propagation_: [`build/marketplace.toml`](../../build/marketplace.toml) declares `bayard` (**read**); `.agents/templates/` is absent in this repo (**observed**), and none of the 81 active knowledge-base `type: template` entries shadows `wf-task-base`, `wf-rbg`, or `wf-interactive` (**observed**). Under [`specs/build-and-install.md`](../build-and-install.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md) (**read**), changes reach baked containers, hosts, and cloud sessions only after merge to `dev`, release publish to `main`, and image rebuild or sync.
- **Coverage of ledger session kinds**:
  - _Crew and polecat workers_: Reached on composed tasks carrying `wf-task-base`. `plugins/crew/manifest/hooks.json` (**read**) registers `SessionStart` on `claude` and `agy` and omits `SubagentStart` on `claude`: Claude Code subagents get no `crew` startup hook (**read**, [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md)), whereas `agy` subagents get `SessionStart` (**observed**); both rely on the composed task or brief handed to them. Pre-composed or fast-path tasks omitting `wf-task-base` remain uncovered unless composed with it.
  - _Pull request reviews_: Reached when compliance review runs (`wf-rbg.md`).
  - _Coordinator handoffs_: Reached for `bayard`-composed interactive sessions (`wf-interactive.md` reaches coordinator sessions); direct handoffs bypassing `bayard` remain uncovered beyond `categorical-imperative` where loaded.
  - _Project threads_: Partly reached (threads executing `bayard`-composed tasks or compliance reviews pass through `wf-task-base` / `wf-rbg`; un-composed cloud threads without `bayard` (**inferred**) remain uncovered while `academicOps#3851` is unmerged on `dev`).
- **Leakage**:
  - `wf-task-base.md` and `wf-rbg.md` load only on composed tasks and compliance reviews, with the fault/rule clause conditional (`When fixing a fault or changing a rule...`).
  - `wf-interactive.md` reaches coordinator sessions (its intended handoff audience) as well as any non-delegating interactive main session composed with the interactive workflow, where `"The coordinator's brief..."` leaks as **self-scoped** ([`enforcement-map.md`](../enforcement/enforcement-map.md)). Un-composed handoffs and threads are unreached, not leaked.
- **Placement**: Placing the single rule definition in `wf-task-base.md` and one focused line each in `wf-rbg.md` and `wf-interactive.md` satisfies `single-source-of-truth`, preserves [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md)'s 20-line budget ([`startup-core-routing.md`](../agents/startup-core-routing.md)), and avoids targeting one coordinator persona (`plugins/ida/agents/ida.md`) in breach of `categorical-imperative`. Existing class instructions in `reify` and `learn` remain untouched rather than duplicated.

## Decision Outcome

Chosen option: **Option 4 (One definition in `wf-task-base` plus one-line locus checks in `wf-rbg` and `wf-interactive`)**. Updates those three templates and replaces `Shared baseline only.` in the `Categorical imperative` row of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) on `dev` (integrating onto `beta` beside `academicOps#3851`'s two `Instructions (crew)` lines rather than replacing them).

### Consequences

- Good, because one authoritative rule in `wf-task-base.md` avoids multi-file drift while `wf-rbg.md` and `wf-interactive.md` fix the review-baseline and truncated-handoff causes without boilerplate.
- Good, because polecat containers without PKB access receive the rule compiled into their task prompt.
- Bad, because un-composed direct handoffs, single-skill fast-path tasks, and non-`bayard` cloud threads are unreached until measured, and `wf-interactive.md` self-scopes its brief rule on non-delegating interactive sessions.

### What Would Show This Decision Wrong

If composed tasks, PR reviews, or `bayard`-composed coordinator handoffs continue producing instance-only patches or truncated briefs, or if reviewers block single-instance domain tasks (such as drafting one reply or reading one source) over unneeded generalisation.

## History

- 2026-12-03: Proposed nine-file coverage (`academicOps#3852`); revised on coordinator check (`academicOps#3852#issuecomment-7367801621`) to one definition in `wf-task-base.md` plus one-line checks in `wf-rbg.md` and `wf-interactive.md`, with leakage updated for coordinator and interactive sessions. Effect not measured.

## Next review

After four weekly counts of instance-only corrections following deployment to active surfaces: keep the three-file placement if the weekly rate falls; otherwise evaluate covering un-composed tasks and direct handoffs via startup or composition rules.
