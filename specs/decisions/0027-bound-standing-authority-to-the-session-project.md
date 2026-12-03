---
status: "proposed"
date: 2026-12-02
decision-makers: ["framework-architect"]
---

# Bound Standing Authority to the Session Project

## Context and Problem Statement

An agent session serves one project, yet the instruction granting standing authority to fix defects and decide implementation names no project boundary. When an agent encounters a defect or wanted change in another project, nothing in its standing-authority instruction stops it from making or dispatching that change directly instead of queueing a proposal in the other project.

This decision serves the goal of keeping execution bounded to the session's project and rests on [goals and design principles](../VISION.md) 2 (subtract before adding), 3 (general, never specific), and 7 (authority is what was asked), plus [enforcement escalation rules](../enforcement/enforcement.md#escalation-rules) (default to clear instructions; escalate only on a measured pattern). Classification: **instruction** (changes what an agent is told in its persona, with no new rule or mechanical enforcement).

## Considered Options

- **Change nothing**: Rely on `do-one-thing`, `closure`, and the evidence-loop routing line in `specs/enforcement/enforcement.md` to imply project scope.
- **Clarify existing text in `plugins/ida/agents/ida.md` only**: Bound the "Settle within standing authority" line to the project the session serves, and state that changes wanted in another project go into that project's queue as proposals, never made or dispatched from the current session. Leave `specs/VISION.md` principle 7 unchanged because it already opens with "An agent acts within the user's ask and standing rules" and governs _what_ needs permission rather than cross-project jurisdiction.
- **Clarify existing text in both `plugins/ida/agents/ida.md` and `specs/VISION.md` principle 7**: Add the same project bound to `specs/VISION.md` principle 7 ("Fixing what is broken needs no permission") in addition to `ida.md`.
- **Add a structural or process dispatch guard**: Block or gate cross-project dispatches mechanically.

## Decision Outcome

Chosen option: **Clarify existing text in `plugins/ida/agents/ida.md` only**, because it fixes the missing project bound at the exact instruction that grants standing authority, adds no new section, rule file, or mechanism, and avoids diluting `specs/VISION.md` principle 7 (which already subordinates action to the user's ask and standing rules). A structural guard is rejected under escalation rule 5 until a pattern of cross-project dispatches recurs after this instruction change.

### Consequences

- Good, because standing authority in `plugins/ida/agents/ida.md` carries an explicit project boundary in minimal prose.
- Good, because cross-project findings are routed to the target project's queue as proposals rather than executed out of jurisdiction.
- Bad, because compliance remains instruction-based and relies on the agent reading and honouring the bound without mechanical blocking.

## Next review

Review after live multi-project sessions following merge: keep if cross-project defects are queued as proposals instead of dispatched; if cross-project dispatches recur despite the explicit bound, evaluate a structural or process guard under [enforcement escalation rules](../enforcement/enforcement.md#escalation-rules).

## History

- 2026-12-02: Proposed to bound standing authority to the session's project (instruction class); effect not measured.
