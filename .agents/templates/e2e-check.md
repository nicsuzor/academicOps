---
id: e2e-check
title: End-to-end check of a surface
type: template
alias: [aops-wf-agentic-e2e-certification, aops-wf-gate-compliance, aops-wf-self-test, aops-wf-surface-probe]
description: 'Crew: check plugins, hooks, services, subagent bindings and runtime gates work end to end on a surface, before a release candidate or substantive work there.'
---

## What this step does

Certifies the framework end to end across its surfaces (CLI, GUI, workers, remote). The certifying agent inspects primary evidence and judges directly; exit codes and string matches never stand in for judgment.

## Principles

- **Real traces first**: Draw samples from recorded OpenTelemetry/Phoenix traces; generate new interactions only for prompt classes with none recorded, comparing by query class rather than identical strings.
- **Quiescence rule**: Never evaluate a loading, transition, or spinner state; wait until the final response has rendered and a clean prompt is visible.
- **Computed != Delivered != Seen**: Hook logs or Phoenix spans prove a constraint was _computed_; wire logs prove it was _delivered_; only rendered output or session trace proves the agent _saw_ and complied with it. State which layer each receipt proves.

## Phases

1. **Surface integrity & lifecycle hooks** (for each target surface against its expected plugin set):
   - **Plugin presence**: intended plugins are present; prohibited or surface-incompatible plugins are absent.
   - **Hooks & telemetry**: trigger a clean session start and initial prompt, confirming SessionStart and hydration hooks fire cleanly and inspecting Phoenix traces/hook telemetry for any non-empty `stderr` (even on exit-0). Halt on any hook error.
   - **Service reachability & subagent binding**: verify core services (such as the PKB) respond validly, and a delegated subagent inherits tool access without allowlist rejections.
   - **Negative boundary**: confirm an unauthorized tool, invalid scope, or mismatched namespace call fails closed.
2. **Runtime gates & worker containers** (when validating runtime policy gates, hooks, or container dispatch):
   - **Container health**: verify images are current against their last commit, boot under production permission flags without blocking prompts, execute a trivial prompt cleanly, populate hook telemetry and PKB responses, and tear down cleanly.
   - **Output channels**: derive each hook's intended disposition (client-visible, agent-only, both, split, or inert) from live hook/channel code, trigger it, and check pane vs trace output (watching for stop-hook warn leaks). Do not fix routing in a self-test.
   - **Policy & sandbox axes** (score `PASS`, `FAIL`, or `INCONCLUSIVE` -- never round up unobserved triggers): verify hook delivery across computed/delivered/seen layers, agent compliance under blocks, full block-satisfy-resume cycles, sandbox tool containment, gate trigger accuracy, and credential isolation (service/bot tokens only; personal tokens and private keys absent and unreachable).
3. **Trace comparison** (when validating a candidate against a baseline): compare recorded Phoenix traces across both for retrieval relevance, completion, and constraint adherence, citing drift.

## Output contract

Pin session IDs, captures, and Phoenix span/trace references first, then a surface-by-check verdict matrix (`PASS`, `FAIL`, or `INCONCLUSIVE`) with pinpoint receipts (command output, trace excerpt, or `file:line`). Return findings in the run report or release summary (or the task's `## Output` destination if named; never write findings into the task body), filing discovered defects as one task per root cause.
