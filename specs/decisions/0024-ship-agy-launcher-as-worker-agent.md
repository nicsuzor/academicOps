---
status: "accepted"
date: 2026-12-02
decision-makers: ["user"]
---

# Ship the agy Launcher as a Claude-Only Worker Agent

## Context and Problem Statement

In-session orchestration frequently needs to offload bounded, read-only subtasks under five minutes (file inspection, text transforms, grounded web lookups, and schema-validated JSON extraction) to a low-context, isolated execution surface. When `agy` is installed on the host or container, running it through an isolated `headless-bare` profile strips ambient MCP schemas and workspace hooks, whereas sessions without `agy` on `PATH` (such as cloud sessions) or sessions already running inside `agy` must not be routed to `agy` CLI calls. How should the framework expose `agy` headless execution cleanly without duplicating skill and agent surfaces or leaking client-specific instructions across clients?

## Considered Options

- **Change nothing**: Route all bounded in-session subtasks to generic Claude Code subagents without an `agy` launcher. Avoids maintaining a launcher profile, but forfeits low-context isolated `agy` execution where `agy` is installed.
- **Clarify or cut existing text**: Document `agy` CLI invocation in `james.md` without a dedicated agent or profile. Keeps the agent roster smaller, but forces the supervisor to inline CLI flags and exposes `agy` invocation details in surfaces that cannot use them.
- **Restore separate `agy` skill and `headless-bare` profile**: Ship a standalone `agy` skill alongside an agent. Splits one capability across two surfaces (skill + agent) and requires guarding against `agy` sessions loading the skill.
- **One Claude-only `worker` agent + `agy`-only `headless-bare` profile**: Fold the `agy` invocation flags, JSON schema checks, and fail-fast contract into one Claude-only agent (`plugins/crew/agents/worker.claude.md`), restore `plugins/crew/agents/headless-bare.agy.md` for `agy` builds only, and update `james.md` to delegate bounded read-only subtasks to `worker` by default while keeping generic cheap subagents where `agy` is unavailable.

## Decision Outcome

Chosen option: **"One Claude-only `worker` agent + `agy`-only `headless-bare` profile"**, because it keeps one surface for one job (serving `VISION.md` "Simple wins" and "Say what and why, not how"), uses the build system's native `<name>.<client>.md` per-client resolution (`build/agents.py`) so `worker` never ships to `agy` and `headless-bare` never ships to Claude, and fails fast if `agy` is missing from `PATH`.

### Consequences

- Good, because `james` delegates bounded read-only subtasks to `worker` by default without managing `agy` flags or invoking `agy` directly.
- Good, because per-client agent variants (`worker.claude.md`, `headless-bare.agy.md`) prevent cross-client leakage at build time with zero custom build logic.
- Good, because failing fast when `agy` is absent on `PATH` surfaces environment gaps immediately in cloud sessions rather than falling back silently.
- Bad, because `worker` adds one Claude-only agent file and one `agy`-only profile file to maintain in `plugins/crew/agents/`.

## History

- 2026-12-02: Adopted one Claude-only `worker` agent plus `headless-bare` agy profile (user decision; aggregate-beta container test waived for this addition). Effect not measured yet.
