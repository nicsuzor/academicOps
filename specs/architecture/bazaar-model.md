---
title: The bazaar model for distributed academic work
status: ready
---

# The bazaar model for distributed academic work

Strategic architecture positioning this framework as a force multiplier for scholarly and knowledge work rather than a monolithic local agent orchestrator.

## Strategic purpose and prioritization

Investment prioritizes information flow, output rigor, and researcher cognitive sustainability:

1. **Acceleration**: speeds rigorous research, teaching, supervision, consulting, and publication work.
2. **Demonstrated practice**: shows computational legal studies and AI governance workflows openly in public repositories.
3. **Sustainability**: delegates operational overhead so human cognitive capacity stays on direction-setting and expert judgment.

Rank candidate framework work by direct and spillover impact: whether it unblocks core research output, demonstrates novel epistemic/computational capability, or removes recurring human workflow friction.

## Cathedral vs bazaar architecture

Instead of a fragile local swarm with synchronous gate routers and rigid orchestrators (the Cathedral), distributed asynchronous agents coordinate through version-controlled pull requests, issues, and reviews (the Bazaar):

| Dimension | Cathedral model (local swarm) | Bazaar model (distributed async) |
| :- | :- | :- |
| **Coordination** | Local gate routers, internal hooks, ephemeral state | Pull requests, issues, CI checks, and reviews |
| **Agent roles** | Monolithic agents with fragile routing | Single-purpose, context-aware specialist agents |
| **Feedback** | Synchronous in-session local hooks | Asynchronous PR reviews, CI checks, comment threads |
| **Task handoff** | Deep hierarchical state machines | Epics map to PRs; subtasks live in isolated branches |
| **Human role** | Micromanaging execution turns | Maintainer: direction, review, and acceptance |
| **Resilience** | Single-machine, high maintenance | Provider-agnostic, distributed across machines/runtimes |

## Validation over execution

Foundation models improve rapidly at routine execution; building brittle local enforcement machinery to force agents to be better _developers_ yields diminishing returns. The durable challenge is **validation**: efficiently verifying, reviewing, and integrating AI-generated contributions into authoritative scholarship without delegating epistemic judgment.

- **Developers (agents and tools)**: propose approaches, write code, run analyses, and draft text in isolated branches or worktrees.
- **Maintainers (human researchers and evaluative agents)**: set intent, specify acceptance criteria, conduct multi-lens reviews, and hold sovereign merge/acceptance authority.

## Open-source validation patterns for research

1. **Asynchronous multi-lens review**: independent reviewers examine methodology, citations, argument coherence, and engineering standards before human sign-off.
2. **Trust tiers**: low-risk operational changes merge with automated checks; high-stakes research and public outputs require full evidence receipts and explicit human authorization.
3. **Revert-first discipline**: revert defective, hallucinated, or unverified contributions promptly rather than patching on top of broken main branches.
4. **Graph-to-PR bridge**: the knowledge-base task graph handles strategic planning (goals, epics, research questions), while execution and validation flow through pull requests.
