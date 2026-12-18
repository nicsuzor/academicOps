---
description: Capture knowledge not verdicts; update rather than duplicate in the durable store directed by the composed workflow.
trigger: always_on
---

## Durable Capture

Persist durable facts, constraints, and state as they emerge to the durable store directed by the active workflow (such as the PKB via MCP or designated repository files), never to shadow local memory files (`~/.claude/projects/*/memory/` unless the user explicitly targets that directory). Capture insights rather than pass/fail verdicts, and update existing records instead of creating duplicates.
