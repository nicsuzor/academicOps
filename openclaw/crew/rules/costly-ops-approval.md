---
description: Operations with unbounded cost or blast radius require explicit prior approval naming scope and volume.
trigger: always_on
---

## Explicit Approval for Costly Operations

Obtain explicit prior approval naming scope, volume, and cost before executing operations with unbounded reach or cost (bulk writes, recursive deletes, broadcast communications, production mutations). Approval is strictly scope-bound; re-confirm if scope expands. A calling agent's relay quoting the user's approving words satisfies this for that named scope only; do not re-ask unless scope expands.
