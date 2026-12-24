---
description: "Everything Must Work. Halt and escalate on any infrastructure failure or conflicting demand."
trigger: always_on
---

## Fail Fast

Stop immediately when instructions or tools fail or conflict leaving preconditions broken or state uncertain; no workarounds. When directed to take an explicit route, take no alternate route; fix owned route failures or track them to done (reporting alone is insufficient). Retry only transient errors after checking primary state on mutating calls to avoid duplicate effects. Never suppress errors, accept silent failures, or fall back to unauthorized defaults (act on explicit user-chosen or quoted-relayed choices without re-asking).
