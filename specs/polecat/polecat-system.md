---
id: polecat-system
title: "Polecat System: Ephemeral Agent Containers"
type: spec
status: ready
tier: polecat
depends_on: []
tags: [spec, polecat, architecture]
---

# Polecat System: Ephemeral Agent Containers

Polecat runs one agent CLI invocation inside a totally disposable Docker container, on an
isolated throwaway git clone, so dispatched work never touches the caller's own checkout or
host credentials. Nothing written inside a polecat container or its clone is persisted on
exit except what is saved to GitHub or written to the PKB (alongside host-harvested session
logs); interactive-container `scratch` folders belong strictly to interactive containers and
are never mounted in or accessible to polecats. It is a single command -- `polecat run` --
not a task-claiming service. A polecat container has strictly limited permissions: it runs only the
framework build baked into its image (Guarantee 5) and holds only the forwarded
credentials (Guarantee 2). The worker receives the full task as its
prompt, in an `agy` session calibrated to task complexity and importance, and does
the work in its one repository. Task lifecycle is the polecat service's job: as
each container is reaped, it writes the completed task to the PKB, with the
worker's final output message, and uploads the whole session log to the trace
store in one batch. The crew, which claims tasks and reviews work, runs in crew
containers, not in polecats.

This file is the umbrella. The individual designs are
[base-ref resolution](spec-base-ref-resolution.md),
[image staleness detection](spec-image-staleness-detection.md),
[partial-work delivery](spec-partial-work-tight-loop-delivery.md),
[interactive tmux driving](tmux-interactive-driving.md),
[observability across dispatch surfaces](../observability/observability.md), and
[silent failure detection](spec-silent-failure-detection.md).

## Giving Effect

The container launcher (`scripts/polecat`) and worker image are maintained outside this repository and supplied by the installer, together with the Docker MCP server (`polecat_run_container`) registered behind the `services` portal.

- [[plugins/sara/skills/dispatch/SKILL.md]] -- coordinator-side: the dispatch skill that starts
  polecat workers on queued tasks via the Docker MCP server (`polecat_run_container`) or the
  host launcher (`scripts/polecat`)
- [[.agents/skills/debug/SKILL.md]] -- the operational skill for driving a
  `polecat run` container interactively via tmux

## What `run` does

1. Resolves `POLECAT_HOME` (cache root) and the container image reference -- both
   required, from the environment or the operator's polecat config file; no
   default.
2. Resolves the workspace: `--repo-dir` mounts a host path exactly as given
   (caller owns isolation); `--project` looks the project up in
   `<polecat_home>/local.yaml`'s `paths` map.
3. Unless `--repo-dir` was given, clones the resolved repo (`git clone --local
   --no-checkout`) into `$POLECAT_HOME/worktrees/<session-id>`, checks out
   `polecat/<session-id>` at the base commit, and repoints `origin` at the host
   repo's own remote -- so a push from inside the container reaches the real
   remote and nothing the container does is visible in the host checkout until
   pushed. This clone is deleted again when `run` exits, success or failure.
   Base commit selection, and its remote-freshness rule, are
   [spec-base-ref-resolution.md](spec-base-ref-resolution.md).
4. Stages a per-session credential/settings directory (an optional worker model
   override, and -- when `GEMINI_CONFIG_DIR` is set -- a
   secret-stripped copy of the agy/Gemini CLI's own auth files) and mounts it
   read-only at `/tmp/staging`; `entrypoint.sh` merges it into `$HOME` inside the
   container.
5. Forwards a fixed environment allowlist (git author/committer identity,
   `CI`/`NONINTERACTIVE`, the Claude OAuth token, the bot GitHub token) -- no PKB
   or trace-store credential -- and denies every other git credential path
   (`GIT_ASKPASS=true`, empty `SSH_AUTH_SOCK`, `GIT_SSH_COMMAND=false`,
   `GIT_TERMINAL_PROMPT=0`) -- auth resolves from the forwarded token or not at all.
   cope's evaluator (`COPE_EVALUATOR_URL/PROTOCOL/MODEL/API_KEY/TIMEOUT`) is
   forwarded the same way, with one configured fallback: an unset host variable
   falls back to the operator's polecat config file's own `cope:` block
   (`resolve_cope_evaluator`) rather than depending only on what happened to be
   exported in the invoking shell. Absent both, cope runs unconfigured in the
   container -- a legitimate no-op, not a fault. Every one of these names is
   passed as a valueless `docker run -e NAME`, with the value supplied through
   the `docker` process's own environment, because argv is world-readable in the
   host process table for the life of the container: a value on the command line
   is a value published to every local process. Only `CONTAINER_SET_ENV` -- the
   container-internal paths and flags, never a credential -- carries its value
   on argv.
6. Evaluates image staleness and emits the provenance banner
   ([spec-image-staleness-detection.md](spec-image-staleness-detection.md)).
7. Runs `docker run --rm --pull=never` as the invoking host UID, with the
   workspace mounted at `/workspace`, the staging dir read-only, and the session
   log directory bind-mounted straight into the agent's own session-state path so
   logs and transcripts are visible on the host live, not just at container exit.
   When the operator's config names a `rules_dir` (or `$POLECAT_RULES_DIR` is
   set), that host directory is mounted read-only at the container's own
   `/etc/cope/rules` (`ENV COPE_USER_RULES_DIR=/etc/cope/rules`), which is what makes cope's user-scoped rules reach a container;
   absent, the container simply has no user-scoped rules, and a configured-but-unreadable
   directory is a hard failure before any container starts. The image is never
   pulled from a registry -- it must already be built locally or CI-produced; a
   missing image is a hard failure with an actionable message.
8. Builds the inner command from `AGENT_CMD` (`claude`, `agy`, `shell`/`bash`,
   `sleep`, or any other passthrough binary). With `--task <id>` and no explicit
   prompt: launches an `agy` session calibrated to task complexity and importance,
   seeded with the full task, which names the task id. Every dispatch without `-i` runs headless
   (`--print`), whatever the host's stdin is, so the container exits when the agent's
   loop completes rather than idling forever; `-i` is the only way into the interactive UI.
   An `agy` dispatch also gets an optional `--print-timeout`: `polecat.yaml`'s `timeout`
   supplies that value on _every_ headless dispatch.
9. On completion, verifies delivery before reporting success (Guarantee 3), then
   writes `run.json`. As the container is reaped, the polecat service writes the
   completed task to the PKB, with the worker's final output message, and uploads
   the session log to the trace store.

## Guarantees

1. **Isolation and zero local persistence.** Every `run` executes in a totally
   disposable container (`docker run --rm`) and, without `--repo-dir`, works on its
   own throwaway clone torn down when the invocation ends; nothing an agent does is
   visible in the host checkout until it pushes to the real remote.
   Interactive-container `scratch` folders belong strictly to interactive containers
   and are never mounted in or accessible to polecats, and nothing an agent writes
   inside the container survives exit except what is saved to GitHub or written to
   the PKB (plus the host-side session transcript/log harvest).
2. **Credential scoping.** The container never receives the host's SSH agent,
   ambient git credential helpers, or the host's own `~/.claude`/`~/.gemini`
   config -- only the forwarded env allowlist and the staged, secret-stripped
   settings.
3. **No silent delivery loss.** `run` refuses to report success when the
   workspace has uncommitted work, when `HEAD` moved but the new commit is not
   present on the remote (matching a remote ref tip, or reachable on a remote
   branch after fetch), or when a seeded dispatch's transcript shows no trace of
   the task it was given.

   The transcript check exists because a dropped seed and a completed task look
   identical from outside: if the prompt never reached the agent the container
   still exits zero with an unchanged workspace -- exactly the shape the workspace
   check accepts as a legitimate no-op. So for a seeded `agy` dispatch (`--task
   <id>`, no explicit prompt) `run` scans the session's transcripts and logs for
   the task id, retries the whole dispatch once if absent, and on a second miss
   fails loudly naming the task and the session directory.

   The worker cannot write task status. The polecat service writes it when the
   container is reaped, so a run that `run` refused to report as successful is
   never written as `done`.
4. **No registry drift.** `run` never pulls the image; it fails loudly if the
   named image isn't already present locally.
5. **One baked framework build.** The image installs one released build of the
   framework plugins, read-only, for each client. For `agy`, the workers'
   default, every plugin except those meant only for crew containers is
   installed in its plugin directory and loads in every session. For
   `claude`, the plugins sit in a plugin seed and managed settings enable them
   for every session; plugins meant only for crew containers or for a channel
   session are in the seed but not enabled in a worker. No mount registers a
   marketplace, and a worker never takes another build: running a development
   build is a crew-container step
   ([tmux-interactive-driving.md](tmux-interactive-driving.md), "Dev-loop").
6. **Instructions come from the plugins, the prompt and the workspace.** The full task
   arrives as the prompt. Project skills, `CLAUDE.md` and project
   rules reach the agent from the mounted workspace, and `rules_dir` mounts a host
   rule directory; the workspace clone tracks the host repo's `HEAD`, so a
   committed change to host-side instruction files is live in the next `run`
   with no rebuild.
7. **Stream separation.** Polecat's own prose -- progress, banners, `fail()` -- goes
   to stderr, never stdout, so a caller can pipe the inner agent's output
   unmodified. `--quiet`/`-q` suppresses polecat's stderr progress prose,
   including the `Workspace:` and `Session logs:` lines that locate a run's state.
   `fail()` output is exempt, because an exit code alone is not a reliable failure
   signal here -- agy can exit 0 on internal error -- so error text must survive
   `--quiet`. The `Workspace:`/`Session logs:`/`Running:` lines are the evidence
   [`debug`](../../.agents/skills/debug/SKILL.md) requires a run to report, so
   `--quiet` and that skill are mutually exclusive by construction: the flag is off
   by default and no debug procedure passes it.
8. **Plain-text stdout contract, opt-in stream-json.** Headless dispatches default
   to plain text on stdout, not a JSON event stream. `--output-format stream-json`
   is the explicit opt-in (`claude` accompanied by `--verbose` as the CLI requires;
   `agy` using native `--output-format stream-json`). Exactly one output stream
   reaches stdout per invocation: on the seed-verification retry path, aborted
   attempt output is buffered and suppressed so callers never receive
   concatenated streams.
9. **Completion record and event observability.** Container exit is recorded by
   the exit listener, exported as OpenTelemetry `polecat.container.exit` spans,
   and enqueued in the `polecat_events` event queue. There is no direct UNIX
   domain socket (UDS) push or raw text injection into agent sessions;
   downstream supervisors and reconcile passes consume completion events from
   the event queue or trace store via the operational dashboard daemon bridge.

## What `run` does not do

There is no detached container mode -- detaching is the wrapping tmux session's
job; `polecat run` is strictly a single synchronous script returning results on
stdout, quiet by default. There is no `start`, `finish`, `crew`, `nuke`, `swarm`,
`list`, `init`, or `sync` subcommand, no bare-mirror registry under a `.repos/`
directory, no shared interactive-container `scratch` mount, no workspace or local
container file that survives past a single invocation, and no claiming,
PR-filing, or status-setting performed by the CLI itself. Those either don't exist
or belong to the polecat service and the crew, outside the container. There is no UDS socket push or interactive
session injection of completion strings (such as `[polecat-exit]`); completion
events are retrieved from the durable queue or observability spans by
higher-level services.
