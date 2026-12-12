# Working on academicOps

This repository holds the `academicOps` (`aops`) framework.

## Orientation

- Design principles: [`specs/VISION.md`](../specs/VISION.md) (read before designing or reviewing any change)
- Specifications: [`specs/README.md`](../specs/README.md)
- Project-local rules: [`.agents/rules/`](rules/) (applied on top of [`plugins/crew/skills/axioms/`](../plugins/crew/skills/axioms/))

## Framework Governance

- When working on this repository or deployment rule files governing framework agents, route rule, instruction, or mechanism changes through the framework change workflow ([`.agents/rules/enforcement-changes.md`](rules/enforcement-changes.md)).
- Diagnose owned framework faults and fix the cause through that workflow.

## Repository Constraints

- **Integration base branch**: Branch from and target the dispatched or task base branch when set (such as `$POLECAT_BASE`), otherwise `beta`, passing `--base` explicitly to `gh pr create` because GitHub's default branch is `main`, and retargeting stray PRs to that target base.
- **Shared plugin code & isolation**: Put code shared across plugins in `lib/` (injected at build time; duplicates fail the build); a plugin never reads another plugin's files.
- **No hardcoded defaults**: Read endpoints, URLs, hosts, paths, tokens, and credentials from the environment or client `userConfig`; never hardcode them in shipped artifacts.
- **Installed runtime plugins are read-only**: Edit only this source repository, never `~/.gemini/config/plugins/` or `~/.claude/plugins/`.
