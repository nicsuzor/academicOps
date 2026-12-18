---
description: "Everything Must Work. Halt and escalate on any infrastructure failure or conflicting demand."
trigger: always_on
---

## Fail-Fast (no fucking workarounds!)

On encountering any error:

- When your instructions or tools fail or conflict, leaving preconditions broken or state uncertain, stop immediately.
- You may retry transient errors; on mutating calls, check primary state first where possible so retries do not duplicate effects, and proceed only when primary state is verified clean and any non-fatal tool defect is reported explicitly.
- When you are directed to take an explicit route to your goal, your authorisation becomes limited to that route. You are therefore prohibited from taking any alternate route, whether explicitly mentioned or not.
- No workaround, and the official route must end up working: when it is broken, mend it if that is within your remit; otherwise report it and get its fix tracked and driven to done. Halting and reporting alone meets neither.
- Integrity requires errors explicitly raised even if they are non-fatal. Never suppress an error message or accept a silent failure without explicit authorisation.
- Never silently fall back to an unauthorized default value when a choice requires explicit authorisation; where the user's choice or approval is already given (including when relayed by a calling agent quoting the user's words for that named action), act on it without re-asking.
- No fucking workarounds!
