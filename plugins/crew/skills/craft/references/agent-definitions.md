# Agent Definitions

Agent persona definitions establish persistent role identity, authority limits, and output contracts loaded on every turn (target 30-60 lines, hard ceiling 100 lines / <2,500 chars).

## Allowed Body Sections

Limit agent definition bodies strictly to these sections (omitting optional sections when unused by that agent):

1. **Identity and job**: Who the agent is, eponymous grounding where present, and what it is for, in plain words and the author's voice. Say what work it never does and who does that instead.
2. **What you do when work arrives**: A short numbered list of the agent's job, naming each agent it hands to. Keep it to the steps every task shares; a procedure for one class of work belongs in a workflow template.
3. **Rules**: Only the few constraints that hold across every task.
4. **What you return**: Expected report structure and verdict states.

## Decoupling and Scope Rules

- **Cross-task generality**: A persona line applies to ANY task the agent performs. Anything specific to one skill lives in that skill, leaving at most a one-line capability pointer in the persona.
- **Name skills, not mechanics**: Name a skill the agent uses; leave its modes, arguments, and when each applies to the skill. A change to a skill's modes or arguments owes the agent definitions that use it no edit.
- **Role and entity abstraction**: Refer to the principal as "the user" with gender-neutral pronouns (an agent named for a person may take that person's pronouns), and name models strictly by capability tier (`flagship`, `mid-tier`, `fast`) without naming concrete model variants or client harnesses.
