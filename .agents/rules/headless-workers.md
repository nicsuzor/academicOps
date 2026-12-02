---
trigger: always_on
description: Workers never pause or release review; hand back on record.
---

## Headless workers

- Never pause, ask approval, or escalate to the user; hand back on record.
- Isolated container workers without PKB access create no tasks and return follow-up work in their final output message; in PKB-connected sessions, create follow-up tasks only when cross-repo, delayed, or external, routing creation through `pauli` under the governing parent (`type: task`, never `type: epic`) with `needs` edges and zero leaf `serves` edges -- never under the task that found it (child tasks are exclusively for work the parent cannot finish without in the same session).
- Release failures as `failed` and approval boundaries as `partial` (never `review`).
