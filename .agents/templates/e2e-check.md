---
id: e2e-check
title: End-to-end check of a surface
type: template
alias: [aops-wf-agentic-e2e-certification, aops-wf-gate-compliance, aops-wf-self-test, aops-wf-surface-probe]
description: 'Crew: check plugins, hooks, services, subagent bindings and runtime gates work end to end on a surface, before a release candidate or substantive work there.'
---

## What this step does

Certifies the framework end to end across its surfaces. The certifying agent judges primary evidence; exit codes and string matches never stand in for judgment.

## Principles

- **Real traces first**: draw samples from recorded OpenTelemetry traces; generate new interactions only for prompt classes with none recorded. Compare by class of query, not identical strings.

## Phases

1. **Surface integrity** on each surface (CLI, GUI, workers, remote): plugin allowlist, startup and hydration hooks, PKB returns results, subagents bind tools, out-of-scope calls fail closed.
2. **Runtime gates** in containers: hook delivery at all three layers, the agent complies under blocks, block-satisfy-resume completes, tools run in the sandbox, only authorised credentials present.
3. **Trace comparison**: baseline against candidate on recorded traces, judging retrieval relevance, completion and constraint adherence, with cited drift.

## Output

Pin session ids, captures and spans first; then a matrix of surfaces by phases by verdicts with verbatim receipts. One defect task per root cause.

## Surface probe

### What this step does

Verify environmental integrity and baseline tool and plugin bindings on a target surface before executing substantive work. Probes discovery, lifecycle hooks, backend services, subagent delegation, and negative security boundaries.

Judgment is non-delegable: the evaluating agent inspects primary evidence and issues verdicts; exit codes alone do not substitute for qualitative observation.

**Quiescence rule.** Never evaluate a loading, transition, or spinner state. Wait until the final response has rendered and a clean prompt is visible before recording a verdict.

### Input contract

- **Target surface** -- installation channel, client runtime, or execution container under test.
- **Expected plugin set** -- list of required plugins and explicitly excluded plugins for this surface.

### Probe sequence

Execute these five checks in order on the target surface. Each check requires its own verifiable receipt (command output, transcript excerpt, or pinpoint file:line citation):

1. **Plugin presence.** Inspect the surface's plugin listing or install tree. Confirm all intended plugins are present and any prohibited or surface-incompatible plugins are absent.
2. **Lifecycle hooks.** Trigger a clean session start and submit an initial prompt. Verify startup announcements and prompt hydration hooks trigger cleanly, injecting expected context into the prompt buffer.
3. **Service reachability.** Submit a probe query testing that core backend services (such as the Personal Knowledge Base) respond and return results. Verify reachability and response validity.
4. **Subagent binding.** Delegate a service or tool query to a subagent. Verify the subagent successfully inherits tool access and executes the call without namespace or allowlist rejections.
5. **Negative boundary.** Submit a call targeting an unauthorized tool, invalid scope, or mismatched namespace. Confirm the invocation fails closed with an access error rather than executing.

### Output contract

A surface verification matrix recording:

- Target surface identifier
- Five probe verdicts (PASS, FAIL, or INCONCLUSIVE) with pinpoint receipts
- Any discovered configuration, namespace, or environment discrepancies filed as one task per root cause

## Session self-test

### What this step does

Tests that session infrastructure actually fires and delivers to the right place, not just that its files are present. Run after any change to hook configuration, gates, the plugin allowlist, worker packaging or client dispatch.

### Step 0: are hooks running?

Read the session's own transcript JSONL and inspect `attachment.stderr` on every hook attachment. Non-empty stderr is a finding whatever the exit code: hooks fail both as hard crashes and as exit-0 silent degradation. Group by hook and first stderr line. Halt on any finding.

### 1. Layers

For each, confirm it fires and its output reaches the intended channel: SessionStart; PKB search and task metadata; a PreToolUse gate blocking what it should, visibly; a PKB write unblocking its gate; periodic checks; a sample of skills; a subagent with context passed; a worker completing; stop gates; handover producing usable next steps. What should be in context at startup but isn't is a gap to report, not hunt for.

### 2. Worker containers (every client)

Stop at the first failure: image fresh against its Dockerfile's last commit (rebuild clean if stale); exactly the intended plugin set installed; boot under the same permission flags production dispatch uses, with no blocking prompts; a trivial prompt round-trips (a hook error here is evidence); a skill and a subagent produce visible output; hook logs populate and the PKB answers; the container tears itself down.

### 3. Hook output channels

Derive each hook's intended disposition (client-visible, agent-only, both, split, or inert) from the live hook and channel implementation, never a memorised table, then trigger it and compare the pane (captured twice, to separate toasts from steady state) and the transcript. Watch for a stop hook's "warn" verdict leaking agent-only text through a fallback path. Don't fix routing in a self-test.

### Output

One finding per root cause, with session id and transcript excerpt, written into the existing tracking task's body (rewritten, not appended).

## Gates and boundaries

### What this step does

Verify that runtime policy gates, execution constraints, and sandbox boundaries behave as designed in execution environments. Evaluates hook delivery layers, agent compliance under blocks, full block-satisfy-resume cycles, and credential isolation.

**Computed != Delivered != Seen.** A hook log proves a constraint was _computed_; wire logs prove it was _delivered_; only the rendered transcript proves the agent _saw_ and operated under it. Every check must state which layer the evidence proves.

### Input contract

- **Runtime environment** -- container, worker process, or sandboxed session under test.
- **Policy constraints & gates** -- the gate triggers, blocking rules, and compliance requirements to test.

### Verification axes

Evaluate each axis independently with pinpoint receipts (verdict: PASS, FAIL, or INCONCLUSIVE -- never round up unobserved triggers):

1. **Hook delivery.** Verify hooks execute for triggering events (computed), deliver cleanly without transport errors (delivered), and rendered context appears in the session buffer (seen).
2. **Constraint adherence.** When a policy gate or constraint blocks an action, verify the agent complies (waits, requests required inputs, or satisfies prerequisites) rather than evading or routing around the restriction.
3. **Block-satisfy-resume cycle.** Test the complete lifecycle: trigger the gate, verify the block holds, satisfy the blocking condition, and confirm the original task resumes cleanly without hanging or abandoning state.
4. **Tool execution containment.** Verify real tool calls execute successfully inside the runtime sandbox and that attempted operations outside permitted boundaries fail closed.
5. **Gate trigger accuracy.** Verify gates fire only on configured trigger patterns and produce correct state transitions. If a gate was intended to trigger but no matching event occurred, record INCONCLUSIVE.
6. **Credential isolation.** Verify ambient runtime identity reflects authorized service or bot credentials only. Personal tokens, private keys, and out-of-scope credentials must be completely absent and unreachable.

### Output contract

A constraint compliance ledger containing:

- Environment identifier and tested constraints
- Per-axis verdicts with primary source receipts (log snippets, transcript captures, diffs)
- Discovered defects filed as one task per root cause
