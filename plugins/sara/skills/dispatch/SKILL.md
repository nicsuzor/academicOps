---
name: dispatch
description: Start isolated worker containers on queued tasks without rewriting them when the composed workflow routes work to a polecat container. Use for headless worker container dispatch. Exclude for task intake, placement, or interactive queue selection.
---

# /dispatch -- Dispatch Worker Containers

The task record is the whole message to the isolated worker container; dispatch ready tasks without rewriting them when the composed workflow routes work here.

Every dispatched polecat lives in a totally disposable container (with one baked read-only plugin build and worker-scoped credentials) and receives the full task as its prompt. Interactive-container `scratch` folders belong strictly to interactive containers and are inaccessible to polecats; nothing in a polecat container persists on exit except what is saved to GitHub or the PKB.

## 1. Verify Readiness & Satisfiability

Read each named task (or ready children of a parent container). A task is ready when `status: queued`, no open `needs` dependencies remain, no worker container is already running on the same task ID, and its body carries composed `## Instructions` prepared by the composed workflow so the worker can complete it from the prompt and its one repository alone. Request missing composed instructions from the caller as a clarification. If an unlinked task covers overlapping subsystem artifacts, start the handed worker and report the overlap to the caller as a clarification.

Start a worker on the handed task unless a constitutional halt binds (`closure`, `data-boundaries`, or `exercise-authority` Exceptions 1-4):

- **Gap or external post-exit criteria**: If a criterion appears unreachable before `done` (independent review, PR merge, host deployment, user approval, or an interactive `scratch` / local-only path inaccessible to a disposable polecat) or another non-constitutional gap exists, start the worker and send the gap to the caller as a clarification -- never decline handed work.

## 2. Launch Containers

Apply any ownership or return-routing fields specified by the composed workflow before launching containers; the composed workflow decides how completed work routes.

Launch one isolated worker container per ready task in parallel via `polecat_run_container`, passing `task_id`, `repo`, `dispatcher`, and the deployment's required `environment` settings only (omit `image` unless overriding the server default; the polecat service seeds the worker's prompt with the full task). Never pass `command` or a custom prompt, even if exposed by the tool schema; custom prompts are allowed only in crew containers launched manually by the user.

- **Model**: Always pass a model. When the caller or task names a model (or tier/alias such as `flash-lite` or `flash`), honour it (resolving aliases or tiers from the PKB note whose title begins `Polecat dispatch policy`); otherwise use the policy note's Hydrogen default for the task's complexity and importance. If no matching policy note exists or yields a model, halt and report.
- **`environment`**: The launch tool's `environment` argument holds the variables the worker container starts with, not your own session's environment. Put the chosen model in it as `AGY_MODEL`. A polecat's `AGY_MODEL` takes only the Hydrogen ids from the launch section of that policy note unless the requester names another model; the in-session tiers (`flash`, `flash_lite`, `pro`) never apply to it, and `"flash"` or `"flash-lite"` in a request means Hydrogen.

Containers start asynchronously; assume execution proceeds unless an immediate launch error returns. On launch failure, halt immediately and report the task ID and error verbatim.

## 3. Report and Stop (Fire-and-Forget)

Report each dispatched task (title, ID, launched) and end your turn immediately. Never wait for container completion, block on event streams, or spin in shell polling or `sleep` loops; the polecat service records each completed task where configured by the workflow and dispatch service, and this skill runs no completion sweep.
