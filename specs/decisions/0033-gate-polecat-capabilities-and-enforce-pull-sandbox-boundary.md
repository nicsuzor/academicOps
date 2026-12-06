---
status: proposed
date: 2026-12-06
decision-makers: ["framework-architect"]
---

# Gate Polecat Capabilities at Dispatch and Enforce Pull Sandbox Boundary

## Context and Problem Statement

Bare polecat containers run on throwaway clones with one baked plugin build and worker-scoped tokens, lacking host Docker, host filesystem or process state, crew-only MCP upstreams (such as `polecat` and host-access portals), Zotero keys, and GCP access (`specs/polecat/polecat-system.md`, [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md)). Yet `ida:dispatch` §1 directs launching a worker on any non-constitutional gap, conflating missing in-container runtime capabilities with valid post-exit criteria (review, PR merge, user approval, or incidental `scratch` convenience paths where core deliverables persist in GitHub or the PKB) and guaranteeing wasted partial runs.

Separately, neither `ida:pull` nor `plugins/ida/skills/library/workflows/wf-task-base.md` prohibits `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service, even to diagnose a fault; `plugins/ida/manifest/auto-mode.json` `No SSH` ([ADR-0014](0014-curate-the-auto-mode-classifier-rules-per-action.md)) binds Claude Code `auto` mode only and covers neither `agy` workers nor non-SSH remote container/cluster commands.

- **Classification and goal:** `rule`-class change ([ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md)), leaving universal axioms untouched. Goal: hold unrunnable bare-polecat tasks at the dispatch boundary and route them to a crew container or host, and prohibit cross-host or remote-service escape across interactive `/ida:pull` sessions and dispatched container workers in any repository.
- **Principles and axioms:** Serves `specs/VISION.md` (`Planning is the value`, `Fail fast`, `Subtract before adding`, `Simple wins`, `General, never specific`, `Authority is what was asked`) and axioms `fail-fast`, `data-boundaries`, `exercise-authority`, `halt-on-failure`, `categorical-imperative`, `proportionate`, `no-over-engineering`, and `glossaries`. Per `specs/glossary.md`, `gate` applies strictly to `ida:dispatch` §1 as a boundary guard between coordinator and disposable-container contexts; the cross-host restriction is a sandbox boundary / stopping rule.
- **Prior record grounding:** Grounded in [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) and [ADR-0014](0014-curate-the-auto-mode-classifier-rules-per-action.md). `ADR-0008`'s `"The composed workflow decides whether work runs in-session or in a container; universal plugins hardcode no route"` stands compatibly with `ida:dispatch` §1 enforcing the capability boundary (`ADR-0008` Guarantee 2 / `specs/polecat/polecat-system.md`), and `ADR-0033` builds on `ADR-0008`'s pre-dispatch composition (`wf-task-base.md`); neither `ADR-0008` nor `ADR-0014` requires a Step 4 current-state or `## History` sync.

## Considered Options

1. **Change nothing.** Rely on post-launch clarifications in `ida:dispatch`, `wf-task-base.md` `## Rules` (`"A refusal at the container boundary is a stop, never a workaround"`), failure escalation in `ida:pull`, and `auto-mode.json` `No SSH` (`ADR-0014`). Leaves doomed bare-polecat launches active and leaves cross-host `ssh`/`scp`/remote `docker`/`kubectl` unaddressed for `agy` and composed workers.
2. **Clarify existing prose without naming barred capabilities, routing, or escape commands.** Fails: dispatchers still conflate missing runtime capabilities with valid post-exit acts and lack a destination route, while workers diagnosing faults treat remote `docker`/`kubectl` as normal debugging.
3. **Targeted `Instructions` in `ida:dispatch` §1, `wf-task-base.md` `## Rules`, and `ida:pull` §2, plus `specs/ENFORCEMENT-MAP.md` sync (Chosen).**
   - In `ida:dispatch` §1: refuse `polecat_run_container` launch when the task's goal needs capabilities a bare polecat lacks (host Docker, host filesystem or process state, crew-only MCP upstreams such as `polecat` or host-access portals, Zotero keys, GCP access, or a local-only/interactive-`scratch` primary destination) and route gated work to a crew container via `polecat-mcp` or to the host, while keeping valid post-exit criteria (review, PR merge, user approval, or incidental `scratch` convenience paths where core deliverables persist in GitHub or the PKB) eligible for bare polecat launch.
   - In `plugins/ida/skills/library/workflows/wf-task-base.md` (`## Rules`) and `plugins/ida/skills/pull/SKILL.md` §2: prohibit `ssh`, `scp`, and remote `docker`/`kubectl` (or equivalent cross-host/cluster escape) to reach another host or service, even to diagnose a fault; halt and report verbatim instead (`wf-task-base.md` is `Instructions`-kind text per [ADR-0027](0027-abstract-upwards-in-task-and-review-workflows.md) compiled into composed worker prompts per `ADR-0008`, while `ida:pull` §2 covers interactive `/ida:pull` sessions).
   - Sync `specs/ENFORCEMENT-MAP.md` in Step 4 under `Data boundaries` and `Fail fast` (exact rows and prose below).
4. **Heavier escalation (`auto-mode.json`, `axiom`, or new hook) -- deferred.** Adding `auto-mode.json` rules for remote `docker`/`kubectl` (`ADR-0014`, `specs/enforcement/auto-mode-classifier.md` Admission Criterion 5), editing universal axioms, or adding hooks/wrappers is deferred per `specs/enforcement/enforcement.md` Escalation Rules 1 and 4-7 until `Instructions` are tried and measured ([ADR-0022](0022-enforce-proportionately-by-the-regulatory-pyramid.md)).

## Decision Outcome

Chosen option: **3 (`Instructions` in `ida:dispatch` §1, `wf-task-base.md` `## Rules`, and `ida:pull` §2, plus `specs/ENFORCEMENT-MAP.md` sync)**. Under `specs/enforcement/enforcement.md` Escalation Rules 1-2, pairing `wf-task-base.md` (compiled into composed worker prompts per `ADR-0008` and `ADR-0027`) with on-demand skills is the lightest placement reaching coordinators, interactive sessions, and prompt-seeded workers across repositories, with zero new hooks, scripts, or classifier denial-budget spend.

### Delivery and Leakage Check

Per `specs/enforcement/enforcement-map.md` §4 (`read` = direct source read; `inferred` = runtime or external-repo extrapolation):

- **`ida:dispatch` §1 capability gate & routing (`plugins/ida/skills/dispatch/SKILL.md`):**
  - _Audience:_ sessions invoking `ida:dispatch` to launch bare polecat containers across any repository.
  - _Delivery:_ shipped in `plugins/ida/skills/` across `claude`, `agy`, and `openclaw` (`build/build.py`, `build/marketplace.toml`, _read_) and loaded on demand rather than at `SessionStart` (`plugins/ida/hooks/handlers.py`, `plugins/ida/skills/dispatch/SKILL.md`, _read_). Direct `polecat_run_container` callers and host CLI launches outside `ida:dispatch` (`specs/polecat/polecat-system.md`, _read_) bypass this gate (_inferred_).
  - _Leakage:_ **None** into non-dispatching sessions (on-demand skill; workers holding packaged plugins under `specs/polecat/polecat-system.md` Guarantee 5 run their task prompt rather than dispatching, _inferred_).
- **Sandbox boundary (`plugins/ida/skills/library/workflows/wf-task-base.md` `## Rules` + `plugins/ida/skills/pull/SKILL.md` §2):**
  - _Audience:_ interactive `/ida:pull` sessions and dispatched container workers in any repository.
  - _Delivery:_ `wf-task-base.md` (`Instructions`, `ADR-0027`) compiles via `ida:reify` (`plugins/ida/skills/reify/SKILL.md`, _read_) into `## Instructions` on composed task bodies, reaching prompt-seeded bare polecat workers (`specs/polecat/polecat-system.md`, _read_) and composed `/ida:pull` sessions across `claude` and `agy`; `plugins/ida/skills/pull/SKILL.md` §2 ships in `plugins/ida/skills/` (`build/build.py`, _read_) and loads on demand for interactive `/ida:pull` sessions including uncomposed tasks (`plugins/ida/README.md`, _read_).
  - _Scope gap:_ `plugins/ida/skills/pull/SKILL.md` and `specs/polecat/spec-silent-failure-detection.md` state workers never run `/pull` (_read_), while `specs/polecat/polecat-system.md` Guarantee 5 enables non-crew plugins on `agy` workers (_read_), matching the disagreement noted under `Shared baseline` in `specs/ENFORCEMENT-MAP.md` (_read_). Prompt-seeded polecats skip `/ida:pull`, so pairing `wf-task-base.md` covers composed workers while leaving uncomposed tasks (`Single-skill fast-path`, `plugins/ida/skills/reify/SKILL.md`, _read_) and non-pull `agy` sessions outside `auto-mode.json` `No SSH` (`build/clients/claude.py`, `build/clients/agy.py`, `specs/enforcement/auto-mode-classifier.md`, _read_) uncovered (_inferred_).
  - _Leakage:_ **None** into unintended audiences (`wf-task-base.md` compiles only into composed tasks and `ida:pull` loads only on `/ida:pull` runs; barring remote host/cluster escape fits every task session).
- **`specs/ENFORCEMENT-MAP.md` Step 4 update (`specs/enforcement/enforcement-map.md` §1-2, AC-1.2, AC-2.1):**
  - `Shared baseline` covers only restating existing general axioms and leaves container-worker delivery unknown (`specs/ENFORCEMENT-MAP.md`, _read_); both rules below enact specific cross-project axiom-derived boundary controls rather than domain workflow substance (AC-2.1). `Exercise authority` and `Halt on failure` stay unchanged (`Shared baseline` + existing `Structural` entries suffice).
  - **`Data boundaries` row** (add bullet; keep `Leakage: None.`): `• **Instructions:** interactive task-execution instructions and every composed task direct agents and container workers never to reach another host or remote container or cluster service (including over SSH), even to diagnose a fault, and to halt and report instead.`
  - **`Fail fast` row** (add bullet; keep `Leakage: None.` -- capability gating prevents doomed partial runs from withheld isolated capabilities rather than protecting outbound secrets): `• **Instructions:** container-dispatch instructions refuse launching a disposable worker container and direct the task to a crew container or the host when the task's goal requires capabilities withheld from isolated workers, while still launching tasks whose remaining items are valid post-exit criteria.`

### Consequences

- Good, because dispatchers hold unrunnable tasks before launch and route them to a crew container or host while keeping valid post-exit acts and incidental `scratch` paths eligible, and both `/ida:pull` sessions and composed workers carry the remote-escape prohibition.
- Good, because zero hooks, scripts, or per-tool-call classifier rules are added.
- Bad, because direct `polecat_run_container` callers outside `ida:dispatch`, uncomposed tasks omitting `wf-task-base.md`, and non-pull `agy` sessions outside `auto-mode.json` sit outside instruction delivery.
- **Falsification / Escalation triggers:** Bare polecats still launch on tasks needing missing runtime capabilities (or valid post-exit acts / incidental `scratch` convenience paths get held), or composed workers / `/ida:pull` sessions still attempt `ssh`, `scp`, or remote `docker`/`kubectl` during diagnosis, justifying escalation to `auto-mode.json` or structural guards under `specs/enforcement/enforcement.md` Escalation Rules 5-7 after measurement.

## History

- 2026-12-06: Proposed capability gate and destination routing in `ida:dispatch` §1 plus remote-escape stopping rule in `wf-task-base.md` `## Rules` and `ida:pull` §2 (PR #3871; revised after Step 3 review `#issuecomment-7453005991` to add routing, `wf-task-base.md` placement, `ADR-0008`/`ADR-0014` grounding, and exact `Data boundaries` + `Fail fast` entries for `specs/ENFORCEMENT-MAP.md`) after bare-polecat dispatches launched on host/credential gaps and a dispatched container worker attempted cross-host `ssh` fault diagnosis (not measured).
