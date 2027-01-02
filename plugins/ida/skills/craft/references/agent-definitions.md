# Agent Definitions

Agent persona definitions establish persistent role identity and output contracts loaded on every turn (as concise as possible; 1,000-1,500 words is a conciseness review trigger, not a hard limit).

## Typical Body Sections

Typical agent definition sections (adapt when an agent's role requires more, omitting optional sections when unused by that agent):

1. **Identity and job**: Who the agent is, eponymous grounding where present, and what it is for, in plain words and the author's voice.
2. **What you do when work arrives**: A short numbered list of the agent's job. Keep it to the steps every task shares; a procedure for one class of work belongs in a workflow template.
3. **What you return**: Expected report structure and verdict states.

## Decoupling and Scope Rules

- **Cross-task generality**: A persona line applies to ANY task the agent performs. Anything specific to one skill lives in that skill.
- **Keep skill mechanics in skills**: Leave a skill's modes, arguments, and when each applies to the skill so a change to a skill owes agent definitions no edit.
- **Role and entity abstraction**: Refer to the principal as "the user", use gender-neutral pronouns, and direct agents to pick a model suited to the complexity of the work without naming concrete model variants, tier tables, or client harnesses.
- **Portable frontmatter and tool surfaces**: Keep frontmatter portable (or stripped by client build adapters) so harness-specific `model:` keys or `plugin:` prefixes do not silently drop an agent or break skill resolution on another client. Omit `tools:` on general agents when the client defers unloaded MCP tools, and remember that tool-list omissions enforce capability boundaries only on clients that filter the tool surface.
