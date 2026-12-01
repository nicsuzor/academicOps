# Architectural Decision Records

This directory contains the immutable Architectural Decision Records (ADRs) for this project, formatted according to [Markdown Architectural Decision Records (MADR)](https://adr.github.io/madr/) and governed by [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md).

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
| [ADR-0019](0019-read-design-from-specs-and-keep-one-decision-record-per-subject.md) | 2026-12-01 | Read Design From Specs, and Keep One Decision Record per Subject | Proposed | Specs over code and notes; one rewritten record per subject tracks tries and measured effect. |

## Subject Decision Records

Each subject's current position, earlier attempts with their measured effect, and next review live in its spec's `## Decision record` section ([definition](../meta/architectural-decision-records.md)).

| Subject | Record |
| :- | :- |

## Guidance for Agents

- **Pre-Design Check**: Start from the subject spec's `## Decision record`, then scan the table above for ADRs it does not link.
- **On-Demand Reading**: Read only the specific ADR files relevant to the active subsystem. Do not load all ADR files into routine operational contexts.
- **Authoring**: Use the minimal template from the `/madr` skill ([`template.md`](../../plugins/tools/skills/madr/template.md)) to draft new decisions. Ensure titles are active imperative and filenames follow `NNNN-<slug>.md`.
