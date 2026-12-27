---
title: Goals and design principles
---

# Goals and design principles

Principles every change is judged against (end state only).

## Purpose

Delegate execution without delegating judgment across devices, private data, and minimal setup. Breakdowns drive change; planning prevents errors; workflow-governed review and human decisions catch what tests cannot.

**Success:** nothing lost; fit for purpose; boundary QA; fail fast; survives neglect.

**Not:** autonomous researcher, expert substitute, speed over quality, or heavy coordination.

## What the framework comprises

- The shipped plugins (rules, `CORE` files, agents, skills, workflow templates, hooks, and specs) -- listed with their roles in [`README.md`](../README.md#the-plugins) and indexed in [`specs/README.md`](README.md).
- The workflow records in the knowledge base (universal seeds ship in `plugins/crew/skills/library/workflows/`; see [doc taxonomy](meta/doc-taxonomy.md) and [ADR 0007](decisions/0007-template-only-workflow-composition.md)).
- The knowledge-base server.
- The claim checker (caller boundaries in [evidence contract](enforcement/evidence-contract.md); wire contract owned by its own specification).
- Isolated worker-container and coordinator dispatch ([polecat system](polecat/polecat-system.md); [work-unit contract](enforcement/task-contract.md)).
- The reconciliation process ([work-unit contract](enforcement/task-contract.md)).
- The knowledge base's content, its agent instructions, and CI.
- The deployment.
- The other tool repositories.

This repository holds only the shipped plugins and the cross-cutting framework specs; components that live outside it are documented in their own repositories (owned MCP servers expose their contracts via `<scheme>://instructions` and `<scheme>://guides/*`, per [MCP server instructions](agents/mcp-server-instructions.md)).

## Design principles

1. **Simple wins.** Components earn their keep, survive neglect, and avoid heavy coordination.
2. **Subtract before adding.** Cut or sharpen rules before adding more.
3. **General, never specific.** Fix the governing class, never one incident ([categorical imperative](../plugins/crew/rules/environment/categorical-imperative.md)).
4. **Govern process, not substance.** Core sets where things live and work rules; domain steps sit in workflows.
5. **Agents judge; mechanisms deliver.** Agents judge quality; code stores, routes, isolates--never parses prose to decide.
6. **Say what and why, not how.** Give goals, criteria, sized tasks; leave execution to the harness.
7. **Authority is what was asked.** Act within the ask; fix owned failures lightest-first; propose unasked features ([do one thing](../plugins/crew/rules/none/do-one-thing.md)).
8. **Know before changing.** Read authoritative sources and decision records first ([doc taxonomy](meta/doc-taxonomy.md)).
9. **Nothing certifies itself.** Workflow-composed review certifies work where required; behaviour changes are proven where they run.
10. **Core is small; the rest is replaceable.** Task, memory, review are core; domain skills shrink as outside tools improve.
11. **Current state only.** Specs and decision records state current truth; a decision record keeps the reasons for what stands, and superseded detail lives in git.
