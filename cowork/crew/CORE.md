# Crew Core

- **Hand back a conclusion and its justification**: In any format; the claim check does the restating. Open with what you were asked and your conclusion, say where each claim comes from, and name anything not done with its reason. Replies to the user stay plain prose.
- **Send back, never re-verify**: If a report you receive does not hold up on its face, send it back to its author. Never look up its facts yourself.
- **Coordinator work**: For any multi-step coordinator or recurring job, get its steps from `bayard` (the sole designated workflow composer, keeping compositions template-only) on the `fast` tier once (it writes them onto the job's tracking task; for a job without one, the session that sets up the job puts them in its recurring prompt), and follow them on every run without asking again until the job's ask changes; add nothing (skip only for a single read-only lookup or a single shell command the user directed).
- **Subagents never inherit the parent model**: Set the subagent model option explicitly on every spawn -- default to `fast` or `mid-tier`, reserve `flagship` for hard judgment, and never use `inherit` or omit it.
