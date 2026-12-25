---
title: "Polecat System: Ephemeral Agent Containers"
status: ready
---

# Polecat System: Ephemeral Agent Containers

Polecat runs a single headless or interactive agent invocation inside a disposable Docker container (`docker run --rm --pull=never`) on an isolated throwaway git clone so dispatched work never touches the host checkout, host credentials, or interactive-container `scratch` mounts. The container launcher (`scripts/polecat`), worker image, and Docker MCP server (`polecat_run_worker`, `polecat://guides/dispatch`) live outside this repository; in-repo boundaries are [`plugins/crew/skills/library/workflows/wf-dispatch.md`](../../plugins/crew/skills/library/workflows/wf-dispatch.md) (workflow dispatch stage), [spec-partial-work-tight-loop-delivery.md](spec-partial-work-tight-loop-delivery.md) (`partial` delivery), and [../observability/observability.md](../observability/observability.md) (cross-surface telemetry).

## Isolation and delivery contract

- **Zero local persistence:** Without `--repo-dir`, each run clones into an isolated throwaway workspace and deletes it on exit; nothing written inside the container survives exit outside remote GitHub pushes, authorized PKB updates (when the launcher profile grants PKB access), and the host-side run/event store and session-log harvest.
- **Credential scoping:** The container receives only an explicit env allowlist (passed as valueless `docker run -e NAME`, never secret values on argv) and a read-only staged settings directory. Host SSH agents, ambient git credential helpers, and host `~/.claude`/`~/.gemini` are never forwarded; scoped PKB or trace-store credentials are granted only when the launcher explicitly configures them for that worker profile per the worker dispatcher's guide.
- **One baked framework build:** The image bakes one read-only released build of the framework plugins per client (`agy` default for workers; `claude` via managed settings seed; channel plugins disabled in workers, and `crew` runs its `SessionStart` metadata/staleness hook while omitting `plugins/crew/CORE.md` per [startup core routing](../agents/startup-core-routing.md)). Images are never pulled from a registry (`--pull=never`); missing images fail loudly. Task instructions arrive via the prompt and mounted workspace (`CLAUDE.md`, project skills/rules).
- **No silent delivery loss:** `run` refuses to report success when the workspace has uncommitted work, when `HEAD` moved without reaching the remote, or when a seeded `--task <id>` dispatch's transcript shows no trace of the task id (retrying once before failing loudly). Workers without PKB access never mutate PKB task status directly; the polecat service records completion, `polecat.container.exit` spans, and `polecat_events` queue entries on container reap, and keeps the final output in its run and event store (no UDS push or raw session text injection). PKB-tracked worker profiles that are granted PKB access update or release their assigned task via the PKB MCP server per [the work-unit contract](../enforcement/task-contract.md).
- **Stream separation:** Polecat progress, banners, and errors go to stderr (`--quiet` suppresses progress prose but never failure text). Headless stdout defaults to plain text with explicit `--output-format stream-json` opt-in; retry paths buffer and suppress aborted attempts so callers see one output stream.

## Image provenance and staleness contract

Baked plugins do not track uncommitted or unbuilt `/workspace` edits. To prevent silent false-green tests against stale plugins:

- **Build-time metadata:** `build/build.py` writes `.aops-image-metadata.json` into the dist root (`schema_version`, `aops_version`, `dist_source`, `commit_sha`, `short_sha`, `is_dirty`, `dist_ref`, `built_at`, and `plugins` carrying `<version>+g<short-sha>` from `build/version.py`).
- **Warn, never refuse:** Staleness surfaces warnings on stderr (unless `--quiet`), in `run.json` (`plugin_provenance`), and inside the container, but never aborts launch or alters exit codes. Release images (`remote`) are never flagged stale; `local` images are stale only when predating the highest reachable `vX.Y.Z` release tag on the workspace (falling back to SHA inequality when untagged) or when a clean-built image runs against a dirty direct-mounted workspace.
- **In-container env contract:** The launcher forwards four env vars via the `docker` process environment: `AOPS_IMAGE_PROVENANCE` (JSON record), `AOPS_IMAGE_STALE` (`0`/`1`), `AOPS_IMAGE_PLUGINS_VERSION`, and (only when stale) `AOPS_IMAGE_STALENESS_WARNING`. `plugins/crew/hooks/handlers.py` appends the plugin build version to the `SessionStart` metadata line and injects the staleness warning into session context when `AOPS_IMAGE_STALE=1`.
