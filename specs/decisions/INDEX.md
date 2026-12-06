# Architectural Decision Records

This directory contains the current-state Architectural Decision Records (ADRs) for this project (from ADR-0008, each with its dated history; earlier records gain one when their decision next changes), formatted according to [Markdown Architectural Decision Records (MADR)](https://adr.github.io/madr/) and governed by [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md).

## Decision Index

| ID | Date | Title | Status | Summary Rationale |
| :- | :- | :- | :- | :- |
| [ADR-0001](0001-use-madr-for-architectural-decisions.md) | 2026-11-08 | Use MADR for Architectural Decisions | Accepted | Track git-local rationale separately from specs without external PKB dependencies. |
| [ADR-0002](0002-distinguish-pkb-graph-edge-purposes-and-enforce-parsimony.md) | 2026-11-09 | Distinguish PKB Graph Edge Purposes and Enforce Parsimony | Accepted | Separate weight flow (`serves`), sequencing (`needs`), and clustering (body wikilinks); enforce single-injection component weighting with zero leaf `serves` edges and retire `supports`. |
| [ADR-0003](0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md) | 2026-11-20 | Retire Mechanical Premise-Check Parser and Adopt Administrative-Law Review | Accepted (amended 2026-11-27) | Retire mechanical parser; adopt formal review; thread reports arm the gate. |
| [ADR-0004](0004-align-subagent-gate-arming-to-single-report-delivery.md) | 2026-11-27 | Align Subagent Gate Arming to Single Report Delivery | Accepted | Arm once at caller delivery across message and tool-return surfaces. |
| [ADR-0005](0005-adopt-names-then-record-argdown-handback-layout-and-typed-verdict-blocks.md) | 2026-11-30 | Adopt Names-Then-Record Argdown Handback Layout and Typed Verdict Blocks | Accepted (amended 2026-11-30) | One Argdown grammar in `argdown-toulmin` (names-then-record at every level; handbacks as shallow depth, retiring the separate dialect in `premise-check`); typed verdict blocks. |
| [ADR-0006](0006-gate-thread-and-coordinator-traffic-both-ways-and-record-untraced-verdicts.md) | 2026-11-30 | Gate Thread and Coordinator Traffic in Both Directions, and Record Untraced Verdicts | Accepted (amended 2026-11-30) | Relays arm the gate (outgoing send gate removed), purpose-fit test, untraced verdict ledger, filing assignee and tag. |
| [ADR-0007](0007-delegates-settle-their-remit-and-no-agent-certifies-its-own-work.md) | 2026-11-30 | Delegates Settle Their Remit, and No Agent Certifies Its Own Work | Accepted (amended 2026-11-30) | Questions go to the delegator, never past it to the user; a relayed "done" needs an independent review. |
| [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) | 2026-11-24 | Isolate Container Workers and Compose Their Instructions Before Dispatch | Accepted | One brief per task; containers lack knowledge-base and SSH access. |
| [ADR-0009](0009-search-before-minting-and-file-settled-facts-in-place.md) | 2026-11-16 | Search Before Minting, and File Settled Facts in Place | Accepted | Search before minting; file facts into one note per subject. |
| [ADR-0010](0010-correlate-mcp-calls-through-trace-context-not-session-id-arguments.md) | 2026-11-28 | Correlate MCP Calls Through Trace Context, Not Session ID Arguments | Accepted | W3C trace context replaces session-id arguments and input rewriting. |
| [ADR-0011](0011-treat-user-direction-as-approval-within-four-invariant-boundaries.md) | 2026-11-20 | Treat User Direction as Approval, Within Four Invariant Boundaries | Accepted | Holds only at four boundaries; supervisors scope, receivers don't decline. |
| [ADR-0012](0012-audit-deletions-as-well-as-additions-in-compliance-review.md) | 2026-11-20 | Audit Deletions as Well as Additions in Compliance Review | Accepted | Review reads deletions too; no class of change is exempt. |
| [ADR-0013](0013-reserve-gate-for-channel-guards-and-make-glossaries-binding.md) | 2026-11-20 | Reserve "Gate" for Channel Guards, and Make Glossaries Binding | Accepted | One glossary definition of gate, honoured by a universal axiom. |
| [ADR-0014](0014-curate-the-auto-mode-classifier-rules-per-action.md) | 2026-11-23 | Curate the Auto-Mode Classifier Rules per Action | Accepted | Per-action allow and deny rules replace axiom slogans. |
| [ADR-0015](0015-deliver-hearsay-gate-notices-to-the-agent-only.md) | 2026-11-24 | Deliver Hearsay Gate Notices to the Agent Only | Accepted | No user-visible gate noise; refusals name the stopped action. |
| [ADR-0016](0016-propose-an-obvious-next-step-once-when-answering-a-question.md) | 2026-11-20 | Propose an Obvious Next Step Once When Answering a Question | Accepted | Forbid acting ahead and nagging, not a single proposal. |
| [ADR-0019](0019-read-design-from-authoritative-sources-and-the-decision-record-first.md) | 2026-12-01 | Read Design From Authoritative Sources and the Decision Record First | Proposed | Specs over code and notes; design starts from the subject's record via a seed workflow. |
| [ADR-0020](0020-extract-workflows-into-bayard-plugin.md) | 2026-12-02 | Put workflows in their own plugin, bayard | Superseded by ADR-0032 | One owner for procedure; merged into ida by ADR-0032. |
| [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) | 2026-12-03 | Decide Framework Changes in a Strategic Record, Reviewed Before and After Building | Accepted | Govern framework changes via reviewed records and delivery checks. |
| [ADR-0022](0022-enforce-proportionately-by-the-regulatory-pyramid.md) | 2026-12-03 | Enforce Proportionately by the Regulatory Pyramid | Accepted | Default to instructions; escalate only on measured patterns. |
| [ADR-0023](0023-adopt-role-scoped-micro-portals-and-off-agy-sweep-routing.md) | 2026-12-02 | Adopt Role-Scoped Micro-Portals and Off-agy Sweep Routing | Accepted | Split portal by role; route high-volume sweeps off agy. |
| [ADR-0024](0024-ship-agy-launcher-as-worker-agent.md) | 2026-12-02 | Ship the agy Launcher as a Claude-Only Worker Agent | Accepted | Fold agy launcher into Claude-only `worker` agent and `agy`-only `headless-bare` profile. |
| [ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md) | 2026-12-02 | Scope Tasks to One Session and Route Task Creation Through the Custodian | Proposed | Bound tasks to one session; route creation through custodian. |
| [ADR-0027](0027-abstract-upwards-in-task-and-review-workflows.md) | 2026-12-03 | Abstract Upwards in Task and Review Workflows | Proposed | One rule in task base; review and handoff checks. |
| [ADR-0030](0030-restrict-generic-workers-and-enforce-subagent-delegation.md) | 2026-12-05 | Restrict Generic Worker Agents and Enforce Subagent Delegation | Proposed | Clarify agent instructions to enforce delegation boundaries |
| [ADR-0031](0031-rebuild-open-task-checklists-from-canonical-note-during-consolidation.md) | 2026-12-01 | Rebuild Open-Task Checklists from Canonical Note During Consolidation | Accepted | Regenerate open-task checklists from canonical notes during consolidation. |
| [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md) | 2026-12-06 | Consolidate Core Framework and Thin the Instruction Layer | Accepted | Merge crew into ida, strip tools hooks, thin instructions. |
| [ADR-0033](0033-gate-polecat-capabilities-and-enforce-pull-sandbox-boundary.md) | 2026-12-06 | Gate Polecat Capabilities and Enforce Pull Sandbox Boundary | Proposed | Gate polecat capabilities at dispatch; forbid pull host/cluster escape. |

## Guidance for Agents

- **Pre-Design Check**: Before authoring new specifications (`wf-spec`) or proposing architectural components, scan the table above to identify existing constraints, settled trade-offs, and previously rejected alternatives.
- **On-Demand Reading**: Read only the specific ADR files relevant to the active subsystem. Do not load all ADR files into routine operational contexts.
- **Authoring**: Use the minimal template from the `/madr` skill ([`template.md`](../../plugins/tools/skills/madr/template.md)) to draft new decisions. Ensure titles are active imperative and filenames follow `NNNN-<slug>.md`.
