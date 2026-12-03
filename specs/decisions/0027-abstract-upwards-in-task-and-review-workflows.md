---
status: "proposed"
date: 2026-12-03
decision-makers: ["user", "framework-architect"]
---

# Abstract Upwards in Task and Review Workflows

## Context and Problem Statement

Across coordinator handoffs, threads, workers, and pull request reviews, agents repeatedly patch only the named instance or symptom (`academicOps#3815`, `#3818`, `#3841`). The [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) axiom alone has not stopped this because active workflows pull the other way: `wf-task-base` lacks upward class framing, `wf-rbg` anchors reviewers on the smallest proportionate remedy without testing instance-only patches (`#3818`, `#3841`), and `wf-interactive` asks for a verbatim quote without requiring the user's whole message to be attached.

This rule serves [`specs/VISION.md`](../VISION.md) (_General, never specific_, _Simple wins_, _Subtract before adding_, _Planning is the value_, _Nothing certifies itself_) and enforces [`categorical-imperative`](../../plugins/crew/skills/axioms/categorical-imperative.md) alongside [`do-one-thing`](../../plugins/crew/skills/axioms/do-one-thing.md), [`proportionate`](../../plugins/crew/skills/axioms/proportionate.md), and [`single-source-of-truth`](../../plugins/crew/skills/axioms/single-source-of-truth.md). Classification: **rule** (adds workflow instructions and balances an existing compliance-review `Process` check, updating [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md)).

## Considered Options

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md):

1. **Doctrine only (change nothing).** Rely on startup axioms and existing class notes in `reify`, `craft`, and `learn`. Rejected: recurring instance-only patches persisted with the axiom loaded (`#3815`, `#3818`, `#3841`).
2. **Clarify existing skills only.** Sharpen class phrasing in `reify`, `craft`, or `learn` without changing workflow templates. Rejected: `wf-task-base`, `wf-rbg`, and `wf-interactive` would keep their gaps.
3. **Duplicate across nine workflow and skill files.** Rejected on coordinator review (`academicOps#3852#issuecomment-7367801621`): repeating one rule across nine files breaches `single-source-of-truth` and adds redundant text alongside existing guidance in `reify` and `learn`.
4. **One rule in `wf-task-base`, plus one-line checks in `wf-rbg` and `wf-interactive` (Chosen).** Put the rule once in [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md) (`Instructions`), balance [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) Step 2 (`Process`, balancing `do-one-thing` after review misses `#3818` and `#3841`), and require whole-message attachment in [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md) (`Instructions`). Leave `wf-code-task-base`, `reify`, `q`, `pull`, `learn`, and `strategic-review` unchanged.
5. **JIT hooks, structural guards, or post-hoc checks only.** Per-turn injection adds noise without fixing workflow baselines (Escalation Rules 1-2); structural diff blockers replace agent judgment (`judgment-non-delegable`, Escalation Rules 4-6) before instructions are measured; post-hoc checks act only after work lands.

## Delivery and Leakage Check

- **Audience**: Every session shaping, executing, or compliance-reviewing a task, fix, or rule, plus coordinator sessions handing off a user ask. The fault-and-rule clause applies only when fixing a fault or changing a rule.
- **Coverage and gaps**:

| Surface | Reached via | Unreached (by design) |
| :- | :- | :- |
| **Crew and polecat workers** | `bayard` compiles [`wf-task-base.md`](../../plugins/bayard/skills/library/workflows/wf-task-base.md) into `/reify` tasks, reaching polecat prompts ([`dispatch/SKILL.md`](../../plugins/sara/skills/dispatch/SKILL.md), [`polecat-system.md`](../polecat/polecat-system.md), read), `/pull` tasks (read), and composed in-session asks (read). | `/q` intake ([`q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md), read), `Single-skill fast-path` ([`reify/SKILL.md`](../../plugins/bayard/skills/reify/SKILL.md), read), pre-composed `/pull` tasks omitting `wf-task-base` (read), and `claude` subagents lacking `SessionStart` (`hooks.json`, read, [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md); `agy` subagents get `SessionStart`, observed). |
| **Compliance reviews** | Reviewers read [`wf-rbg.md`](../../plugins/bayard/skills/library/workflows/wf-rbg.md) when compliance review is composed or dispatched (read). | Changes merged without compliance review. |
| **Coordinator handoffs** | `bayard` loads [`wf-interactive.md`](../../plugins/bayard/skills/library/workflows/wf-interactive.md) only when invoked to compose an interactive session or ask (`reify/SKILL.md`, read; `plugins/bayard/manifest/` lacks startup hooks, observed). | Un-composed initial handoffs such as Face `ida` -> `sub-ida` ([`ida.md`](../../plugins/ida/agents/ida.md), [`face-ida-triage-and-tracked-requests.md`](../agents/face-ida-triage-and-tracked-requests.md), read; unreached beyond explicit composition, inferred). |
| **Project threads** | Threads running `bayard`-composed tasks or compliance reviews (read). | Un-composed cloud threads without `bayard`, while `academicOps#3851` remains unmerged on `dev` (inferred). |

- **Packaging and rollout**: [`build/marketplace.toml`](../../build/marketplace.toml) ships `bayard` (read); `.agents/templates/` is absent (observed); none of 86 knowledge-base `type: template` entries (81 non-archived, 77 active excluding cancelled and retired) shadows these three templates (observed). Under [`build-and-install.md`](../build-and-install.md) and [`polecat-system.md`](../polecat/polecat-system.md) (read), edits reach containers, hosts, and cloud sessions after merge to `dev`, release to `main`, and image rebuild or sync.
- **Leakage**: `wf-task-base.md` and `wf-rbg.md` load only for composed tasks and compliance reviews, with fault-fixing conditional. `wf-interactive.md` reaches coordinator sessions when composed (its intended handoff audience) and also reaches non-delegating interactive main sessions composed with it, where `"The coordinator's brief..."` is **self-scoped** ([`enforcement-map.md`](../enforcement/enforcement-map.md)). Unreached paths are omitted rather than leaked.
- **Placement rationale**: Keeping the definition in `wf-task-base.md` satisfies `single-source-of-truth`, avoids duplicating existing class notes in `reify` and `learn`, preserves [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md)'s 20-line budget ([`startup-core-routing.md`](../agents/startup-core-routing.md)), and avoids targeting one coordinator persona (`ida.md`). Unreached paths stay excluded under proportionality until measured.

## Decision Outcome

Chosen option: **Option 4**. Updates `wf-task-base.md`, `wf-rbg.md`, and `wf-interactive.md`, and replaces `Shared baseline only.` in the `Categorical imperative` row of [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) (adding beside `academicOps#3851`'s two `Instructions (crew)` lines when integrated onto `beta`).

### Consequences

- Good, because one authoritative rule avoids multi-file drift while review and handoff checks close the asymmetry and slice-quoting gaps without boilerplate.
- Good, because isolated container workers receive the rule directly in their composed task prompt.
- Bad, because un-composed paths remain uncovered until measured, and `wf-interactive.md` self-scopes its coordinator-brief line on non-delegating interactive sessions.

### What Would Show This Decision Wrong

If composed tasks, PR reviews, or `bayard`-composed handoffs keep producing instance-only fixes or sliced briefs; if unreached paths drive continuing instance-only corrections; or if reviewers block single-instance domain tasks (such as drafting one reply or reading one source) over unneeded generalisation.

## History

- 2026-12-03: Proposed nine-file coverage (`academicOps#3852`); revised on coordinator review (`academicOps#3852#issuecomment-7367801621`) to consolidated three-file placement, with leakage updated for coordinator and interactive sessions. Effect not measured.

## Next review

After four weekly counts of instance-only corrections following rollout: keep the three-file placement if the weekly rate drops; otherwise consider covering un-composed tasks, `/q`, and direct handoffs.
