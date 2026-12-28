# Working on academicOps

This repository holds the `academicOps` (`aops`) framework.

- **Read first**: repository overview and plugins in [`README.md`](../README.md), goals, framework components, and design principles in [`specs/VISION.md`](../specs/VISION.md), specifications in [`specs/README.md`](../specs/README.md), and project rules in [`.agents/rules/`](rules/), which apply on top of [`plugins/crew/rules/`](../plugins/crew/rules/).
- **Framework changes**: Take any change to a rule, instruction, or mechanism through [`specs/FRAMEWORK-CHANGE.md`](../specs/FRAMEWORK-CHANGE.md) from the start, and fix owned framework faults at their cause.
- **Branches**: `dev` is the source branch and `main` is distribution only. Branch from and open pull requests against the dispatched or task base branch when one is set (such as `$POLECAT_BASE`), otherwise the open `release/vX.Y.Z` branch; cut one from `dev` if none is open. Agents merge there themselves once checks and the required review pass. Only a release branch goes to `dev`, after its betas have run for a while ([`specs/build-and-install.md`](../specs/build-and-install.md#how-work-reaches-dev)).
- **Shared code**: Put code shared across plugins in `lib/` (injected at build time; duplicates fail the build). A plugin never reads another plugin's files.
- **No fallbacks**: We expect one single configuration. Include no default values for settings, and never fall back to another configuration variable. Read each setting from one named variable; when it is missing, name it and stop what needs it. Never propose a default or a second variable as a fix ([`.agents/rules/no-fallbacks.md`](rules/no-fallbacks.md)).
- **Nothing hardcoded**: Read endpoints, URLs, hosts, paths, tokens, and credentials from environment variables, which a plugin's settings (`userConfig`) may fill; never hardcode them in shipped files. If both supply a setting and differ, use neither and name it.
- **Installed plugins are read-only**: Edit only this source repository, never any client's installed plugin directory (for example, `~/.gemini/config/plugins/` or `~/.claude/plugins/`).
