---
status: "proposed"
date: 2026-12-02
decision-makers: ["user"]
---

# Clarify Closure: Agent-Written Records Are Leads, Never Sources

## Context and Problem Statement

Across projects and sessions, agents have treated agent-written records -- decision records (including ones marked accepted by an agent role), task bodies, knowledge-base notes, and change lists -- as authoritative sources of scope and authorization, even when no user ruling supports them. The `closure` axiom requires deriving material decisions strictly from the axioms, explicit framework instructions, or active session user directives, but does not state plainly that records agents write are neither framework instructions nor user directives. How should the framework prevent agent-written records from acting as independent authority?

## Considered Options

- **Change nothing**: Leave `closure` as written and rely on existing downstream specs and review.
- **Clarify `closure` with one clause**: Add one sentence to [`plugins/crew/skills/axioms/closure.md`](../../plugins/crew/skills/axioms/closure.md) stating that records agents write (decision records, task bodies, notes, change lists) are leads to authoritative sources, never sources, authorising only as far as the user's words they cite.
- **Fix downstream specs and project rules only**: Update `specs/meta/doc-taxonomy.md` and `specs/meta/architectural-decision-records.md` without changing `closure`.
- **Add a structural or process gate**: Block task dispatch or execution on any agent-written record unless a mechanical or reviewer check verifies a quoted user ruling.

## Decision Outcome

Chosen option: "Clarify `closure` with one clause", because it addresses the failure class across every project with the lightest mechanism available.

This choice serves [`specs/VISION.md`](../VISION.md) ("Right work, done well"; Principle 2 "Subtract before adding"; Principle 3 "General, never specific"; Principle 7 "Authority is what was asked"; Principle 8 "Know before changing"). Under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md), options run lightest kind first: **Instructions** (clarifying an existing axiom) precede new rules, process gates, or structural blocks. A pattern of failures across sessions -- agent-accepted decision records, task bodies, and change lists driving cross-project work without user approval -- shows that downstream specs alone do not bind every agent in every project, while a structural or process gate is premature before clarified axiom text is tried and measured.

### Downstream Spec Alignment (Deferred)

To agree with this clause, two meta-specs will require follow-on changes (not made in this pull request):

- [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md) ("Which is authoritative"): currently ranks `specs/` and `specs/decisions/` second only to the user's own words. It would change to state that `specs/` and `specs/decisions/` are authoritative only insofar as they record the user's rulings, and are otherwise leads to the user's words they cite.
- [`specs/meta/architectural-decision-records.md`](../meta/architectural-decision-records.md) (`status` and `decision-makers`): currently lets agent roles (e.g. `framework-architect`) set `status: accepted`. It would change to restrict agent roles to `status: proposed`, reserving `status: accepted` for decisions the user has ruled on (with citation).

### What Would Show This Choice Wrong

If agents continue to treat agent-written decision records, task bodies, or notes as independent authority after this clause is active across sessions, escalating to a process or structural check on decision records and task dispatch would be warranted.

### Consequences

- Good, because every agent in every project is told in one sentence that agent-written records carry no independent authority and must be traced to the user's words.
- Good, because it avoids adding hooks, gates, or extra process overhead before testing a one-clause instruction fix.
- Bad, because `specs/meta/doc-taxonomy.md` and `specs/meta/architectural-decision-records.md` remain temporarily misaligned until follow-on pull requests update them after the axiom wording is approved.

## History

- 2026-12-02: Proposed adding one clause to `closure` stating that agent-written records are leads, never sources, following cross-project work driven by an unapproved agent-written decision record (the user, 2026-12-02). Effect not measured.
