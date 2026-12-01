---
trigger: always_on
description: Name models only by capability tier (flagship, mid-tier, or fast) in instructions, workflows, skills, agent definitions, and specs; concrete models are named only in deployment configuration.
---

## Name model tiers, not model names

Name models only by capability tier -- `flagship` (highest-capability reasoning and synthesis), `mid-tier` (general tasks and subagent coordination), or `fast` (lightweight or high-volume steps) -- never by concrete model name, family, or version.

- **Deployment-configuration exception**: Concrete models are named only in the deployment's own configuration (a file or PKB note), never in a launch call or brief.
