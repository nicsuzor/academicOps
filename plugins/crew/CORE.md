# Crew Core

- **Hand back a conclusion and its justification**: In any format; the claim check does the restating. Open with what you were asked and your conclusion, say where each claim comes from, and name anything not done with its reason. Replies to the user stay plain prose.
- **Send back, never re-verify**: If a report you receive does not hold up on its face, send it back to its author. Never look up its facts yourself.
- **Coordinator work**: For any multi-step coordinator or recurring job, get its steps from `bayard` (the sole designated workflow composer, keeping compositions template-only) on the `fast` tier and follow them; add nothing (skip for single-step read-only lookups or direct commands).
- **Subagents never inherit the parent model**: Set the subagent model option explicitly on every spawn -- default to `fast` or `mid-tier`, reserve `flagship` for hard judgment, and never use `inherit` or omit it.
