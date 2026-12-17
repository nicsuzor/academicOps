---
name: dispatch
description: Start isolated worker containers on queued tasks without rewriting them. Use for headless worker container dispatch. Exclude for task intake, placement, or interactive queue selection.
---

# /dispatch -- Dispatch Worker Containers

The task record is the whole message to the isolated worker container; dispatch ready tasks without rewriting them.

Every dispatched polecat lives in a disposable container and receives the full task as its prompt. Nothing in a polecat container persists on exit except what is saved to GitHub or the PKB.

## 1. Verify Readiness & Satisfiability

Read each named task (or ready children of a parent container). A task is ready when `status: queued`, no open `needs` dependencies remain, no worker container is already running on the same task ID, and its body carries composed `## Instructions` so the worker can complete it from the prompt and its one repository alone. Request missing composed instructions from the caller as a clarification. If an unlinked task covers overlapping subsystem artifacts, start the handed worker and report the overlap to the caller as a clarification.

Start a worker on the handed task unless a constitutional halt or missing container capability binds. When the caller relays the user's approval for dispatching a named task (or the task's `## Ask` quotes the user's approval for its named action), proceed within that named scope without re-asking; the approval covers only the named task or action, never wider or later ones:

- **In-container capability gate**: Refuse `polecat_run_container` launch back to the caller when the task's goal requires host Docker access, host filesystem or process state, denied credentials, or a local-only primary destination.
- **Post-exit criteria or non-capability gaps**: If only post-exit acts (independent review, PR merge, host deployment, user approval) or other non-capability gaps appear unreachable before `done`, launch the polecat and report the gap to the caller -- never decline eligible handed work.

## 2. Launch Containers

Launch one isolated worker container per ready task in parallel via `polecat_run_container`, passing `task_id`, `repo`, `dispatcher`, `base` (the configured integration base branch when applicable), and required `environment` settings only (omit `image` unless overriding the server default). Never pass `command` or a custom prompt, even if exposed by the tool schema.

- **Model**: Always pass an explicit policy-approved model. Resolve any named model, tier, or alias from the user's PKB model-selection policy. Never guess model names, omit the model, or pick models outside user policy; if no policy note yields a concrete model, halt and report.
- **`environment`**: Put the chosen model in `environment` as `AGY_MODEL`, using only concrete launch model IDs approved by policy unless the requester explicitly names another launch model.

Containers start asynchronously. On launch failure, trace the cause first without substituting a fallback model; fix bad input and retry, or report failures that survive correct input with the task ID and error details.

## 3. Report and Stop

Report each dispatched task (title, ID, launched) and end your turn immediately. Never wait for container completion, block on event streams, or spin in shell polling or `sleep` loops.
