---
type: spec
title: Local Install & Release Pipeline
status: ready
tags: [framework, build, install, release, makefile]
---

# Local Install & Release Pipeline

Build, install, and release contracts for this repository. Repository layout and build stages live in [`ARCHITECTURE.md`](ARCHITECTURE.md); user install steps live in [`INSTALL.md`](../INSTALL.md) and [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Local build and install contracts

- **Single entry point:** The root `Makefile` drives all local operations (`make help` lists targets). `make uninstall-dev` aliases `make install` (removing local and release marketplaces so plugins come from the claude.ai org catalog); `make lint` runs `ruff check`, `scripts/check_refs.py`, `basedpyright`, and `gitleaks`.
- **Separate marketplace names:** `aops` (local dev) and `academicOps` (release) are distinct so one install never silently shadows the other.
- **Copy-on-install caches:** Both Claude Code and `agy` copy built plugins into their own caches; source edits in `plugins/` or `lib/` are invisible until `make install-dev` runs (no automatic refresh on git operations). Container workers run the release baked into their image unless launched on a dev ref ([`tmux-interactive-driving.md`](polecat/tmux-interactive-driving.md)).
- **User-level `services` MCP server:** Never shipped inside any plugin (cloud sessions skip plugin MCP servers via `CLAUDE_CODE_SKIP_PLUGIN_MCP_SERVERS=1`). Configured at user level on every surface (`--scope user` on local Claude Code, account connector on Cloud/Cowork, user MCP settings on `agy`) and referenced in skills/agents as `mcp__services__*`.
- **Never edit `dist/`:** `dist/` is generated build output; PRs touching `dist/` are reverted.

## Release path (`dev` → `main` → publish)

- **`dev` is the PR target:** Active development and PRs target `dev`. `.github/workflows/auto-retarget-pr.yml` flips PRs opened against `main` back to `dev` (excluding `release-please` PRs).
- **`main` is automation-only:** Direct pushes and non-release merges to `main` are blocked by branch ruleset. Only release automation (`scripts/publish-dist-to-main.sh`) writes built plugin directories and `.claude-plugin/marketplace.json` to `main`.
- **Stable and RC releases:** Stable releases flow through `release-please` (which owns `pyproject.toml`, `.release-please-manifest.json`, and `vX.Y.Z` tags -- never hand-edit one without the others). Pushing a prerelease tag (`v*-rc*`) or running `.github/workflows/publish-release.yml` publishes tarballs to a GitHub pre-release and commits the build to `main` (never to GHCR).
- **Do not use RC tags to test unreleased work:** Because RC builds commit to `main`, auto-updating hosts pull them at next session start. Test unreleased changes via local `make install-dev` or a crew dev-ref run.
