---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, project threads, crew and polecat workers, and pull request reviews, agents repeatedly treat an ask or fault as a mandate to patch only the concrete instance or symptom named (`academicOps#3815`, `#3818`, `#3841`). Existing [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) text alone has failed to prevent instance-only fixes because active workflows pull the opposite way: `wf-rbg` anchors compliance reviewers on "the smallest proportionate remedy" under `do-one-thing` without testing instance-only remedies (allowing narrow patches to pass review in `academicOps#3818` and `#3841`), `wf-task-base` omits upward class framing, and `wf-interactive` requires quoting the ask verbatim without requiring the user's whole message to be attached, allowing partial message slices to pass as verbatim quotes.

This change serves [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md), [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md), and [`single-source-of-truth`](../../plugins/crew/skills/axioms/single-source-of-truth.md). Classification: **rule** (adds workflow instructions and modifies an existing compliance-review `Process` check holding agents to an axiom, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md)).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Doctrine only / change nothing.** Rely on `categorical-imperative`, existing class notes in `reify`, `craft`, and `learn`, and startup rules. Rejected: recurring instance-only patches persisted (`academicOps#3815`, `#3818`, `#3841`) with the axiom loaded.
2. **Instructions -- clarify or cut existing text alone.** Sharpen class phrasing in `reify`, `craft`, or `learn` without fixing the missing task-base rule, compliance-review asymmetry, or unattached handoff briefs. Rejected: `wf-task-base` still lacked the rule, `wf-rbg` still lacked instance-only parity, and `wf-interactive` still left whole-message attachment unstated.
3. **Instructions + Process -- duplicate upward-abstraction rules across nine workflow and skill files.** Rejected on coordinator review (`academicOps#3852#issuecomment-7367801621`): duplicating one rule across nine files breaches `single-source-of-truth` and _Subtract before adding_, creating three versions in `reify` alongside existing class text and duplicating `learn`'s instance-generalisation step.
4. **Instructions + existing Process parity -- one definition in `wf-task-base` plus one-line checks in `wf-rbg` and `wf-interactive` (Chosen).** Place the abstract-upwards definition once in [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md) (`Instructions`); add one check line in [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) Step 2 (`Process`, balancing its existing `do-one-thing` baseline because review misses `#3818` and `#3841` passed narrow fixes); and require whole-message attachment in [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md) (`Instructions`). Keep `wf-code-task-base`, `reify`, `q`, `pull`, `learn`, and `strategic-review` unchanged.
5. **JIT injection, Structural, or Post-hoc.** Hook injection on every turn taxes non-task turns without fixing `wf-rbg` or `wf-task-base` (Escalation Rules 1-2); structural hooks blocking instance-scoped diffs violate [`judgment-non-delegable`](../../plugins/crew/skills/axioms/judgment-non-delegable.md) and Escalation Rules 4-6 before consolidated instructions are measured; post-hoc traces detect misses only after work lands.

## Delivery and Leakage Check

- **Audience**: Every session shaping, executing, or compliance-reviewing a task, fix, or rule, and every coordinator session handing off a user ask (across all projects for class framing; conditional on fixing a fault or changing a rule for fixing what should have prevented it).
- **Delivery paths**:
  - _Composed task execution (`wf-task-base.md`, `Instructions`)_: `bayard` reads `wf-task-base.md` during `/reify` (**read**) and compiles its rules into composed tasks, reaching polecat containers via their seeded prompt ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), **read**), crew workers running composed tasks via `/pull` (**read**), and `bayard`-composed in-session asks (**read**). It does not reach `/q` task intake ([`q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md), **read**), `reify` `Single-skill fast-path` ([`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md), **read**), or pre-composed `/pull` tasks omitting `wf-task-base` ([`pull/SKILL.md`](../../plugins/crew/skills/pull/SKILL.md), **read**).
  - _Compliance review (`wf-rbg.md`, `Process`)_: Reviewers read `wf-rbg.md` when compliance review is composed or dispatched (**read**).
  - _Coordinator handoffs (`wf-interactive.md`, `Instructions`)_: `plugins/bayard/manifest/` has no startup `hooks.json` (**observed**); `bayard` reads `wf-interactive.md` only when explicitly invoked to compose an interactive session or ask (`reify/SKILL.md`, **read**). Thus `wf-interactive.md` reaches coordinator sessions only when composed (**read**; broader coordinator reach without explicit `bayard` composition is unreached, **inferred**), leaving initial un-composed handoffs such as Face `ida` -> `sub-ida` ([`ida.md`](../../plugins/ida/agents/ida.md), [`face-ida-triage-and-tracked-requests.md`](../agents/face-ida-triage-and-tracked-requests.md), **read**) uncovered.
  - _Plugin packaging, shadowing & propagation_: [`build/marketplace.toml`](../../build/marketplace.toml) declares `bayard` (**read**); `.agents/templates/` is absent in this repo (**observed**); none of the 86 knowledge-base `type: template` entries (81 non-archived; 77 active excluding cancelled and retired) shadows `wf-task-base`, `wf-rbg`, or `wf-interactive` (**observed**). Under [`specs/build-and-install.md`](../build-and-install.md) and [`specs/polecat/polecat-system.md`](../polecat/polecat-system.md) (**read**), changes reach baked containers, hosts, and cloud sessions only after merge to `dev`, release publish to `main`, and image rebuild or sync.
- **Coverage of ledger session kinds**:
  - _Crew and polecat workers_: Reached on composed tasks carrying `wf-task-base`. `plugins/crew/manifest/hooks.json` (**read**) registers `SessionStart` on `claude` and `agy` and omits `SubagentStart` on `claude`: Claude Code subagents get no `crew` startup hook (**read**, [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md)), whereas `agy` subagents get `SessionStart` (**observed**); both rely on the composed task or brief handed to them. Pre-composed and fast-path tasks omitting `wf-task-base` remain uncovered.
  - _Pull request reviews_: Reached when compliance review runs (`wf-rbg.md`).
  - _Coordinator handoffs_: Reached for `bayard`-composed interactive sessions (`wf-interactive.md` reaches coordinator sessions); un-composed initial handoffs and direct relays remain uncovered beyond `categorical-imperative` where loaded.
  - _Project threads_: Partly reached (threads running `bayard`-composed tasks or compliance reviews pass through `wf-task-base` / `wf-rbg`; un-composed cloud threads without `bayard` (**inferred**) remain uncovered while `academicOps#3851` is unmerged on `dev`).
- **Leakage**:
  - `wf-task-base.md` and `wf-rbg.md` load only on composed tasks and compliance reviews, with the fault/rule clause conditional (`When fixing a fault or changing a rule...`).
  - `wf-interactive.md` reaches coordinator sessions when composed for an interactive session (its intended handoff audience) as well as any non-delegating interactive main session composed with `wf-interactive.md`, where `"The coordinator's brief..."` leaks as **self-scoped** ([`enforcement-map.md`](../enforcement/enforcement-map.md)). Un-composed handoffs, `/q`, `Single-skill fast-path`, pre-composed `/pull`, and un-composed threads are unreached, not leaked.
- **Placement**: Putting the single rule definition in `wf-task-base.md` and one focused line each in `wf-rbg.md` and `wf-interactive.md` satisfies `single-source-of-truth`, avoids duplicating existing class guidance in `reify` and `learn`, preserves [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md)'s 20-line budget ([`startup-core-routing.md`](../agents/startup-core-routing.md)), and avoids targeting one coordinator persona (`plugins/ida/agents/ida.md`) in breach of `categorical-imperative`. Unreached paths (`/q`, fast-path, pre-composed `/pull`, un-composed handoffs) are accepted under proportionality and monitored in `## Next review`.

## Decision Outcome

Chosen option: **Option 4 (One definition in `wf-task-base` plus one-line checks in `wf-rbg` and `wf-interactive`)**. Updates those three templates and replaces `Shared baseline only.` in the `Categorical imperative` row of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) on `dev` (integrating onto `beta` beside `academicOps#3851`'s two `Instructions (crew)` lines rather than replacing them).

### Consequences

- Good, because one authoritative rule in `wf-task-base.md` avoids multi-file drift while `wf-rbg.md` and `wf-interactive.md` fix the review-baseline and truncated-handoff causes without boilerplate.
- Good, because polecat containers without PKB access receive the rule compiled into their task prompt.
- Bad, because `/q`, `Single-skill fast-path`, pre-composed `/pull` tasks without `wf-task-base`, un-composed initial handoffs, and non-`bayard` cloud threads are unreached until measured, and `wf-interactive.md` self-scopes its brief rule on non-delegating interactive sessions.

### What Would Show This Decision Wrong

If composed tasks, PR reviews, or `bayard`-composed coordinator handoffs continue producing instance-only patches or truncated briefs, if unreached paths drive continuing instance-only corrections, or if reviewers block single-instance domain tasks (such as drafting one reply or reading one source) over unneeded generalisation.

## History

- 2026-12-03: Proposed nine-file coverage (`academicOps#3852`); revised on coordinator check (`academicOps#3852#issuecomment-7367801621`) to one definition in `wf-task-base.md` plus one-line checks in `wf-rbg.md` and `wf-interactive.md`, with leakage updated for coordinator and interactive sessions. Effect not measured.

## Next review

After four weekly counts of instance-only corrections following deployment to active surfaces: keep the three-file placement if the weekly rate falls; otherwise evaluate covering un-composed tasks, `/q`, and direct handoffs via startup or composition rules.
