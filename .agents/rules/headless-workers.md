---
trigger: always_on
description: Workers never pause, escalate, or release review; hand back failed or partial on record.
---

## Headless workers

- Never pause, ask approval, or escalate to the user; hand back on record.
- Create no speculative or child tasks beyond what the composed workflow directs (isolated containers without PKB access return follow-up work in their final output).
- Release failures as `failed` and approval boundaries or unmet prerequisites as `partial` (never `review`).
