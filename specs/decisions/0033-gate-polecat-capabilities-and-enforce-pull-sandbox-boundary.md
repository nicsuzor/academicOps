---
status: proposed
date: 2026-12-06
decision-makers: ["framework-architect"]
---

# Gate Polecat Capabilities at Dispatch and Enforce Pull Sandbox Boundary

## Context and Problem Statement

Bare polecat containers run on throwaway clones with one baked plugin build and worker-scoped tokens, lacking host Docker, host filesystem or process state, crew-only MCP upstreams (such as `polecat` and host-access portals), Zotero keys, and GCP access (`specs/polecat/polecat-system.md`). Yet `ida:dispatch` §1 directs launching a worker on any non-constitutional gap, conflating missing in-container runtime capabilities with valid post-exit criteria (review, PR merge, user approval) and guaranteeing wasted partial runs.

Separately, `ida:pull` lacks a rule prohibiting `ssh`, `scp`, or remote `docker`/`kubectl` to reach another host or service, even to diagnose a fault; `plugins/ida/manifest/auto-mode.json` `No SSH` binds Claude Code `auto` mode only and covers neither `agy` nor non-SSH remote container/cluster commands.

- **Classification and goal:** `rule`-class change ([ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md)), leaving universal axioms untouched. Goal: hold unrunnable bare-polecat tasks at the dispatch boundary before container launch, and prohibit cross-host or remote-service escape in `ida:pull` even for fault diagnosis.
- **Principles and axioms:** Serves `specs/VISION.md` (`Planning is the value`, `Fail fast`, `Subtract before adding`, `Simple wins`, `General, never specific`, `Authority is what was asked`) and axioms `data-boundaries`, `exercise-authority`, `fail-fast`, `halt-on-failure`, `categorical-imperative`, `proportionate`, `no-over-engineering`, and `glossaries`. Per `specs/glossary.md`, `gate` applies strictly to `ida:dispatch` §1 as a boundary guard between coordinator and disposable-container contexts that holds or refuses passage until capability preconditions hold, while `ida:pull`'s restriction is an in-session sandbox boundary / stopping rule.

## Considered Options

1. **Change nothing.** Rely on post-launch clarifications in `ida:dispatch`, failure escalation in `ida:pull`, `plugins/ida/skills/library/workflows/wf-task-base.md`, and `auto-mode.json` `No SSH`. Leaves doomed bare-polecat launches active and leaves `agy` plus non-SSH remote `docker`/`kubectl` unaddressed.
2. **Clarify or cut existing text only.** Cutting `ida:dispatch` §1's gap-launch clause or tightening `ida:pull`'s no-workarounds wording without naming the barred capabilities and escape commands fails: dispatchers still conflate missing in-container prerequisites with valid post-exit acts, and `ida:pull` agents diagnosing faults treat remote `docker`/`kubectl` inspection as normal debugging.
3. **Targeted skill-level `instructions` in `ida:dispatch` §1 and `ida:pull` §2, plus `specs/ENFORCEMENT-MAP.md` `Data boundaries` sync (Chosen).**
   - In `ida:dispatch` §1: gate `polecat_run_container` launch by refusing back to the caller when in-container work requires capabilities a bare polecat lacks (host Docker, host filesystem or process state, crew-only MCP upstreams, Zotero keys, GCP access, or interactive `scratch`/local-only paths), while keeping valid post-exit criteria (review, PR merge, user approval) non-blocking.
   - In `ida:pull` §2: prohibit `ssh`, `scp`, and remote `docker`/`kubectl` (or equivalent remote-host/cluster escape) to reach another host or service, even to diagnose a fault; halt and report verbatim instead.
   - Sync `specs/ENFORCEMENT-MAP.md` (`Data boundaries` row) in Step 4 in abstract prose with no file paths, line numbers, or tool names (`specs/enforcement/enforcement-map.md` `AC-1.2`).
4. **Heavier escalation (`wf-task-base.md`, `auto-mode.json`, `axiom`, or new hook) -- deferred.** Adding `auto-mode.json` rules for remote `docker`/`kubectl`, expanding `wf-task-base.md`, editing universal axioms, or adding a hook/wrapper is deferred per `specs/enforcement/enforcement.md` Escalation Rules 1 and 4-7 until skill instructions are tried and measured in live use ([ADR-0022](0022-enforce-proportionately-by-the-regulatory-pyramid.md)).

## Decision Outcome

Chosen option: **3 (Targeted skill-level `instructions`, imperative force, in `ida:dispatch` §1 and `ida:pull` §2, plus `specs/ENFORCEMENT-MAP.md` sync)**. Under `specs/enforcement/enforcement.md` Escalation Rules 1-2, targeted skill instructions are the lightest intervention matching the cited pattern of wasted partial polecat runs and cross-host `ssh` diagnosis attempts. Cost: a few concise lines across two on-demand skills plus one enforcement-map row, with zero new hooks, parsers, or classifier denial budget spend.

### Delivery and Leakage Check

Per `specs/enforcement/enforcement-map.md` section 4 (`observed` = command/build output; `read` = direct source read; `inferred` = runtime or external-repo extrapolation):

- **`ida:dispatch` §1 capability gate (`plugins/ida/skills/dispatch/SKILL.md`):**
  - _Audience:_ sessions invoking `ida:dispatch` to launch bare polecat containers.
  - _Delivery:_ shipped in `plugins/ida/skills/` across `claude`, `agy`, and `openclaw` builds (`build/build.py`, `build/marketplace.toml`, _read_) and loaded on demand rather than at `SessionStart` (`plugins/ida/hooks/handlers.py`, `plugins/ida/skills/dispatch/SKILL.md`, _read_). Direct `polecat_run_container` callers and external host CLI launches outside `ida:dispatch` (`specs/polecat/polecat-system.md`, _read_) bypass this gate (_inferred_).
  - _Leakage:_ **None** into non-dispatching sessions (on-demand skill excluding task intake, placement, and queue selection, _read_; packaged into worker plugin trees under `specs/polecat/polecat-system.md` Guarantee 5, _inferred_, where workers run their task prompt rather than dispatching).
  - _Placement:_ `plugins/ida/skills/dispatch/SKILL.md` §1 ("Verify Readiness & Satisfiability").
- **`ida:pull` sandbox boundary (`plugins/ida/skills/pull/SKILL.md`):**
  - _Audience:_ interactive `/ida:pull` sessions and plugin-enabled `/ida:pull` workers.
  - _Delivery:_ shipped in `plugins/ida/skills/` (`build/build.py`, _read_) and loaded on demand when `/ida:pull` runs (`plugins/ida/skills/pull/SKILL.md`, `plugins/ida/README.md`, _read_).
  - _Scope gap:_ `pull/SKILL.md` and `specs/polecat/spec-silent-failure-detection.md` state dispatched workers carry no plugins and never run `/pull` (_read_), whereas `specs/polecat/polecat-system.md` Guarantee 5 enables non-crew plugins on `agy` workers and non-crew/non-channel plugins on `claude` (_read_), matching the spec disagreement recorded under `Shared baseline` in `specs/ENFORCEMENT-MAP.md` (_read_). Prompt-seeded bare polecats do not invoke `/ida:pull` (`specs/polecat/polecat-system.md`, `plugins/ida/skills/dispatch/SKILL.md`, _read_), so `ida:pull` instructions do not reach prompt-seeded polecats or non-pull `agy` sessions (_inferred_).
  - _Adjacent controls:_ `plugins/ida/manifest/auto-mode.json` `hard_deny` (`No SSH`, _read_) ships only in Claude Code builds (`build/clients/claude.py`, `build/clients/agy.py`, _read_) via `managed-settings.d/` or `make install-dev` (`build/install.py`, `specs/enforcement/auto-mode-classifier.md`, _read_), covering Claude `auto` mode only and neither `agy` nor non-SSH remote `docker`/`kubectl` (_inferred_); `plugins/ida/skills/library/workflows/wf-task-base.md` states the container-boundary stop rule (_read_), reaching only tasks composed with it (`plugins/ida/skills/reify/SKILL.md`, _read_).
  - _Leakage:_ **None** into unintended audiences (on-demand skill; barring remote host/cluster escape fits every `/ida:pull` task session).
  - _Placement:_ `plugins/ida/skills/pull/SKILL.md` §2 ("Do the Job").
- **Enforcement map conclusion:** `specs/ENFORCEMENT-MAP.md` (`Data boundaries` row, _read_) needs an abstract-prose update in Step 4 (no file paths, line numbers, or tool names per `specs/enforcement/enforcement-map.md` `AC-1.2`, _read_).

### Consequences

- Good, because dispatchers hold unrunnable tasks before container launch while keeping valid post-exit acts non-blocking, and `ida:pull` closes cross-host `ssh`/`scp`/remote `docker`/`kubectl` diagnosis attempts.
- Good, because zero hooks, scripts, or per-tool-call classifier rules are added.
- Bad, because direct `polecat_run_container` callers outside `ida:dispatch` and non-pull `agy` sessions outside `auto-mode.json` sit outside skill delivery.
- **Falsification ("what would show it wrong") / Escalation triggers:** Bare polecats still launch on tasks needing host Docker, host fs/process state, crew-only MCP upstreams, Zotero keys, or GCP access (or valid post-exit acts get held); direct `polecat_run_container` bypasses recur; or `ida:pull` / `agy` workers still attempt `ssh`, `scp`, or remote `docker`/`kubectl` during diagnosis, justifying escalation to `wf-task-base.md` or `auto-mode.json` under `specs/enforcement/enforcement.md` Escalation Rules 5-7 after measurement.

## History

- 2026-12-06: Proposed skill-level capability gate in `ida:dispatch` §1 and remote-escape stopping rule in `ida:pull` §2 (with `specs/ENFORCEMENT-MAP.md` `Data boundaries` sync deferred to Step 4) after bare-polecat dispatches launched on host/credential gaps and an `ida:pull` session attempted cross-host `ssh` fault diagnosis (not measured).
