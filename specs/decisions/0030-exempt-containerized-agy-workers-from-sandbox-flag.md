---
status: "accepted"
date: 2026-12-05
decision-makers: ["user"]
---

# Exempt Containerized agy Workers from Mandatory `--sandbox` Flag

## Context and Problem Statement

`plugins/crew/agents/worker.claude.md` (introduced in [ADR-0024](0024-ship-agy-launcher-as-worker-agent.md)) requires every headless `agy` invocation to pass `--sandbox`. When the `worker` agent runs inside an isolated Docker container (such as a polecat container, [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md)), the container already provides sandbox isolation; requiring `--sandbox` blocks unsandboxed control runs and causes workers to refuse valid container execution. Should framework instructions continue to require `--sandbox` for `agy` workers running inside containers?

## Considered Options

- **Change nothing**: Keep `--sandbox: Mandatory` in `plugins/crew/agents/worker.claude.md`. Preserves uniform flags across environments, but blocks `agy` execution and unsandboxed control runs inside containers that already provide isolation.
- **Instructions: exempt containerized workers from `--sandbox`**: Update `plugins/crew/agents/worker.claude.md` (and any other instruction requiring `--sandbox`) to state that a worker already running in a container needs no `--sandbox` flag, while keeping `--sandbox` outside containers and continuing to forbid `--dangerously-skip-permissions` and `--mode accept-edits`. Lightest mechanism on the regulatory pyramid (`specs/enforcement/enforcement.md`); directly aligns with the user's ruling (Telegram, 2026-12-05).
- **JIT injection or structural wrapper**: Inject a hook or wrapper script to strip `--sandbox` when running inside a container. Rejected per `no-over-engineering`, `VISION.md` ("Simple wins"), and `specs/enforcement/enforcement.md` escalation rules (default to instructions; never add mechanical enforcement where a clear instruction suffices).

## Decision Outcome

Chosen option: **"Instructions: exempt containerized workers from `--sandbox`"**, because the container itself provides isolation, removing the redundant mandatory flag unblocks containerized `agy` runs without weakening host-side sandboxing, and an instruction edit is the lightest effective remedy (`specs/VISION.md`: "Simple wins", "Subtract before adding", "Authority is what was asked").

### Consequences

- Good, because containerized `worker` sessions can run `agy` without `--sandbox`, unblocking unsandboxed control runs inside Docker containers.
- Good, because host-side `worker` invocations still use `--sandbox` and never pass `--dangerously-skip-permissions` or `--mode accept-edits`.
- Bad, because the `worker` agent must recognize whether it is running inside a container when constructing `agy` flags.
- **What would show it wrong**: Containerized `agy` workers failing due to missing container isolation, or host-side `agy` workers omitting `--sandbox` outside containers.

## History

- 2026-12-05: Adopted instruction-level exemption for containerized `agy` workers per user ruling (Telegram, 2026-12-05). Not measured yet.
