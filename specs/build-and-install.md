---
type: spec
title: Local Install & Release Pipeline
status: ready
tags: [framework, build, install, release, makefile]
---

# Local Install & Release Pipeline

How a developer turns this checkout into installed plugins on their own machine,
and how a tagged commit becomes the published `dist` branch and a GitHub Release.
Repository layout, plugin boundaries, and build stages are
[`specs/ARCHITECTURE.md`](ARCHITECTURE.md) -- not restated here. Researchers who
just want to _install_ the framework want [`INSTALL.md`](../INSTALL.md) (repo
root) or [`README.md`](../README.md); contributors doing dev setup want
[`CONTRIBUTING.md`](../CONTRIBUTING.md), which points here for design detail.

## 1. Local install (the Makefile)

The root `Makefile` is the single entry point. `build/marketplace.toml` is the
source of truth for the plugin set it installs -- one entry per plugin directory
under `plugins/`, mirroring the table in `ARCHITECTURE.md`.

| Target | Effect |
| - | - |
| `make build` | Assembles `dist/` for every plugin, clients (Claude, agy, openclaw) and channels (cowork, openclaw). |
| `make install-dev` | `build`, then registers `dist/` as the local `aops` marketplace and installs every plugin from it (`aops@aops`). |
| `make uninstall-dev` | Removes the local marketplace and its installs, then restores the released `academicOps` marketplace. |
| `make install` | Removes the local `aops` and `academicOps` marketplaces and their installs; the release is then installed from the claude.ai organisation catalog in the app. |
| `make test` | `uv run pytest tests/` (runs unit tests, excluding `slow` and `integration`). |
| `make test-integration` | `uv run pytest -m integration tests/` (runs tests marked `integration`). |
| `make test-all` | `uv run pytest -m "" tests/` (runs all tests). |
| `make lint` | `ruff check .`. |
| `make format` | `ruff format .` + `dprint fmt`. |
| `make clean` | Removes `dist/`. |
| `make clean-plugins` | Prunes stale plugin caches and Cowork packages via `scripts/clean_plugins.py`. |

The container image is not built here; the installer supplies it
([ARCHITECTURE.md](ARCHITECTURE.md), "Containers").

`aops` (dev, local-directory source) and `academicOps` (release, GitHub-source)
are separate marketplace names specifically so one install can never silently
shadow the other: `claude plugin marketplace add` is a no-op when a name already
exists, so both `install-dev` and `install` remove their own marketplace name
before re-adding it. The `services` MCP server is installed at user level across all surfaces, never shipped inside a plugin (see "User-level `services` MCP server" below).

**User-level `services` MCP server:**
The PKB `services` MCP server is not shipped inside any plugin. Cloud sessions never load plugin MCP servers (`CLAUDE_CODE_SKIP_PLUGIN_MCP_SERVERS=1`). The `services` MCP server is installed at user level on every surface:

1. **Local Claude Code**:
   `claude mcp add --transport http --scope user services <PKB_MCP_URL>` (must use `--scope user`; `--scope local` was observed to register nothing).
2. **Claude Code Cloud & Cowork**:
   Configured via the claude.ai account connector named `services`.
3. **Antigravity (agy)**:
   Configured in user-level MCP settings (`~/.gemini/antigravity-cli/settings.json` or `~/.gemini/antigravity-cli/mcp/services.json`).

Inside agent definitions and skills, PKB tools are referenced as `mcp__services__*` (e.g. `mcp__services__portal_codemode_execute`).

4. **`make clean-plugins` Cowork package pruning**:
   `make clean-plugins` invokes `scripts/clean_plugins.py`, which
   cleans uninstalled Cowork session packages and removes session-level plugin data caches.

Both Claude Code and `agy` install by **copying** the built plugin content into
their own plugin caches -- an edit to `plugins/` is invisible to an installed
session until `make install-dev` rebuilds and reinstalls. Concretely, `claude
plugin install <plugin>@<marketplace>` copies the plugin directory the
marketplace's `.claude-plugin/marketplace.json` `source` field points at into
`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`
(`installed_plugins.json` records the mapping); a subagent spawned from that
session loads its `agents/*.md` from that cache path, not from the working
tree. The version segment is the git-derived string from `build/version.py`
(`get_current_version`), so an uncommitted or unbuilt change never collides
with an already-installed version -- but nothing re-copies an existing version
directory in place, so the cache only ever reflects whatever the last
`make install-dev`/`make install` run built.
There is no automatic refresh on `git pull`, `git merge`, or `git checkout`.
`make install-dev` is run by hand to rebuild `dist/` and refresh the local
plugin cache whenever plugin definitions, instructions, or dependencies change.
In a container, plugin content is the release baked into the image at build
time, and rebuilding the image is the refresh path. A crew container can instead
run a development ref's build, installed as it starts
([tmux-interactive-driving.md](polecat/tmux-interactive-driving.md), "Dev-loop").

## 2. Release path (`dev` → `main` → publish)

academicOps `main` holds the current release's source plus the built plugin objects
of the newest release, release candidates included. Every published tag, and every merge
into `main`, writes its build to `main` through one script, `scripts/publish-dist-to-main.sh`;
nothing else writes built objects there. Publishing to the legacy `nicsuzor/aops` mirror has
stopped as a trial. Direct pushes and non-release merges into `main` are blocked for everyone,
repository admins included, enforced by GitHub branch protection / ruleset (`deletion`,
`non_fast_forward`, and `update` rules on `refs/heads/main`) with only the release-pipeline
automation (GitHub Actions integration id 2921286) allowed to bypass.

### What changed for installs

- **Marketplace ref**: Users install from `main` of `nicsuzor/academicOps` using
  `claude plugin marketplace add nicsuzor/academicOps` (or `nicsuzor/academicOps@main`).
  The previous orphan `dist` branch (`@dist`) is superseded by `main`.
- **Built plugin resolution**: Claude Code reads `.claude-plugin/marketplace.json` at the root
  of `main`, where each plugin points to `./<plugin>-claude` (also committed to `main`).
  `<plugin>-agy` builds sit beside them.
- **Release candidates reach `main`**: a host whose `academicOps` marketplace has auto-update on
  receives each release candidate at its next session start. The GitHub Release tarballs carry
  the same build, for Antigravity and for container images.
- **Discontinued mirrors**: `nicsuzor/aops` is no longer updated or published to.

### How each release candidate is now published

1. **Active development and validation.** Work proceeds on `dev`.
   Pull requests into `dev` run the full `pr-pipeline.yml` suite (Lint, Type Check, Pytest).
2. **Publishing release candidates.** Release candidates are published via GitHub pre-releases:
   - **Trigger conditions**: Pushing a pre-release tag of the form `vX.Y.Z-<label>.<n>` (such as `v1.17.1-beta.4`) on `dev` or a release line, or manually triggering `.github/workflows/publish-release.yml` via `workflow_dispatch` with such a `tag` input. Other forms (`v1.0-rc6`, `v1.17.1rc1`) build but cannot publish to `main`: the publish script cannot order them against `main`'s version and fails.
   - **Flags and options**: The workflow runs Pytest, validates PEP 440 version formatting (`build.version --validate`), builds distribution archives with `uv run python -m build.build --set-version <version>`, and attaches the tarballs (`dist/*.tar.gz`) to a GitHub Release marked explicitly with `--prerelease` (`gh release create ... --prerelease` or `gh release edit ... --prerelease`). Stable manifest coherence checks (G2) are skipped for RC builds as pre-releases are not tracked by `.release-please-manifest.json`.
   - **Publish to `main`**: after the GitHub Release, the same build is committed to `main` by `scripts/publish-dist-to-main.sh`, so the Claude Code marketplace on `main` always serves the newest release, candidates included. A candidate is pushed to `main` directly; a full release goes through a `publish/v<version>` pull request merged at once, the event on which the claude.ai organisation marketplace syncs to app sessions ([ADR-0029](decisions/0029-publish-releases-to-main-through-a-merged-pull-request.md)). The script refuses a version lower than `main` carries. A manual run checks out the tag it names, not the branch it was started from.
   - **Publish constraints**: RC builds never publish to container registries (GHCR).
3. **Publishing stable release to `main`.** Stable releases reach `main` via `release-please`
   (triggered on pushes to `dev`) or a forced manual build pipeline executing
   `scripts/publish-dist-to-main.sh` under the release automation integration bypass. Direct human or admin pushes to `main` are blocked.
4. **Build on merge.** Every merge into `main` triggers `.github/workflows/build-extension.yml`.
   The workflow:
   - Computes the version from `build.version`.
   - Runs `uv run python -m build.build --set-version <version>`.
   - Publishes with `scripts/publish-dist-to-main.sh`, which replaces each built directory
     (`<plugin>-claude/`, `<plugin>-agy/`, `<plugin>-openclaw/`, `cowork/`) whole at the root of
     `main`, writes `.claude-plugin/marketplace.json` and `.aops-image-metadata.json`, and commits
     on the tip of `main` with `[skip ci]`. A version computed this way carries build metadata
     (`+g<sha>`), so it is never sent down the pull-request path; the script refuses it when it
     ranks below the version `main` carries.
   - Writes only to `main` (no writes to `dist` or `nicsuzor/aops`).
5. **Stable GitHub Releases.** Annotated release tags (`vX.Y.Z`) pushed on `main` trigger `.github/workflows/publish-release.yml` to upload tarball archives (`dist/*.tar.gz`) to a stable GitHub Release.

### Automatic PR retargeting (`main` → `dev`)

Because `main` is the published distribution and release branch rather than a direct development branch,
pull requests must not target `main`. `dev` is the active development branch and default target for PRs.
To prevent human or agent pull requests accidentally opened against `main` (which GitHub selects by default
as the repository's default branch), `.github/workflows/auto-retarget-pr.yml` automatically flips any opened
or reopened pull request whose base branch is `main` to target `dev` (excluding automated `release-please` PRs).
Because `pull_request_target` workflows resolve from the default branch, `scripts/publish-dist-to-main.sh`
copies the workflow file onto `main` on every publish.

A manual release of a specific commit: push a prerelease tag at that commit --
e.g. `git tag v<next>-rc.1 <sha> && git push origin v<next>-rc.1`. This publishes
to `main`, which auto-updating hosts take at their next session start, so it is
never a way to test unreleased work; that is the crew dev-ref run
([tmux-interactive-driving.md](polecat/tmux-interactive-driving.md), "Dev-loop").

## 3. Common breakage modes

- **Plugin enabled but `/hooks` doesn't list its events.** Claude Code couldn't
  read `hooks/hooks.json` -- usually a JSON syntax error or an unresolvable
  command path. Inspect with `uv run python -c "import json; json.load(open('hooks/hooks.json'))"`.
- **A local dev install (`make install-dev`) isn't shadowing a release install,
  or vice versa.** Check `claude plugin marketplace list` for both `aops` (dev)
  and `academicOps` (release) -- a stale one of either can silently win. Run
  `make uninstall-dev` before `make install` to reset.
- **Stable release aborted with a version mismatch.** The pushed tag, the
  committed `pyproject.toml` version, and `.release-please-manifest.json`
  disagree -- `release-please` owns all three; don't hand-edit one without the
  others.

## 4. Do not modify

Files under `dist/` are build outputs. Edit `plugins/`, `lib/`, or `build/` and
rerun `make build`. PRs that touch `dist/` will be reverted.
