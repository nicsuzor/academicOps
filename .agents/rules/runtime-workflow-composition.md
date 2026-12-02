---
trigger: always_on
description: We govern process, not substance -- plugins say where to find information and how to use it; substance lives in replaceable workflows composed at run time.
---

## Process, not substance

- **We govern process, not substance.** A plugin tells agents where to find information and how to use it, including in guiding other agents; it never predicts what a user will want and injects an instruction for it. Substance lives in user workflows, and the universal library ships only generic seed workflows a user replaces. No universal plugin file (agent, skill, hook, template, or spec) hardcodes substance, such as what gets reviewed, where work goes, or who looks at what; remove any such rule wherever it is found.
- **Concise, just in time.** Composed workflows are the primary way concise instructions reach agents, at the step that needs them.
- Never name or chain workflow templates in instructions, skills, specs, or templates; composers pick at run time from index and description.
- Templates state input/output contracts only; only claim and release are fixed.
