---
name: dispatch
description: Start isolated worker containers on queued tasks without rewriting them when the composed workflow routes work to a polecat container. Use for headless worker container dispatch. Exclude for task intake, placement, or interactive queue selection.
---

# /dispatch -- Dispatch Worker Containers

The task record is the whole message to the isolated worker container; dispatch ready tasks without rewriting them when the composed workflow routes work here.

Every dispatched polecat lives in a totally disposable container (with one baked read-only plugin build and worker-scoped credentials) and receives the full task as its prompt. Interactive-container `scratch` folders belong strictly to interactive containers and are inaccessible to polecats; nothing in a polecat container persists on exit except what is saved to GitHub or the PKB.

## 1. Verify Readiness & Satisfiability

Read each named task (or ready children of a parent container). A task is ready when `status: queued`, no open `needs` dependencies remain, no worker container is already running on the same task ID, and its body carries composed `## Instructions` prepared by the composed workflow so the worker can complete it from the prompt and its one repository alone. Request missing composed instructions from the caller as a clarification. If an unlinked task covers overlapping subsystem artifacts, start the handed worker and report the overlap to the caller as a clarification.

Start a worker on the handed task unless a constitutional halt (`closure`, `data-boundaries`, or `exercise-authority` Exceptions 1-4) or missing container capability binds:

- **In-container capability gate**: Refuse `polecat_run_container` launch back to the caller -- routing the task to a crew container or to the host per the local PKB note titled `Polecat dispatch policy` -- when the task's goal requires host Docker access, host filesystem or process state, crew-only MCP upstreams or credentials denied to worker tokens per that policy, or a local-only / interactive-`scratch` primary destination.
- **Post-exit criteria or non-capability gaps**: If only post-exit acts (independent review, PR merge, host deployment, user approval), incidental interactive `scratch` convenience paths where core deliverables persist in GitHub or the PKB, or other non-capability gaps appear unreachable before `done`, launch the bare polecat and send the gap to the caller as a clarification -- never decline eligible handed work.

## 2. Launch Containers

Apply any ownership or return-routing fields specified by the composed workflow before launching containers; the composed workflow decides how completed work routes.

Launch one isolated worker container per ready task in parallel via `polecat_run_container` (see the local PKB note titled `Polecat dispatch policy` for exact MCP server/tool invocation and worker-token rules), passing `task_id`, `repo`, `dispatcher`, `base` (the task's or repository's configured integration base branch when applicable), and the deployment's required `environment` settings only (omit `image` unless overriding the server default; the polecat service seeds the worker's prompt with the full task). Never pass `command` or a custom prompt, even if exposed by the tool schema; custom prompts are allowed only in crew containers launched manually by the user.

- **Model**: Always pass an explicit policy-approved model. Resolve any named model, tier, or alias (or the default for the task's complexity and importance) from the user's PKB model-selection policy and the launch section of the PKB note titled `Polecat dispatch policy`. Never guess model names, omit the model so a worker or subagent silently inherits an unapproved or expensive default, or pick models outside user policy; if no policy note yields a concrete model, halt and report.
- **`environment`**: The launch tool's `environment` argument holds the variables the worker container starts with, not your own session's environment. Put the chosen model in it as `AGY_MODEL`, using only concrete launch model IDs approved by that policy unless the requester explicitly names another launch model; never pass an unmapped in-session subagent tier directly.

Containers start asynchronously; assume execution proceeds unless an immediate launch error returns. On launch failure, trace the cause first without substituting a fallback model: a refusal from bad input is correct tool behaviour (for example, a polecat launch with no model where the tool says there is no default model, or passing the key `MODEL` where `AGY_MODEL` is needed)--fix the input and retry, or report the mistake as your own. Report only a failure that survives correct input as a tool fault with the task ID and error details.

## 3. Report and Stop

Report each dispatched task (title, ID, launched) and end your turn immediately: a container job runs outside your session and cannot be awaited here (unlike child runs inside your own session). Never wait for container completion, block on event streams, or spin in shell polling or `sleep` loops; the polecat service records completed tasks where configured by the workflow and dispatch service, and this skill runs no completion sweep.
