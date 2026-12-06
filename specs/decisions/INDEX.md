# Architectural Decision Records

This directory contains the current-state Architectural Decision Records (ADRs) for this project, formatted according to [Markdown Architectural Decision Records (MADR)](https://adr.github.io/madr/) and governed by [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md).

## Decision Index

| ID | Date | Title | Status | Summary Rationale |
| :- | :- | :- | :- | :- |
| [ADR-0001](0001-use-madr-for-architectural-decisions.md) | 2026-11-08 | Use MADR for Architectural Decisions | Accepted | Track git-local rationale separately from specs without external PKB dependencies. |
| [ADR-0002](0002-distinguish-pkb-graph-edge-purposes-and-enforce-parsimony.md) | 2026-11-09 | Distinguish PKB Graph Edge Purposes and Enforce Parsimony | Accepted | Separate weight flow (`serves`), sequencing (`needs`), and clustering (body wikilinks); retire `supports` and ban leaf `serves` edges. |
| [ADR-0003](0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md) | 2026-11-20 | Retire Mechanical Premise-Check Parser and Adopt Administrative-Law Review | Accepted | Retire mechanical parser; adopt closed-record formal compliance review; thread wakes arm the gate. |
| [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md) | 2026-11-27 | Align Subagent Gate Arming to Single Report Delivery | Accepted | Arm once at caller delivery across message and tool-return surfaces; suppress non-report envelopes. |
| [ADR-0005](0005-adopt-names-then-record-argdown-handback-layout-and-typed-verdict-blocks.md) | 2026-11-30 | Adopt Names-Then-Record Argdown Handback Layout and Typed Verdict Blocks | Accepted | Unify Argdown grammar in `argdown-toulmin` with names-then-record layout and typed verdict blocks. |
| [ADR-0006](0006-gate-thread-and-coordinator-traffic-both-ways-and-record-untraced-verdicts.md) | 2026-11-30 | Hold Outbound Messaging Tools While Armed and Record Untraced Verdicts | Accepted | Hold outbound messaging tools while armed, check purpose fit, and log untraced verdicts locally when no OTel endpoint exists. |
| [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) | 2026-11-24 | Isolate Container Workers and Compose Their Instructions Before Dispatch | Accepted | Compose one self-contained brief per task; isolate containers from PKB and user credentials. |
| [ADR-0010](0010-correlate-mcp-calls-through-trace-context-not-session-id-arguments.md) | 2026-11-28 | Correlate MCP Calls Through Trace Context, Not Session ID Arguments | Accepted | Replace `session_id` tool arguments and input rewriting with W3C `traceparent` and `baggage`. |
| [ADR-0014](0014-curate-the-auto-mode-classifier-rules-per-action.md) | 2026-11-23 | Curate the Auto-Mode Classifier Rules per Action | Accepted | Keep axioms as instructions; declare curated per-action `allow`, `soft_deny`, and `hard_deny` rules in `ida`. |
| [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) | 2026-12-03 | Decide Framework Changes in a Strategic Record, Reviewed Before and After Building | Accepted | Read authoritative sources and decision records first; govern framework changes via risk-sized pre/post reviews and delivery/leakage checks. |
| [ADR-0022](0022-enforce-proportionately-by-the-regulatory-pyramid.md) | 2026-12-03 | Enforce Proportionately by the Regulatory Pyramid | Accepted | Default to clear instructions; escalate to mechanisms only on measured patterns with a spec and decision history. |
| [ADR-0023](0023-adopt-role-scoped-micro-portals-and-off-agy-sweep-routing.md) | 2026-12-02 | Adopt Role-Scoped Micro-Portals and Off-agy Sweep Routing | Accepted | Split the mega-portal into role portals, move CAD bridges local-only, and route sweeps off `agy`. |
| [ADR-0024](0024-ship-agy-launcher-as-worker-agent.md) | 2026-12-02 | Ship the agy Launcher as a Claude-Only Worker Agent | Accepted | Ship `agy` launcher as Claude-only `worker` agent paired with `agy`-only `headless-bare` profile in `plugins/ida/agents/`. |
| [ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md) | 2026-12-02 | Scope Tasks to One Session and Route Task Creation and Fact Filing Through the Custodian | Accepted | Bound tasks to one session, restrict child tasks to same-session blockers, and route search-first creation and in-place filing through the custodian. |
| [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md) | 2026-12-06 | Consolidate Core Framework and Thin the Instruction Layer | Accepted | Merge `crew` and `craft` into `ida`, strip `tools` hooks, scope `ida-telegram` to `claude`, and thin `.agents/rules/` to 4 files. |

## Guidance for Agents

- **Pre-Design Check**: Before authoring new specifications (`wf-spec`) or proposing architectural components, scan the table above to identify existing constraints, settled trade-offs, and previously rejected alternatives.
- **On-Demand Reading**: Read only the specific ADR files relevant to the active subsystem. Do not load all ADR files into routine operational contexts.
- **Authoring**: Use the minimal template from the `/madr` skill ([`template.md`](../../plugins/tools/skills/madr/template.md)) to draft new decisions. Ensure titles are active imperative and filenames follow `NNNN-<slug>.md`.
