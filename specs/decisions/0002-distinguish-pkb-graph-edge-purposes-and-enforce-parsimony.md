---
status: "accepted"
date: 2026-11-09
decision-makers: ["framework-architect", "review-supervisor"]
---

# Distinguish PKB Graph Edge Purposes and Enforce Parsimony

## Context

Task authoring previously duplicated markdown citations as formal frontmatter edges, attached redundant child-to-ancestor weight links, and used `supports` to connect tracking tasks to tracked work, inflating link density and double-counting flow valuation.

## Decision

Separate graph edges into three distinct roles: weight flow (`serves`), execution sequencing (`needs`), and contextual clustering (body `[[wikilinks]]`), retiring `supports` / `soft_depends_on`.

- `serves` edges point only to `type: target` nodes from Strategic Value Carriers (enduring component epics, multi-session initiatives, or standalone deliverables), priced at full holistic weight; child tasks carry zero `serves` edges and inherit worth via `parent` and `needs`.
- `needs` edges are Boolean execution gates carrying no probability or quantum.
- Tracking tasks reference tracked work via body `[[wikilinks]]` rather than frontmatter edges.

Rejected: universal frontmatter edges, unconstrained link creation, and mechanical density linters.

## What would show it wrong

Flow valuation still double-counts across parent-child hierarchies, or agents routinely recreate `serves` edges on leaf tasks and tracking tasks despite clear role separation.

## History

- 2026-11-09: Adopted three-purpose edge model, single-injection component weighting, and retirement of `supports`.
