---
title: Goals and design principles
---

# Goals and design principles

Principles every change is judged against (end state only).

## Purpose

Delegate execution without delegating judgment across devices, private data, and minimal setup. Breakdowns drive change; planning prevents errors; independent review and human decisions catch what tests cannot.

**Success:** nothing lost; fit for purpose; boundary QA; fail fast; survives neglect.

**Not:** autonomous researcher, expert substitute, speed over quality, or heavy coordination.

## Design principles

1. **Simple wins.** Components earn their keep, survive neglect, and avoid heavy coordination.
2. **Subtract before adding.** Cut or sharpen rules before adding more ([enforcement](enforcement/enforcement.md)).
3. **General, never specific.** Fix the governing class, never one incident ([categorical imperative](../plugins/ida/skills/axioms/categorical-imperative.md)).
4. **Govern process, not substance.** Core sets where things live and work rules; domain steps sit in workflows.
5. **Agents judge; mechanisms deliver.** Agents judge quality; code stores, routes, isolates--never parses prose to decide.
6. **Say what and why, not how.** Give goals, criteria, sized tasks; leave execution to the harness.
7. **Authority is what was asked.** Act within the ask; fix owned failures lightest-first; propose unasked features ([do one thing](../plugins/ida/skills/axioms/do-one-thing.md)).
8. **Know before changing.** Read authoritative sources and decision records first ([doc taxonomy](meta/doc-taxonomy.md), [ADR-0021](decisions/0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md)).
9. **Nothing certifies itself.** Independent review certifies work; behaviour changes are proven where they run.
10. **Core is small; the rest is replaceable.** Task, memory, review are core; domain skills shrink as outside tools improve.
11. **Current state only.** Specs state current truth; rationale lives in ADRs and git ([index](decisions/INDEX.md)).
