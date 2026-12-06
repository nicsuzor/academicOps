# Architectural Decision Records

Current-state MADRs for academicOps ([`architectural-decision-records.md`](../meta/architectural-decision-records.md)). Scan before proposing changes; read relevant ADRs only.

| ID | Status | Summary |
| :- | :- | :- |
| [ADR-0001](0001-use-madr-for-architectural-decisions.md) | Accepted | Git-local MADR records; no PKB dependency. |
| [ADR-0002](0002-distinguish-pkb-graph-edge-purposes-and-enforce-parsimony.md) | Accepted | Separate `serves`, `needs`, wikilinks; ban leaf `serves`. |
| [ADR-0003](0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md) | Accepted | Retire mechanical parser; closed-record review and hearsay gate. |
| [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md) | Accepted | Arm hearsay gate once at caller delivery; suppress non-reports. |
| [ADR-0005](0005-adopt-names-then-record-argdown-handback-layout-and-typed-verdict-blocks.md) | Accepted | Standardise `argdown-toulmin` names-then-record layout and typed verdicts. |
| [ADR-0006](0006-gate-thread-and-coordinator-traffic-both-ways-and-record-untraced-verdicts.md) | Accepted | Hold outbound messaging while armed; log untraced verdicts locally. |
| [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) | Accepted | Compose one brief per task; isolate containers from PKB/credentials. |
| [ADR-0010](0010-correlate-mcp-calls-through-trace-context-not-session-id-arguments.md) | Accepted | Correlate MCP via W3C `traceparent`/`baggage`, not `session_id` args. |
| [ADR-0014](0014-curate-the-auto-mode-classifier-rules-per-action.md) | Accepted | Curate per-action auto-mode classifier rules in `ida`. |
| [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) | Accepted | Govern framework changes via `VISION.md`, ADR-first design, risk-sized review. |
| [ADR-0022](0022-enforce-proportionately-by-the-regulatory-pyramid.md) | Accepted | Default to instructions; escalate via pyramid and leakage map. |
| [ADR-0023](0023-adopt-role-scoped-micro-portals-and-off-agy-sweep-routing.md) | Accepted | Split role micro-portals; run CAD local-only; route sweeps off `agy`. |
| [ADR-0024](0024-ship-agy-launcher-as-worker-agent.md) | Accepted | Ship `agy` launcher as Claude-only `worker` with `headless-bare`. |
| [ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md) | Accepted | Scope tasks to one session; route creation via custodian. |
| [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md) | Accepted | Merge `crew`/`craft` into `ida`, hookless `tools`, thin `.agents/rules/`. |
| [ADR-0033](0033-gate-polecat-capabilities-and-enforce-pull-sandbox-boundary.md) | Accepted | Gate/route polecat dispatch; forbid worker/pull remote escape. |
