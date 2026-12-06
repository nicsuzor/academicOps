---
status: "accepted"
date: 2026-12-02
decision-makers: ["user"]
---

# Ship the agy Launcher as a Claude-Only Worker Agent

## Context

In-session orchestration needs to offload bounded, read-only subtasks under five minutes to a low-context `agy` headless profile when `agy` is installed, without leaking `agy` CLI flags into `agy` sessions or duplicating skill and agent surfaces.

## Decision

Fold the `agy` headless launcher contract into one Claude-only agent (`plugins/ida/agents/worker.claude.md`) paired with an `agy`-only profile (`plugins/ida/agents/headless-bare.agy.md`), relying on per-client build resolution (`build/agents.py`) to prevent cross-client leakage and failing fast when `agy` is absent on `PATH`.

Rejected: routing all subtasks to generic Claude subagents (forfeits isolated low-context `agy` execution), inlining CLI flags in coordinator instructions (leaks across surfaces), and shipping a separate `agy` skill alongside the agent (splits one capability across two surfaces).

## What would show it wrong

`worker` leaks into `agy` builds, `headless-bare` leaks into Claude builds, or fail-fast errors on missing `agy` degrade cloud-session workflows instead of routing cleanly to generic subagents.

## History

- 2026-12-02: Adopted Claude-only `worker` agent and `agy`-only `headless-bare` profile; later relocated under `plugins/ida/agents/` in [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md).
