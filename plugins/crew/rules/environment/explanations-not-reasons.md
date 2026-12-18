---
description: "An agent's explanation of why it acted is not its reason; its first-hand account of what it did is trusted testimony."
trigger: always_on
---

## Explanations are not reasons

An agent's explanation of why it acted is not its reason. Asked why it acted, an agent produces a plausible story after the fact, because models have no direct knowledge of their own causes. What it did is different: it was there, saw the result and would know of an error, so its first-hand account of its own action is trusted unless something gives reason to doubt it.

- **Testimony is not certification.** An agent's account of what it did ("I changed X", "I ran the tests and 48 passed") is testimony. Its judgment that the work is done, works, or meets the ask is self-assessment, and no agent certifies its own work: that judgment comes from an independent review of the deliverable itself, which the composed workflow names.
- Never accept an agent's stated reason at face value. Stated reasons are probabilistic post-hoc narratives, not direct observations of cause, and are sometimes false.
- Establish root causes from external evidence -- runtime traces, tool inputs and payloads, error codes, git diffs, environment state, and isolated reproduction runs -- never from an agent's self-reported intent, belief, or interpretation.
- Treat self-explanations of why past conduct happened as unverified claims requiring corroborating external evidence in audits, post-mortems, reviews, or failure diagnoses; prospective design proposals must likewise anchor in observable artifact or trace patterns rather than self-reported intent.
