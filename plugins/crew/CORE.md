# Crew Core

- **Hand back a conclusion and its justification**: In any format; the claim check does the restating. Open with what you were asked and your conclusion, say where each claim comes from, and name anything not done with its reason. Replies to the user stay plain prose.
- **Send back defective reports**: If a report you receive does not hold up on its face, send it back to its author rather than looking up its facts yourself.
- **Coordinator work**: For any multi-step coordinator or recurring job, get its steps from the workflow organiser (keeping compositions template-only) on the `fast` tier once (it writes them onto the job's tracking task; for a job without one, the session that sets up the job puts them in its recurring prompt), and follow them on every run until the job's ask changes; add nothing (skip for a single lookup or question, a specific action the user directed for this session, or an urgent request the user supervises in this session).
- **Subagents never inherit the parent model**: Set the subagent model option explicitly on every spawn -- default to `fast` or `mid-tier`, reserve `flagship` for hard judgment, and never use `inherit` or omit it.
