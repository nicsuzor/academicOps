---
title: Graph Valuation
type: spec
category: workflow
status: ready
---

# Graph Valuation

Canonical agent contract for valuing, maintaining, and retiring nodes on the PKB task graph under the flow rule (maths and scales live in the knowledge-base engine's flow-rule spec; intake mechanics live in [`/q`](../../plugins/ida/skills/q/SKILL.md)).

## Edge taxonomy and single-injection inheritance

Edges serve three non-overlapping purposes ([ADR-0002](../decisions/0002-distinguish-pkb-graph-edge-purposes-and-enforce-parsimony.md)):

1. **Weight flow (`serves`)**: connects a **Strategic Value Carrier**--an enduring component epic, a multi-session initiative epic, or a standalone major deliverable--strictly to a priced `type: target` node. Requires `quantum`, `probability`, `effect` (`helps` or `harms`), one-sentence `justification`, and `set_by: agent-proposed`.
2. **Work sequencing (`needs`)**: Boolean execution prerequisite (`dependent -> prerequisite`). Carries neither `quantum` nor `probability`.
3. **Structural clustering (`[[wikilinks]]`)**: markdown body links for references, context, and tracked items; zero duplicate frontmatter edges. `supports`, `soft_depends_on`, `supersedes`, `alternative`, and `settles` are retired; tracking tasks never wire frontmatter edges to tracked tasks.

**Single-injection invariant**: at most one node along any `parent` chain wires `serves` to a given target. Epics are priced at their full holistic weight (never as a remainder or sum of child quanta); differentiated child tasks carry zero `serves` edges and inherit worth via `parent` and `needs`. Foundational optionality wires directly to capital-stock targets; affordable loss is evaluated outside the maths at intake.

## Pricing, densify, and explanation

- **Target pricing**: targets use an open-ended continuous log scale ($W_t \in \mathbb{R}$, positive aspirations and negative anti-targets, no cap). Agents estimate and write `worth` directly with one line of evidence--never setting `intent` or `severity` and never creating targets--with re-confirmation after 180 days.
- **Densify**: link proposals (`set_by: agent-proposed`) are batched at ≤50 rows ordered by reach (`|target worth| × strength`), withdrawn after 14 days if unanswered. Agents may correct in-node mechanical errors unasked as `agent-proposed`.
- **Explanation**: agents explain a node's weight strictly from flow outputs (`stake` map and edge routes), never from display order.

## Deadline classes and retirement

- **Deadline classes**: `fake` (default; creates no pressure and never hardens), `soft` (accepted by the principal or confirmed in sent mail), and `hard` (real loss lands on the date; set by the principal, or automatically on the second extension of a `soft` deadline with `deadline_history` recorded and a one-line digest notice reversible by the principal). Downgrading `hard` is principal-only.
- **Retirement on statement**: an opportunity retires (`status: cancelled`, reason `not ripe: <quoted statement and source>`) only on an explicit principal statement or an authoritative source-stated closure--never for age, silence, a passed `fake` date, or low ranking.

## Weekly attention budget

- **Routine sitting**: at most 1 per week (~20 min: one link batch of ≤50 rows or one pricing set of ≤10 targets).
- **Priority asks**: at most 1 per day in the daily digest, restricted to a proposed `hard` date within 14 days or a new opportunity ranking in the top 20.
- **In conversation**: zero valuation questions; unanswered queue items wait and are never re-asked in the same week.
