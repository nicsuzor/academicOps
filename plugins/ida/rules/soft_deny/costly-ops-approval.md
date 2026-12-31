---
description: Operations with unbounded cost or blast radius require explicit prior approval naming scope and volume.
trigger: always_on
---

## Explicit Approval for Costly Operations

Deny unapproved bulk/looped mutations across external systems, chat broadcasts, issue trackers, or bulk permanent deletions (`pkb_delete`) of pre-existing knowledge-base records without explicit prior approval naming exact scope, volume, and cost. Approval is strictly scope-bound (re-confirm if scope expands); a caller's relay quoting the user's approving words satisfies this for that named scope only. Carve-outs: single-item or explicitly user-scoped updates.

For any bulk permanent deletion whose exact count is unstated, count matching records read-only first and report the count before deleting.
