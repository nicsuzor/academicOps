# academicOps — build & install.

.PHONY: help build build-test install clean clean-plugins test lint format

ROOT := $(shell pwd)
DIST := $(ROOT)/dist
LOCAL_MARKETPLACE := aops

# Plugin marketplace names declared in build/marketplace.toml — the single
# source of truth for what ships.
PLUGIN_NAMES = $(shell uv run python -c "import tomllib, pathlib; d = tomllib.loads(pathlib.Path('build/marketplace.toml').read_text()); print(' '.join(p['name'] for p in d['plugins']))" 2>/dev/null)
STALE_PLUGIN_NAMES = aops aops-cope aops-extras aops-ida aops-jr aops-pkb aops-tools aops-ts pkb

help:
	@echo "make build          - assemble dist/ for every plugin, clients (Claude, agy, openclaw)"
	@echo "make build-test     - build, then validate every dist/ plugin dir with"
	@echo "                      'claude plugin validate' and 'agy plugin validate'"
	@echo "make install        - clean stale local plugin caches"
	@echo "make test           - run unit tests (excludes slow and integration)"
	@echo "make test-integration - run integration tests"
	@echo "make test-all       - run the entire test suite"
	@echo "make lint           - ruff check + documented-reference check + basedpyright"
	@echo "make format         - ruff format + dprint fmt"
	@echo "make clean          - remove dist/"
	@echo "make clean-plugins  - prune stale plugin caches and cowork packages"


# --- Build ---

build:
	@uv run python -m build.build

build-claude:
	@uv run python -m build.build --clients claude

build-agy:
	@uv run python -m build.build --clients agy

build-openclaw:
	@uv run python -m build.build --clients openclaw

# Cowork installs from dist/cowork (directory marketplace or zip upload) and
# launches a plugin's MCP servers with a bare environment — $PKB_MCP_URL does
# not expand there and nothing can supply it after install. build.marketplace
# bakes the URL into dist/cowork's .mcp.json as the stdio launcher's env when
# it is set at build time, and warns when it is not. Deliberately
# NOT a build failure: the published channel ships without a URL, so Cowork's
# services MCP is unusable until there is a real way to configure it
# post-install. Only a local build with PKB_MCP_URL exported produces a
# working Cowork channel.
build-cowork:
	@uv run python -m build.build --clients claude

# Each client ships its own manifest schema (.claude-plugin/plugin.json vs
# plugin.json, agent.md's frontmatter shape, hooks.json's shape) and only
# that client's own CLI can validate against it — build.py has no
# independent checker for either. Not part of `make build`: this runs each
# dist plugin dir through the client that will actually load it, so a
# manifest error surfaces here instead of at install or first use.
build-test: build
	@for p in $(PLUGIN_NAMES); do \
		if [ -d "$(DIST)/$$p" ]; then \
			command claude plugin validate "$(DIST)/$$p" \
				&& echo "✓ claude $$p (unified) validated" \
				|| { echo "x claude $$p validate failed" >&2; exit 1; }; \
			if command -v agy >/dev/null 2>&1; then \
				agy plugin validate --strict "$(DIST)/$$p" \
					&& echo "✓ agy $$p (unified) validated" \
					|| { echo "x agy $$p validate failed" >&2; exit 1; }; \
			fi; \
		else \
			command claude plugin validate "$(DIST)/$$p-claude" \
				&& echo "✓ claude $$p validated" \
				|| { echo "x claude $$p validate failed" >&2; exit 1; }; \
			if command -v agy >/dev/null 2>&1 && [ -d "$(DIST)/$$p-agy" ]; then \
				agy plugin validate "$(DIST)/$$p-agy" \
					&& echo "✓ agy $$p validated" \
					|| { echo "x agy $$p validate failed" >&2; exit 1; }; \
			fi; \
			if command -v claude >/dev/null 2>&1 && [ -d "$(DIST)/$$p-openclaw" ]; then \
				claude plugin validate "$(DIST)/$$p-openclaw" \
					&& echo "✓ openclaw $$p validated" \
					|| { echo "x openclaw $$p validate failed" >&2; exit 1; }; \
			fi; \
		fi; \
		if [ -d "$(DIST)/cowork/$$p" ]; then \
			command claude plugin validate "$(DIST)/cowork/$$p" \
				&& echo "✓ cowork $$p validated" \
				|| { echo "x cowork $$p validate failed" >&2; exit 1; }; \
		fi; \
	done
	@echo "✓ dist/ validated for every plugin and client target"

# --- Install ---

install: clean-plugins
	@command claude plugin marketplace remove $(LOCAL_MARKETPLACE) >/dev/null 2>&1 || true
	@command claude plugin marketplace remove academicOps >/dev/null 2>&1 || true
	@uv run python scripts/clean_plugins.py --remove-marketplaces $(LOCAL_MARKETPLACE) academicOps
	@echo "Install plugins from GitHub beta releases or setup-ai-tools.sh."

# --- Maintenance ---

clean-plugins:
	@uv run python scripts/clean_plugins.py

clean:
	@rm -rf $(DIST)
	@echo "✓ cleaned"

test:
	@uv run pytest tests/

test-integration:
	@uv run pytest -m integration tests/

test-all:
	@uv run pytest -m "" tests/

# Mirrors the Lint and Type Check workflows. basedpyright is invoked exactly as
# .github/workflows/typecheck.yml invokes it, and is the only local entry point
# for it — without this line type errors only surface in CI.
lint:
	@uv run ruff check .
	@uv run python scripts/check_refs.py
	@uv run basedpyright
	@uv run pre-commit run gitleaks --all-files

format:
	@uv run ruff format .
	@uv run dprint fmt
