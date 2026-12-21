---
title: Clean-sheet modular decentralised architecture
status: draft
---

# Clean-sheet modular decentralised architecture

Target architecture for separating cognitive tooling, claim verification, knowledge storage, and isolated execution into standalone, reusable open-source components with zero personal-host coupling.

## Architectural invariants

1. **Touch-and-release sessionless ingress**: no interactive harness holds unspoken workflow state in session memory or waits as a permanent owner. Each ingress turn updates or creates the parent task, queues ready execution steps, and exits; completions hydrate just-in-time on whichever surface opens next.
2. **Zero-hook, MCP-only isolated workers**: disposable worker containers carry zero plugins, zero in-session hooks, and zero local knowledge-base CLI binaries. All knowledge and task operations run over MCP tools. Workers finish their brief and exit immediately; downstream review, merge, deployment, and human decisions are wired into the task graph at dispatch time.
3. **Provenance at two server boundaries**: formal claim adjudication moves out of per-turn client hooks and runs at (a) **task closure** (two-phase settlement webhook on task release) and (b) **direct human replies** (outbound channel or HTTP stop gate).
4. **Unprejudiced tribunal without format gates**: the claim-checking service receives a clean closed record (zero workspace or caller bias), accepts any format, restates arguments itself, and refuses only empty, oversized, or control-character input. Substantive judgment runs via a fast HTTP API (synchronous user replies) or a bare headless CLI (asynchronous task closure).
5. **Stigmergic choreography over central coordinators**: agents coordinate across typed per-project event feeds watched by a zero-token role reactor using atomic compare-and-swap claiming, rather than idle multi-agent chat loops or central coordinator sessions.

## Standalone module separation

| Component | Role | Contract |
| :- | :- | :- |
| **Claim-checking service** | Administrative-law adjudication on the face of the record | Stateless MCP + HTTP service (`POST /adjudicate`, `verify_claims`); trusts first-hand testimony, requires attribution on relays, checks lookup freshness, and avoids mechanical format gates. |
| **Knowledge-base server (plain CRUD)** | Plain-Markdown epistemic graph, ranking engine, and event feed | Kept cleanly separate from runtime orchestration: 7 primitives (`index`, `knowledge`, `work`, `contact`, `task`, `target`, `log`), CAS section updates, SSE per-project event feed, search, and a generic release verifier webhook. |
| **Container worker runner** | Zero-token stigmergic container and git-worktree dispatcher | Watches event feeds, claims explicitly leased role tasks via CAS, launches bare MCP-only containers, exports exit logs to OpenTelemetry, and auto-releases crashes. |
| **Context-recovery UI** | Low-friction executive-function dashboard | Fast SSR directly over the MCP graph and event feed (zero trace-database scraping or page-load LLM calls): recall facets, single-card focus rescue, live event stream, clickable verdict trails, and one-click dispatch. |
| **Literature MCP server** | Scholarly discovery, ingestion, and hybrid search | Standalone MCP server for bibliographic lookup, fail-safe ingestion, deduplication, and full-text search. |
| **Thin persona and skill packs** | Harness-agnostic reasoning skills and portable adapters | This repository: source on `dev`, built distribution on `main`, thin provenance adapters, argument analysis skills, and reusable workflow templates. |

## Warm-container async supervision and two-phase settlement

- **Zero synchronous retry wrappers**: workers call task release with `wait=false` and exit immediately; no worker RAM stays pinned while adjudication runs.
- **Two-phase settlement**: on `wait=false`, the knowledge-base server persists the handback, moves the task to `settling` (blocking premature downstream unblocking), and returns `202 Accepted`. A background task pairs the frozen task `Ask` and `Acceptance` criteria with the handback and runs the claim checker.
- **Warm grace TTL and continuation**: the container runner retains the exited worker's workspace volume and session state for a short grace TTL (default 10--15 minutes). On `PASS`, the task transitions `settling -> done` with its verdict ID, emits `task.done`, and reaps the volume. On `REVISE` (or abrupt `in_progress` exit), the task reverts `settling -> in_progress` with the critique and emits `task.remanded`, waking the warm session (capped at 2 wakes) so the same agent closes the gap or narrows truthfully to `partial`.
- **Live user replies**: outbound user-facing adapters invoke the same claim-checking contract synchronously (`wait=true`) with the verbatim user prompt as `ask`.

## Explicit dispatch leases

A task `parent` edge represents organizational hierarchy, never an execution batch. Automated event reactors must not walk `parent` trees or ambiently auto-claim arbitrary `ready` tasks. Automatic progression applies strictly to explicit leaf task IDs enrolled in a bounded `dispatch_chain` lease (for example, `[build_task, review_merge_task]`, capped at 5 leaf tasks, rejecting non-task primitives, parent nodes, or human-assigned tasks). Cohesive work stays a single task rather than artificial micro-task chains.
