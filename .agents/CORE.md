# Working on academicOps

This repository holds the `academicOps` (`aops`) framework.

- **Read first**: repository overview and plugins in [`README.md`](../README.md), goals, framework components, and design principles in [`specs/VISION.md`](../specs/VISION.md), specifications in [`specs/README.md`](../specs/README.md), and project rules in [`.agents/rules/`](rules/), which apply on top of [`plugins/crew/rules/`](../plugins/crew/rules/).
- **Framework changes**: Take any change to a rule, instruction, or mechanism through [`specs/FRAMEWORK-CHANGE.md`](../specs/FRAMEWORK-CHANGE.md) from its first step, and fix owned framework faults at their cause.
- **Branches**: `dev` is the source branch and `main` is distribution only. Branch from and open pull requests against the dispatched or task base branch when one is set (such as `$POLECAT_BASE`), otherwise `dev`.
- **Shared code**: Put code shared across plugins in `lib/` (injected at build time; duplicates fail the build). A plugin never reads another plugin's files.
- **No hardcoded defaults**: Read endpoints, URLs, hosts, paths, tokens, and credentials from the environment or client `userConfig`; never hardcode them in shipped files.
- **Installed plugins are read-only**: Edit only this source repository, never any client's installed plugin directory (for example, `~/.gemini/config/plugins/` or `~/.claude/plugins/`).
