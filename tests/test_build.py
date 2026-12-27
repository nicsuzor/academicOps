"""Tests for the academicOps build system (build/build.py).

Runs the real builder against the fixture plugins in build/testdata/ (two
throwaway plugins, "alpha" and "beta" — see build/testdata/marketplace.toml)
and asserts the output tree for both clients. plugins/ and lib/ don't exist
in the real repo yet, so these fixtures are the only thing exercising the
builder end to end until they land.
"""

import json
import tarfile
import tomllib
import zipfile
from pathlib import Path

import pytest
import yaml

from build.build import CLIENT_ADAPTERS, build_all, discover_plugins
from build.context import CLIENTS
from build.errors import BuildError
from build.manifest import merge_one_level, render_template
from build.marketplace import load_marketplace_toml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTDATA = PROJECT_ROOT / "build" / "testdata"
MARKETPLACE = TESTDATA / "marketplace.toml"
REAL_MARKETPLACE = PROJECT_ROOT / "build" / "marketplace.toml"
POLICY_FILE = PROJECT_ROOT / "tests" / "policy.toml"
VERSION = "0.0.0.dev0"


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    dist_root = tmp_path_factory.mktemp("build-dist")
    build_all(TESTDATA, dist_root, marketplace_path=MARKETPLACE, version=VERSION)
    return dist_root


@pytest.fixture(scope="module")
def built_real(tmp_path_factory) -> Path:
    """All real plugins from build/marketplace.toml across every client."""
    dist_root = tmp_path_factory.mktemp("build-dist-real")
    build_all(
        PROJECT_ROOT,
        dist_root,
        marketplace_path=REAL_MARKETPLACE,
        clients=CLIENTS,
        version=VERSION,
    )
    return dist_root


# --- stage 1/2: shared injection + include resolution -----------------------


def test_shared_single_file_injected_both_clients(built):
    for client in ("claude", "agy"):
        assert (built / f"fixture-alpha-{client}" / "hooks" / "hook.py").is_file()


def test_pyproject_toml_included_in_built_distributions(built_real):
    """AC4: Build must ensure pyproject.toml is generated and included in built plugin distributions."""
    decl = load_marketplace_toml(REAL_MARKETPLACE)
    for entry in decl["plugins"]:
        name = entry["name"]
        for client in entry.get("clients", CLIENTS):
            build_dir = built_real / f"{name}-{client}"
            pyproject = build_dir / "pyproject.toml"
            assert pyproject.is_file(), f"{build_dir.name} is missing pyproject.toml"
            content = pyproject.read_text(encoding="utf-8")
            assert f'name = "{name}"' in content
            assert "opentelemetry" in content


def test_consolidated_three_plugins_build_structure(built_real):
    """Built distributions and marketplace catalogs match build/marketplace.toml, plugin manifests, and tests/policy.toml."""
    decl = load_marketplace_toml(REAL_MARKETPLACE)
    policy = tomllib.loads(POLICY_FILE.read_text(encoding="utf-8")).get("plugins", {})
    hookless_policy = set(policy.get("hookless", []))
    no_core_policy = set(policy.get("no_core_md", []))
    excluded_clients_policy = policy.get("excluded_clients", {})

    expected_by_client: dict[str, set[str]] = {client: set() for client in CLIENTS}
    for entry in decl["plugins"]:
        name = entry["name"]
        src_dir = PROJECT_ROOT / "plugins" / entry["directory"]
        expected_clients = tuple(entry.get("clients", CLIENTS))
        for client in excluded_clients_policy.get(name, []):
            assert client not in expected_clients, (
                f"{name}: excluded client {client!r} still listed in marketplace.toml"
            )

        has_core = (src_dir / "CORE.md").is_file()
        has_hooks = (src_dir / "manifest" / "hooks.json").is_file()
        has_python_hooks = (src_dir / "hooks" / "handlers.py").is_file()
        has_rules = (src_dir / "rules").is_dir()
        has_auto_mode = (src_dir / "manifest" / "auto-mode.json").is_file()
        if name in hookless_policy:
            assert not has_hooks, f"{name}: policy requires hookless plugin"
        if name in no_core_policy:
            assert not has_core, f"{name}: policy requires no CORE.md"

        plugin_manifest = json.loads((src_dir / "manifest" / "plugin.json").read_text("utf-8"))
        manifest_clients = plugin_manifest.get("clients", {})

        for client in CLIENTS:
            build_dir = built_real / f"{name}-{client}"
            if client not in expected_clients:
                assert not build_dir.exists(), (
                    f"unexpected build dir for unlisted client: {build_dir}"
                )
                continue

            expected_by_client[client].add(name)
            assert build_dir.is_dir()
            assert (build_dir / "CORE.md").is_file() == has_core

            if client == "agy":
                assert (build_dir / "plugin.json").is_file()
            else:
                built_manifest = json.loads(
                    (build_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
                )
                expected_mcp = manifest_clients.get(client, {}).get("mcpServers", {})
                for server in expected_mcp:
                    assert server in built_manifest.get("mcpServers", {})

            if has_hooks:
                if client == "agy":
                    assert (build_dir / "hooks.json").is_file()
                else:
                    assert (build_dir / "hooks" / "hooks.json").is_file()
                if has_python_hooks:
                    assert (build_dir / "hooks" / "dispatch.py").is_file()
                    assert (build_dir / "hooks" / "handlers.py").is_file()
                    if client == "claude":
                        assert (build_dir / "hooks" / "claude_code_tracer.py").is_file()
                    elif client == "agy":
                        assert (build_dir / "hooks" / "agy_tracer.py").is_file()
                else:
                    for hook_file in (src_dir / "hooks").iterdir():
                        if hook_file.is_file():
                            assert (build_dir / "hooks" / hook_file.name).is_file()
            else:
                assert not (build_dir / "hooks").exists()
                assert not (build_dir / "hooks.json").exists()

            assert not (build_dir / "axioms.jsonl").exists()
            if has_rules:
                assert not any(p.is_dir() for p in (build_dir / "rules").iterdir())
                for rule_file in (src_dir / "rules").rglob("*.md"):
                    shipped_rule = build_dir / "rules" / rule_file.name
                    assert shipped_rule.is_file()
                    assert shipped_rule.read_bytes() == rule_file.read_bytes()
            else:
                assert not (build_dir / "rules").exists()

            if client == "claude":
                assert (build_dir / "auto-mode.json").is_file() == has_auto_mode
            else:
                assert not (build_dir / "auto-mode.json").exists()

            skills_dir = src_dir / "skills"
            if skills_dir.is_dir():
                for skill in skills_dir.iterdir():
                    if (skill / "SKILL.md").is_file():
                        assert (build_dir / "skills" / skill.name / "SKILL.md").is_file()

    claude_mkt = json.loads((built_real / ".claude-plugin" / "marketplace.json").read_text())
    assert {p["name"] for p in claude_mkt["plugins"]} == expected_by_client["claude"]
    agy_plugins = {p.name for p in (built_real / "plugins").iterdir() if p.is_dir()}
    assert agy_plugins == expected_by_client["agy"]


# --- stage 3: manifest rendering --------------------------------------------


def _template(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "hooks.template.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_template_renders_the_client_section(tmp_path):
    """Client sections nest under `clients`, keeping the top level for plugin
    identity. Reading the client key at the top level instead finds nothing and
    renders every event away — the plugin builds clean and ships with no
    hooks.json at all."""
    path = _template(
        tmp_path,
        {
            "manifestVersion": "1.0",
            "name": "ida",
            "clients": {
                "claude": {"hooks": {"SessionStart": [], "Stop": []}},
                "agy": {"hooks": {"PreToolUse": []}},
            },
        },
    )
    assert sorted(render_template(path, "claude")["hooks"]) == ["SessionStart", "Stop"]
    assert sorted(render_template(path, "agy")["hooks"]) == ["PreToolUse"]


def test_base_section_merges_under_the_client_section(tmp_path):
    """`__base__` carries what every client shares; the client's own section
    merges on top of it."""
    path = _template(
        tmp_path,
        {
            "manifestVersion": "1.0",
            "clients": {
                "__base__": {"hooks": {"Stop": []}},
                "claude": {"hooks": {"SessionStart": []}},
            },
        },
    )
    assert render_template(path, "claude") == {"hooks": {"Stop": [], "SessionStart": []}}


def test_template_without_clients_is_a_hard_error(tmp_path):
    """Rendering it empty would be indistinguishable from a plugin that
    genuinely has no hooks on any client."""
    path = _template(tmp_path, {"manifestVersion": "1.0", "name": "ida"})
    with pytest.raises(BuildError, match="clients"):
        render_template(path, "claude")


def test_template_without_a_manifest_version_is_a_hard_error(tmp_path):
    """The pre-versioned shape keyed sections at the top level. Still reading
    them there would render a versioned template's identity keys as clients, so
    the absent version is refused rather than guessed at."""
    path = _template(tmp_path, {"__base__": {}, "claude": {"hooks": {"Stop": []}}})
    with pytest.raises(BuildError, match="manifestVersion"):
        render_template(path, "claude")


def test_unknown_manifest_version_is_a_hard_error(tmp_path):
    path = _template(tmp_path, {"manifestVersion": "2.0", "clients": {"claude": {}}})
    with pytest.raises(BuildError, match="manifestVersion"):
        render_template(path, "claude")


def test_hooks_json_rendered_per_client(built):
    """One template, two files that agree about nothing.

    Claude Code keys by event under a `hooks` wrapper and expands a plugin-root
    variable. agy keys by hook NAME with the events one level down, and defines
    no plugin-root variable at all — it runs the command from the directory
    holding `hooks.json`, so the path is rewritten relative to the plugin root.
    """
    claude_hooks = json.loads((built / "fixture-alpha-claude" / "hooks" / "hooks.json").read_text())
    agy_hooks = json.loads((built / "fixture-alpha-agy" / "hooks.json").read_text())

    claude_cmd = claude_hooks["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    assert claude_cmd == '"${CLAUDE_PLUGIN_ROOT}/hooks/hook.py"'

    assert list(agy_hooks) == ["fixture-alpha"]
    group = agy_hooks["fixture-alpha"]["PreToolUse"][0]
    assert group["matcher"] == "*"  # no matcher in the template means every tool
    assert group["hooks"][0]["command"] == "hooks/hook.py"


def test_agy_rejects_an_event_it_cannot_fire(tmp_path):
    """agy fires hook events and no SessionEnd event. A
    template wiring one anyway would ship a key agy silently ignores — a hook
    indistinguishable from a working one — so the build stops instead."""
    from build.clients.agy import _to_agy_hooks
    from build.context import BuildContext, Plugin

    ctx = BuildContext(
        plugin=Plugin(
            directory="ts",
            marketplace_name="aops-ts",
            description="desc",
            category="productivity",
            source_dir=tmp_path,
        ),
        client="agy",
        version=VERSION,
        manifests={},
    )
    config = {"hooks": {"SessionEnd": [{"hooks": [{"command": "bash up.sh"}]}]}}
    with pytest.raises(BuildError, match="SessionEnd"):
        _to_agy_hooks(config, ctx)


def test_agy_accepts_session_start_as_flat_event(tmp_path):
    """agy's lifecycle hooks embed SessionStart as a supported flat event."""
    from build.clients.agy import _to_agy_hooks
    from build.context import BuildContext, Plugin

    ctx = BuildContext(
        plugin=Plugin(
            directory="ida",
            marketplace_name="ida",
            description="desc",
            category="productivity",
            source_dir=tmp_path,
        ),
        client="agy",
        version=VERSION,
        manifests={},
    )
    config = {
        "hooks": {
            "SessionStart": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": 'uv run --project "${AGY_PLUGIN_ROOT}" python "${AGY_PLUGIN_ROOT}/hooks/dispatch.py" agy SessionStart',
                        }
                    ]
                }
            ]
        }
    }
    agy_hooks = _to_agy_hooks(config, ctx)
    assert "ida" in agy_hooks
    assert "SessionStart" in agy_hooks["ida"]
    entries = agy_hooks["ida"]["SessionStart"]
    assert len(entries) == 1
    assert entries[0]["type"] == "command"
    assert entries[0]["command"] == "uv run --project . python hooks/dispatch.py agy SessionStart"


def _agy_ctx(tmp_path, directory="aops", name="aops"):
    from build.context import BuildContext, Plugin

    return BuildContext(
        plugin=Plugin(
            directory=directory,
            marketplace_name=name,
            description="desc",
            category="productivity",
            source_dir=tmp_path,
        ),
        client="agy",
        version=VERSION,
        manifests={},
    )


def test_agy_rejects_an_mcp_server_it_would_launch_with_an_unexpanded_variable(tmp_path):
    """The exact config that shipped: a plugin-root variable agy does not have,
    in a file agy substitutes nothing in. It reaches the launcher as the
    literal text `${AGY_PLUGIN_ROOT}/scripts/run-mcp.sh`, so the server never
    starts and its tools never appear — with no error anyone sees."""
    from build.clients.agy import _checked_mcp

    servers = {
        "services": {
            "command": "bash",
            "args": ["${AGY_PLUGIN_ROOT}/scripts/run-mcp.sh"],
            "env": {"PKB_MCP_URL": "${PKB_MCP_URL}"},
        }
    }
    with pytest.raises(BuildError, match=r"AGY_PLUGIN_ROOT"):
        _checked_mcp(servers, _agy_ctx(tmp_path))


def test_agy_allows_the_two_placeholders_its_post_install_fixup_resolves(tmp_path):
    """`${extensionPath}` and `${CLAUDE_PLUGIN_ROOT}` are the one exception: the
    aops-crew image's `docker_gemini_fixups.py fixup-mcp-config-paths` rewrites
    either token, in any installed plugin's `mcp_config.json`, to that plugin's
    real on-disk install directory — after `agy plugin install` has copied it
    there. This is the mechanism a plugin-relative command path needs, applied
    post-install instead of at template-render time, and it is available to
    every plugin the same way, not just this one."""
    from build.clients.agy import _checked_mcp

    servers = {
        "services": {
            "command": "bash",
            "args": ["${extensionPath}/scripts/run-mcp.sh"],
        }
    }
    assert _checked_mcp(servers, _agy_ctx(tmp_path)) == {"mcpServers": servers}

    servers_claude_root = {
        "services": {"command": "bash", "args": ["${CLAUDE_PLUGIN_ROOT}/scripts/run-mcp.sh"]}
    }
    assert _checked_mcp(servers_claude_root, _agy_ctx(tmp_path)) == {
        "mcpServers": servers_claude_root
    }


def test_agy_rejects_a_shell_variable_in_an_mcp_server_url(tmp_path):
    """A bare `$NAME` in serverUrl never expands: agy dials the URL over HTTP
    without a shell, the load of the whole mcp_config.json fails, and the
    plugin's correctly configured stdio servers lose their tools with it."""
    from build.clients.agy import _checked_mcp

    with pytest.raises(BuildError, match="serverUrl"):
        _checked_mcp({"services-http": {"serverUrl": "$PKB_MCP_URL"}}, _agy_ctx(tmp_path))
    with pytest.raises(BuildError, match="serverUrl"):
        _checked_mcp({"services-http": {"url": "$PKB_MCP_URL/mcp"}}, _agy_ctx(tmp_path))

    literal = {"services-http": {"serverUrl": "https://example.invalid/mcp"}}
    assert _checked_mcp(literal, _agy_ctx(tmp_path)) == {"mcpServers": literal}

    # The same text inside a stdio command is expanded by the shell that runs it.
    shell = {
        "services": {"command": "bash", "args": ["-c", 'fastmcp run "$PKB_MCP_URL"']},
    }
    assert _checked_mcp(shell, _agy_ctx(tmp_path)) == {"mcpServers": shell}


def test_agy_rejects_an_mcp_server_that_is_neither_stdio_nor_remote(tmp_path):
    """agy's own rule: a server must have either `command` or `serverUrl`, and
    cannot have both."""
    from build.clients.agy import _checked_mcp

    with pytest.raises(BuildError, match="exactly one"):
        _checked_mcp({"services": {"args": ["x"]}}, _agy_ctx(tmp_path))
    with pytest.raises(BuildError, match="exactly one"):
        _checked_mcp(
            {"services": {"command": "bash", "serverUrl": "https://example.invalid/sse"}},
            _agy_ctx(tmp_path),
        )


def test_agy_accepts_a_server_it_can_actually_launch(tmp_path):
    """The guard must not be a blanket refusal — both transports agy documents
    pass through untouched."""
    from build.clients.agy import _checked_mcp

    stdio = {"services": {"command": "pkb-mcp-server", "args": ["--stdio"]}}
    assert _checked_mcp(stdio, _agy_ctx(tmp_path)) == {"mcpServers": stdio}

    remote = {"services": {"serverUrl": "https://mcp.example.invalid/sse"}}
    assert _checked_mcp(remote, _agy_ctx(tmp_path)) == {"mcpServers": remote}


def test_mcp_json_rendered_per_client(built):
    assert (built / "fixture-alpha-claude" / ".mcp.json").is_file()
    assert (built / "fixture-alpha-agy" / "mcp_config.json").is_file()


def test_minimal_plugin_has_no_optional_manifests(built):
    for base in (built / "fixture-beta-claude", built / "fixture-beta-agy"):
        assert not (base / "hooks").exists()
        assert not (base / ".mcp.json").exists()
        assert not (base / "mcp_config.json").exists()


def test_merge_one_level_dict_merges_shallow():
    base = {"a": {"x": 1, "y": 2}, "b": "base"}
    override = {"a": {"y": 3}, "c": "new"}
    assert merge_one_level(base, override) == {"a": {"x": 1, "y": 3}, "b": "base", "c": "new"}


def test_merge_one_level_list_replaces_outright():
    assert merge_one_level({"items": [1, 2, 3]}, {"items": [4]}) == {"items": [4]}


# --- stage 4: client adaptation ---------------------------------------------


def test_claude_manifest_paths(built):
    base = built / "fixture-alpha-claude"
    assert (base / ".claude-plugin" / "plugin.json").is_file()
    assert (base / "hooks" / "hooks.json").is_file()
    assert (base / ".mcp.json").is_file()
    # Claude auto-discovers commands/*.md — the source stays put, untouched.
    assert (base / "commands" / "greet.md").is_file()


def test_agy_manifest_paths(built):
    base = built / "fixture-alpha-agy"
    assert (base / "plugin.json").is_file()
    assert (base / "hooks.json").is_file()
    assert (base / "mcp_config.json").is_file()


def test_agy_command_converted_to_skill(built):
    skill = built / "fixture-alpha-agy" / "skills" / "cmd-greet" / "SKILL.md"
    assert skill.is_file()
    content = skill.read_text()
    assert "type: skill" in content
    assert "type: command" not in content
    assert not (built / "fixture-alpha-agy" / "commands").exists()


def test_agy_agent_tool_names_are_translated(built):
    import yaml

    claude_agent = built / "fixture-alpha-claude" / "agents" / "alpha-agent.md"
    claude_fm = yaml.safe_load(claude_agent.read_text().split("---")[1])
    assert claude_fm["tools"] == ["Read", "Write", "Agent", "AskUserQuestion", "Grep"]

    agy_agent = built / "fixture-alpha-agy" / "agents" / "alpha-agent.md"
    agy_fm = yaml.safe_load(agy_agent.read_text().split("---")[1])
    assert agy_fm["tools"] == [
        "read_file",
        "write_file",
        "invoke_subagent",
        "manage_subagents",
        "send_message",
        "ask_question",
    ]


def test_agent_no_tools_key_semantics(built_real):
    """pauli.md sets no `tools:` key in source frontmatter.
    Claude: leaves tools unset (inherits everything).
    agy: emits full accepted tools vocabulary.
    """
    import yaml

    from build.tools import load_tool_config

    accepted_tools, _ = load_tool_config()

    claude_agent = built_real / "crew-claude" / "agents" / "pauli.md"
    claude_fm = yaml.safe_load(claude_agent.read_text().split("---")[1])
    assert "tools" not in claude_fm

    agy_agent = built_real / "crew-agy" / "agents" / "pauli.md"
    agy_fm = yaml.safe_load(agy_agent.read_text().split("---")[1])
    assert agy_fm["tools"] == accepted_tools


def test_agy_agent_carries_source_color_through_unmodified(built_real):
    """Client-agnostic frontmatter fields like `color` are not touched by the
    per-client adapters. The expected value is read from the source agent
    file, not restated, so this only fails if the build actually changes it."""
    import yaml

    source_pauli = PROJECT_ROOT / "plugins" / "crew" / "agents" / "pauli.md"
    source_fm = yaml.safe_load(source_pauli.read_text().split("---")[1])

    agy_pauli = built_real / "crew-agy" / "agents" / "pauli.md"
    agy_pauli_fm = yaml.safe_load(agy_pauli.read_text().split("---")[1])
    assert agy_pauli_fm["color"] == source_fm["color"]


def test_agy_agent_body_carries_source_body_unchanged(built):
    """_adapt_agents prepends the '# Agent System Instructions' heading when absent
    and otherwise carries the source agent body through without unprefixed non-plugin text
    changes, even when translated tools include send_message."""
    source_raw = (TESTDATA / "plugins" / "alpha" / "agents" / "alpha-agent.md").read_text(
        encoding="utf-8"
    )
    source_body = source_raw.split("---", 2)[2].strip()

    agy_raw = (built / "fixture-alpha-agy" / "agents" / "alpha-agent.md").read_text(
        encoding="utf-8"
    )
    agy_body = agy_raw.split("---", 2)[2].strip()

    assert agy_body == f"# Agent System Instructions\n\n{source_body}"


def test_agy_agent_body_strips_ida_crew_prefixes_only_on_agy(tmp_path):
    """Claude Code requires `plugin:name` for Agent; agy resolves bare names.
    _adapt_agents strips `ida:` and `crew:` prefixes from agent/skill names in
    agent bodies on agy while leaving URLs untouched and Claude Code unchanged."""
    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    source_text = (
        "---\n"
        "name: prefix-agent\n"
        "description: Prefix rewrite check\n"
        "tools:\n"
        "  - Read\n"
        "---\n\n"
        "Load `ida:rewrite`, delegate to `ida:ida`, `crew:pauli`, `crew:james`, "
        "and `crew:bayard`. Keep https://example.com/ida:foo and pkb://guides/capture."
    )

    claude_dir = tmp_path / "prefix-claude"
    (claude_dir / "agents").mkdir(parents=True)
    (claude_dir / "agents" / "prefix-agent.md").write_text(source_text, encoding="utf-8")
    adapt_claude(
        claude_dir,
        BuildContext(
            plugin=Plugin(
                directory="prefix",
                marketplace_name="prefix",
                description="desc",
                category="productivity",
                source_dir=claude_dir,
            ),
            client="claude",
            version=VERSION,
            manifests={"plugin": {"name": "prefix"}},
        ),
    )
    claude_body = (claude_dir / "agents" / "prefix-agent.md").read_text().split("---", 2)[2]
    assert "`ida:rewrite`" in claude_body
    assert "`crew:bayard`" in claude_body

    agy_dir = tmp_path / "prefix-agy"
    (agy_dir / "agents").mkdir(parents=True)
    (agy_dir / "agents" / "prefix-agent.md").write_text(source_text, encoding="utf-8")
    adapt_agy(
        agy_dir,
        BuildContext(
            plugin=Plugin(
                directory="prefix",
                marketplace_name="prefix",
                description="desc",
                category="productivity",
                source_dir=agy_dir,
            ),
            client="agy",
            version=VERSION,
            manifests={"plugin": {"name": "prefix"}},
        ),
    )
    agy_body = (agy_dir / "agents" / "prefix-agent.md").read_text().split("---", 2)[2]
    for bare in ("`rewrite`", "`ida`", "`pauli`", "`james`", "`bayard`"):
        assert bare in agy_body
    for prefixed in ("ida:rewrite", "ida:ida", "crew:pauli", "crew:james", "crew:bayard"):
        assert prefixed not in agy_body
    assert "https://example.com/ida:foo" in agy_body
    assert "pkb://guides/capture" in agy_body


def test_agy_skill_markdown_strips_ida_crew_prefixes_only_on_agy(tmp_path):
    """agy resolves bare skill/agent names, so _adapt_skills strips `ida:` and
    `crew:` prefixes from skills/**/*.md on agy while leaving URLs and Claude Code unchanged."""
    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    source_text = (
        "Load `ida:rewrite` and ask `crew:pauli`. "
        "Keep https://example.com/ida:foo and pkb://guides/capture.\n"
    )

    claude_dir = tmp_path / "skill-prefix-claude"
    (claude_dir / "skills" / "sample").mkdir(parents=True)
    (claude_dir / "skills" / "sample" / "SKILL.md").write_text(source_text, encoding="utf-8")
    adapt_claude(
        claude_dir,
        BuildContext(
            plugin=Plugin(
                directory="skill-prefix",
                marketplace_name="skill-prefix",
                description="desc",
                category="productivity",
                source_dir=claude_dir,
            ),
            client="claude",
            version=VERSION,
            manifests={"plugin": {"name": "skill-prefix"}},
        ),
    )
    claude_skill = (claude_dir / "skills" / "sample" / "SKILL.md").read_text(encoding="utf-8")
    assert "`ida:rewrite`" in claude_skill
    assert "`crew:pauli`" in claude_skill

    agy_dir = tmp_path / "skill-prefix-agy"
    (agy_dir / "skills" / "sample").mkdir(parents=True)
    (agy_dir / "skills" / "sample" / "SKILL.md").write_text(source_text, encoding="utf-8")
    adapt_agy(
        agy_dir,
        BuildContext(
            plugin=Plugin(
                directory="skill-prefix",
                marketplace_name="skill-prefix",
                description="desc",
                category="productivity",
                source_dir=agy_dir,
            ),
            client="agy",
            version=VERSION,
            manifests={"plugin": {"name": "skill-prefix"}},
        ),
    )
    agy_skill = (agy_dir / "skills" / "sample" / "SKILL.md").read_text(encoding="utf-8")
    assert "`rewrite`" in agy_skill
    assert "`pauli`" in agy_skill
    assert "ida:rewrite" not in agy_skill
    assert "crew:pauli" not in agy_skill
    assert "https://example.com/ida:foo" in agy_skill
    assert "pkb://guides/capture" in agy_skill


def test_agent_empty_tools_list_raises_build_error(tmp_path):
    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "bad-agent-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "bad.md").write_text(
        "---\nname: bad\ndescription: Bad agent\ntools: []\n---\n\nBody", encoding="utf-8"
    )

    ctx = BuildContext(
        plugin=Plugin(
            directory="bad-agent-plugin",
            marketplace_name="bad-agent",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "bad-agent"}},
    )

    with pytest.raises(BuildError, match="empty 'tools' list"):
        adapt_agy(plugin_dir, ctx)

    ctx_claude = BuildContext(
        plugin=Plugin(
            directory="bad-agent-plugin",
            marketplace_name="bad-agent",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "bad-agent"}},
    )

    with pytest.raises(BuildError, match="empty 'tools' list"):
        adapt_claude(plugin_dir, ctx_claude)


def test_agent_all_no_equivalent_tools_raises_build_error(tmp_path):
    from build.clients.agy import adapt as adapt_agy
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "no-eq-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "noeq.md").write_text(
        "---\nname: noeq\ndescription: No eq agent\ntools:\n  - Monitor\n  - ListAgents\n---\n\nBody",
        encoding="utf-8",
    )

    ctx = BuildContext(
        plugin=Plugin(
            directory="no-eq-plugin",
            marketplace_name="no-eq",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "no-eq"}},
    )

    with pytest.raises(BuildError, match="yielded 0 tools"):
        adapt_agy(plugin_dir, ctx)


def test_todowrite_translates_to_update_steps_for_agy(tmp_path):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    source_text = "---\nname: todo\ndescription: Todo agent\ntools:\n  - AskUserQuestion\n  - TodoWrite\n---\n\nBody"
    claude_dir = tmp_path / "todo-claude"
    (claude_dir / "agents").mkdir(parents=True)
    (claude_dir / "agents" / "todo.md").write_text(source_text, encoding="utf-8")

    agy_dir = tmp_path / "todo-agy"
    (agy_dir / "agents").mkdir(parents=True)
    (agy_dir / "agents" / "todo.md").write_text(source_text, encoding="utf-8")

    ctx_claude = BuildContext(
        plugin=Plugin(
            directory="todo-plugin",
            marketplace_name="todo",
            description="desc",
            category="productivity",
            source_dir=claude_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "todo"}},
    )
    adapt_claude(claude_dir, ctx_claude)
    claude_fm = yaml.safe_load((claude_dir / "agents" / "todo.md").read_text().split("---")[1])
    assert claude_fm["tools"] == ["AskUserQuestion", "TodoWrite"]

    ctx_agy = BuildContext(
        plugin=Plugin(
            directory="todo-plugin",
            marketplace_name="todo",
            description="desc",
            category="productivity",
            source_dir=agy_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "todo"}},
    )
    adapt_agy(agy_dir, ctx_agy)
    agy_fm = yaml.safe_load((agy_dir / "agents" / "todo.md").read_text().split("---")[1])
    assert agy_fm["tools"] == ["ask_question", "update_steps"]


def test_agent_partial_no_equivalent_tools_drops_them_and_succeeds(tmp_path):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "partial-eq-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "partial.md").write_text(
        "---\nname: partial\ndescription: Partial eq agent\ntools:\n  - Read\n  - Monitor\n---\n\nBody",
        encoding="utf-8",
    )

    ctx = BuildContext(
        plugin=Plugin(
            directory="partial-eq-plugin",
            marketplace_name="partial-eq",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "partial-eq"}},
    )

    adapt_agy(plugin_dir, ctx)
    res = yaml.safe_load((agents_dir / "partial.md").read_text().split("---")[1])
    assert res["tools"] == ["read_file"]


def test_agent_emitted_tool_not_in_vocabulary_raises_build_error(tmp_path):
    from build.tools import process_agent_tools_agy

    with pytest.raises(BuildError, match="not in agy accepted tool vocabulary"):
        process_agent_tools_agy(
            raw_tools=["Read"],
            has_tools_key=True,
            agent_name="test-agent",
            file_path=tmp_path / "test.md",
            accepted_tools=["run_command"],
            tool_map={"Read": ["read_file"]},
        )


def test_agent_invalid_name_raises_build_error(tmp_path):
    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "invalid-name-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "invalid_name.md").write_text(
        "---\nname: invalid_name\ndescription: Invalid name agent\n---\n\nBody",
        encoding="utf-8",
    )

    ctx = BuildContext(
        plugin=Plugin(
            directory="invalid-name-plugin",
            marketplace_name="invalid-name",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "invalid-name"}},
    )

    with pytest.raises(BuildError, match="invalid agent name"):
        adapt_agy(plugin_dir, ctx)

    ctx_claude = BuildContext(
        plugin=Plugin(
            directory="invalid-name-plugin",
            marketplace_name="invalid-name",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "invalid-name"}},
    )

    with pytest.raises(BuildError, match="invalid agent name"):
        adapt_claude(plugin_dir, ctx_claude)


def test_resolve_client_agents_renames_matching_and_deletes_other(tmp_path):
    from build.agents import resolve_client_agents

    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    (agents_dir / "james.claude.md").write_text("claude content", encoding="utf-8")
    (agents_dir / "james.agy.md").write_text("agy content", encoding="utf-8")
    (agents_dir / "shared.md").write_text("shared content", encoding="utf-8")

    resolve_client_agents(agents_dir, "claude")

    assert (agents_dir / "james.md").read_text(encoding="utf-8") == "claude content"
    assert not (agents_dir / "james.claude.md").exists()
    assert not (agents_dir / "james.agy.md").exists()
    assert (agents_dir / "shared.md").read_text(encoding="utf-8") == "shared content"


def test_resolve_client_agents_for_agy(tmp_path):
    from build.agents import resolve_client_agents

    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    (agents_dir / "james.claude.md").write_text("claude content", encoding="utf-8")
    (agents_dir / "james.agy.md").write_text("agy content", encoding="utf-8")

    resolve_client_agents(agents_dir, "agy")

    assert (agents_dir / "james.md").read_text(encoding="utf-8") == "agy content"
    assert not (agents_dir / "james.claude.md").exists()
    assert not (agents_dir / "james.agy.md").exists()


def test_resolve_client_agents_collision_raises(tmp_path):
    from build.agents import resolve_client_agents

    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    (agents_dir / "james.md").write_text("base", encoding="utf-8")
    (agents_dir / "james.claude.md").write_text("claude", encoding="utf-8")

    with pytest.raises(BuildError, match="both james.md and james.claude.md exist"):
        resolve_client_agents(agents_dir, "claude")


def test_resolve_client_agents_unknown_client_raises(tmp_path):
    from build.agents import resolve_client_agents

    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    with pytest.raises(BuildError, match="unknown client"):
        resolve_client_agents(agents_dir, "unknown")


def test_resolve_client_agents_merges_yaml_overlay_and_deletes_other(tmp_path):
    from build.agents import resolve_client_agents

    agents_dir = tmp_path / "agents"
    agents_dir.mkdir()
    (agents_dir / "ida.md").write_text(
        "---\nname: ida\ndescription: Shared Ida.\ncolor: cyan\ntools:\n  - Agent\n---\n\nShared body.\n",
        encoding="utf-8",
    )
    (agents_dir / "ida.agy.yaml").write_text(
        "tools:\n  - invoke_subagent\n  - read_file\n",
        encoding="utf-8",
    )
    (agents_dir / "ida.claude.yaml").write_text(
        "tools:\n  - Skill\n",
        encoding="utf-8",
    )

    resolve_client_agents(agents_dir, "agy")

    merged = (agents_dir / "ida.md").read_text(encoding="utf-8")
    fm = yaml.safe_load(merged.split("---\n", 2)[1])
    assert fm["name"] == "ida"
    assert fm["color"] == "cyan"
    assert fm["tools"] == ["invoke_subagent", "read_file"]
    assert "Shared body." in merged
    assert not (agents_dir / "ida.agy.yaml").exists()
    assert not (agents_dir / "ida.claude.yaml").exists()


def test_resolve_client_agents_yaml_overlay_errors(tmp_path):
    from build.agents import resolve_client_agents

    # Missing shared <name>.md
    missing_dir = tmp_path / "missing"
    missing_dir.mkdir()
    (missing_dir / "ida.agy.yaml").write_text("tools:\n  - read_file\n", encoding="utf-8")
    with pytest.raises(BuildError, match="requires shared ida.md"):
        resolve_client_agents(missing_dir, "agy")

    # Collision with per-client <name>.<client>.md
    collision_dir = tmp_path / "collision"
    collision_dir.mkdir()
    (collision_dir / "ida.agy.md").write_text(
        "---\nname: ida\ndescription: agy ida\n---\n\nbody\n", encoding="utf-8"
    )
    (collision_dir / "ida.agy.yaml").write_text("tools:\n  - read_file\n", encoding="utf-8")
    with pytest.raises(BuildError, match="cannot combine ida.agy.yaml"):
        resolve_client_agents(collision_dir, "agy")


def test_agent_tools_serialised_as_yaml_list(built):
    claude_raw = (built / "fixture-alpha-claude" / "agents" / "alpha-agent.md").read_text()
    agy_raw = (built / "fixture-alpha-agy" / "agents" / "alpha-agent.md").read_text()

    assert (
        "tools:\n- Read" in claude_raw
        or "tools:\n  - Read" in claude_raw
        or "\ntools:\n-" in claude_raw
    )
    assert (
        "tools:\n- read_file" in agy_raw
        or "tools:\n  - read_file" in agy_raw
        or "\ntools:\n-" in agy_raw
    )


def test_rules_and_skills_pass_directly_to_clients(built):
    src_rule = TESTDATA / "plugins" / "alpha" / "rules" / "always-on-rule.md"
    src_axiom = TESTDATA / "plugins" / "alpha" / "skills" / "axioms" / "reference-rule.md"

    for client in ("claude", "agy"):
        client_dir = built / f"fixture-alpha-{client}"
        assert not (client_dir / "axioms.jsonl").exists()

        shipped_rule = client_dir / "rules" / "always-on-rule.md"
        assert shipped_rule.is_file()
        assert shipped_rule.read_bytes() == src_rule.read_bytes()
        assert not (client_dir / "rules" / "reference-rule.md").exists()

        shipped_axiom = client_dir / "skills" / "axioms" / "reference-rule.md"
        assert shipped_axiom.is_file()
        assert shipped_axiom.read_bytes() == src_axiom.read_bytes()


# --- stage 5: packaging ------------------------------------------------------


def test_tarballs_contain_directory_prefix(built):
    for client in ("claude", "agy"):
        with tarfile.open(built / f"fixture-alpha-{client}.tar.gz") as tar:
            names = tar.getnames()
        prefix = f"fixture-alpha-{client}"
        assert all(n == prefix or n.startswith(f"{prefix}/") for n in names)
        if client == "claude":
            assert f"{prefix}/.claude-plugin/plugin.json" in names
        else:
            assert f"{prefix}/plugin.json" in names


def test_no_stage_directory_left_behind(built):
    assert not (built / ".stage").exists()


# --- marketplace manifests ----------------------------------------------------


def test_local_marketplace_named_aops(built):
    data = json.loads((built / ".claude-plugin" / "marketplace.json").read_text())
    assert data["name"] == "aops"
    assert {p["name"] for p in data["plugins"]} == {"fixture-alpha", "fixture-beta"}
    for p in data["plugins"]:
        assert p["source"] == f"./{p['name']}-claude"
        assert p["version"] == VERSION


def test_production_marketplace_named_from_toml(built):
    data = json.loads((built / "marketplace-production.json").read_text())
    assert data["name"] == "academicOps-fixtures"
    assert {p["name"] for p in data["plugins"]} == {"fixture-alpha", "fixture-beta"}


def test_cowork_dist(built):
    marketplace = json.loads((built / "cowork" / ".claude-plugin" / "marketplace.json").read_text())
    assert marketplace["name"] == "academicOps-cowork"
    assert {p["name"] for p in marketplace["plugins"]} == {"fixture-alpha", "fixture-beta"}
    assert (built / "cowork" / "fixture-alpha" / ".claude-plugin" / "plugin.json").is_file()

    zip_path = built / "cowork" / f"fixture-alpha-v{VERSION}.zip"
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
    assert "fixture-alpha/.claude-plugin/plugin.json" in names


def test_cowork_directory_copy_matches_claude_dist_when_url_unset(built, monkeypatch):
    """Built without PKB_MCP_URL (the `built` fixture), dist/cowork/<name> is
    byte-identical to the claude dist: nothing to bake, so nothing rewritten."""
    claude_mcp = (built / "fixture-alpha-claude" / ".mcp.json").read_bytes()
    cowork_mcp = (built / "cowork" / "fixture-alpha" / ".mcp.json").read_bytes()
    assert claude_mcp == cowork_mcp


# --- hard-error paths ---------------------------------------------------------


def test_unknown_client_is_hard_error(tmp_path):
    with pytest.raises(BuildError, match="unknown client"):
        build_all(
            TESTDATA,
            tmp_path / "dist",
            marketplace_path=MARKETPLACE,
            clients=("bogus",),
            version=VERSION,
        )


def test_requested_plugin_not_declared_is_hard_error():
    decl = load_marketplace_toml(MARKETPLACE)
    with pytest.raises(BuildError, match="not declared"):
        discover_plugins(TESTDATA, decl, ["not-a-real-plugin"])


def test_plugin_missing_source_dir_is_hard_error():
    decl = load_marketplace_toml(MARKETPLACE)
    decl["plugins"].append(
        {
            "directory": "ghost",
            "name": "fixture-ghost",
            "description": "x",
            "category": "productivity",
        }
    )
    with pytest.raises(BuildError, match="plugin source missing"):
        discover_plugins(TESTDATA, decl, ["ghost"])


def test_scoped_tool_translation_and_warning(capsys, tmp_path):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "scoped-tool-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "scoped.md").write_text(
        "---\nname: scoped\ndescription: Scoped agent\ntools:\n  - Bash(agy *)\n---\n\nBody",
        encoding="utf-8",
    )

    ctx_claude = BuildContext(
        plugin=Plugin(
            directory="scoped-tool-plugin",
            marketplace_name="scoped-tool",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "scoped-tool"}},
    )
    adapt_claude(plugin_dir, ctx_claude)
    claude_res = yaml.safe_load((agents_dir / "scoped.md").read_text().split("---")[1])
    assert claude_res["tools"] == ["Bash(agy *)"]

    ctx_agy = BuildContext(
        plugin=Plugin(
            directory="scoped-tool-plugin",
            marketplace_name="scoped-tool",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "scoped-tool"}},
    )
    adapt_agy(plugin_dir, ctx_agy)
    captured = capsys.readouterr()
    assert (
        "warning: scoped-tool/scoped: 'Bash(agy *)' scope dropped for agy; run_command is unrestricted"
        in captured.out
        or captured.err
    )
    agy_res = yaml.safe_load((agents_dir / "scoped.md").read_text().split("---")[1])
    assert agy_res["tools"] == ["run_command"]


def test_disallowed_tools_subtraction(tmp_path):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin
    from build.tools import load_tool_config

    accepted_tools, _ = load_tool_config()

    # Case 1: explicit tools + disallowedTools
    plugin_dir1 = tmp_path / "disallowed-explicit"
    agents_dir1 = plugin_dir1 / "agents"
    agents_dir1.mkdir(parents=True)
    (agents_dir1 / "agent1.md").write_text(
        "---\nname: agent1\ndescription: Explicit tools\ntools:\n  - Read\n  - Write\ndisallowedTools: Write\n---\n\nBody",
        encoding="utf-8",
    )
    ctx1 = BuildContext(
        plugin=Plugin(
            directory="disallowed-explicit",
            marketplace_name="disallowed-explicit",
            description="desc",
            category="productivity",
            source_dir=plugin_dir1,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "disallowed-explicit"}},
    )
    adapt_agy(plugin_dir1, ctx1)
    res1 = yaml.safe_load((agents_dir1 / "agent1.md").read_text().split("---")[1])
    assert res1["tools"] == ["read_file"]
    assert "disallowedTools" not in res1

    # Case 2: no tools key + disallowedTools (subtraction from accepted_tools)
    plugin_dir2 = tmp_path / "disallowed-implicit"
    agents_dir2 = plugin_dir2 / "agents"
    agents_dir2.mkdir(parents=True)
    (agents_dir2 / "agent2.md").write_text(
        "---\nname: agent2\ndescription: Implicit tools\ndisallowedTools: Write, Edit\n---\n\nBody",
        encoding="utf-8",
    )
    ctx2 = BuildContext(
        plugin=Plugin(
            directory="disallowed-implicit",
            marketplace_name="disallowed-implicit",
            description="desc",
            category="productivity",
            source_dir=plugin_dir2,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "disallowed-implicit"}},
    )
    adapt_agy(plugin_dir2, ctx2)
    res2 = yaml.safe_load((agents_dir2 / "agent2.md").read_text().split("---")[1])
    expected_tools = [t for t in accepted_tools if t not in ("write_file", "edit_file")]
    assert res2["tools"] == expected_tools
    assert len(res2["tools"]) == len(expected_tools)
    assert "disallowedTools" not in res2

    # Case 3: claude retains disallowedTools unchanged
    plugin_dir3 = tmp_path / "disallowed-claude"
    agents_dir3 = plugin_dir3 / "agents"
    agents_dir3.mkdir(parents=True)
    (agents_dir3 / "agent3.md").write_text(
        "---\nname: agent3\ndescription: Implicit tools\ndisallowedTools: Write, Edit\n---\n\nBody",
        encoding="utf-8",
    )
    ctx3_claude = BuildContext(
        plugin=Plugin(
            directory="disallowed-claude",
            marketplace_name="disallowed-claude",
            description="desc",
            category="productivity",
            source_dir=plugin_dir3,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "disallowed-claude"}},
    )
    adapt_claude(plugin_dir3, ctx3_claude)
    res3_claude = yaml.safe_load((agents_dir3 / "agent3.md").read_text().split("---")[1])
    assert res3_claude["disallowedTools"] == "Write, Edit"

    # Case 4: explicit scoped tool + native agy disallowedTools (e.g. Bash(...) + disallowedTools: run_command)
    plugin_dir4 = tmp_path / "disallowed-native-agy"
    agents_dir4 = plugin_dir4 / "agents"
    agents_dir4.mkdir(parents=True)
    (agents_dir4 / "agent4.md").write_text(
        "---\nname: agent4\ndescription: Scoped bash with disallowed run_command\ntools:\n  - Bash(gh pr view:*)\n  - WebSearch\ndisallowedTools: run_command\n---\n\nBody",
        encoding="utf-8",
    )
    ctx4 = BuildContext(
        plugin=Plugin(
            directory="disallowed-native-agy",
            marketplace_name="disallowed-native-agy",
            description="desc",
            category="productivity",
            source_dir=plugin_dir4,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "disallowed-native-agy"}},
    )
    adapt_agy(plugin_dir4, ctx4)
    res4 = yaml.safe_load((agents_dir4 / "agent4.md").read_text().split("---")[1])
    assert res4["tools"] == ["search_web"]
    assert "run_command" not in res4["tools"]


def test_mcpservers_dropped_for_agy_kept_for_claude(tmp_path):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    plugin_dir = tmp_path / "mcp-agent-plugin"
    agents_dir = plugin_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "mcpagent.md").write_text(
        "---\nname: mcpagent\ndescription: MCP agent\nmcpServers:\n  - services\n  - pkb\n---\n\nBody",
        encoding="utf-8",
    )

    ctx_claude = BuildContext(
        plugin=Plugin(
            directory="mcp-agent-plugin",
            marketplace_name="mcp-agent",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "mcp-agent"}},
    )
    adapt_claude(plugin_dir, ctx_claude)
    res_claude = yaml.safe_load((agents_dir / "mcpagent.md").read_text().split("---")[1])
    assert res_claude["mcpServers"] == ["services", "pkb"]

    ctx_agy = BuildContext(
        plugin=Plugin(
            directory="mcp-agent-plugin",
            marketplace_name="mcp-agent",
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client="agy",
        version=VERSION,
        manifests={"plugin": {"name": "mcp-agent"}},
    )
    adapt_agy(plugin_dir, ctx_agy)
    res_agy = yaml.safe_load((agents_dir / "mcpagent.md").read_text().split("---")[1])
    assert "mcpServers" not in res_agy
    assert "hidden" not in res_agy
    assert "includeSections" not in res_agy

    (agents_dir / "mcpagent.md").write_text(
        "---\nname: mcpagent\ndescription: MCP agent\nmcpServers:\n  - name: browser\n    command: npx\n---\n\nBody",
        encoding="utf-8",
    )
    adapt_agy(plugin_dir, ctx_agy)
    res_agy = yaml.safe_load((agents_dir / "mcpagent.md").read_text().split("---")[1])
    assert res_agy["mcpServers"] == [{"name": "browser", "command": "npx"}]


@pytest.mark.integration
def test_openclaw_dist_built_and_packaged(tmp_path):
    dist_root = tmp_path / "dist"
    build_all(
        PROJECT_ROOT,
        dist_root,
        marketplace_path=REAL_MARKETPLACE,
        plugins=["crew"],
        clients=("claude", "agy", "openclaw"),
        version=VERSION,
    )

    openclaw_root = dist_root / "openclaw"
    assert openclaw_root.is_dir()

    # Verify directory marketplace manifest
    manifest_path = openclaw_root / ".claude-plugin" / "marketplace.json"
    assert manifest_path.is_file()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert data["name"] == "academicOps-openclaw"
    assert {p["name"] for p in data["plugins"]} == {"crew"}
    for p in data["plugins"]:
        assert p["source"] == f"./{p['name']}"
        assert p["version"] == VERSION

    # Verify per-plugin directories and zip packages
    for name in ("crew",):
        plugin_dir = openclaw_root / name
        assert plugin_dir.is_dir()
        assert (plugin_dir / ".claude-plugin" / "plugin.json").is_file()

        zip_path = openclaw_root / f"{name}-v{VERSION}.zip"
        assert zip_path.is_file()
        with zipfile.ZipFile(zip_path) as zf:
            names = zf.namelist()
        assert f"{name}/.claude-plugin/plugin.json" in names

    # Verify openclaw dist directory
    assert (dist_root / "crew-openclaw" / ".claude-plugin" / "plugin.json").is_file()
    assert (dist_root / "crew-openclaw.tar.gz").is_file()


def test_openclaw_does_not_bake_urls(tmp_path):
    dist_root = tmp_path / "dist"
    build_all(
        TESTDATA,
        dist_root,
        marketplace_path=MARKETPLACE,
        plugins=["alpha"],
        clients=("claude", "openclaw"),
        version=VERSION,
    )

    claude_mcp = (dist_root / "fixture-alpha-claude" / ".mcp.json").read_bytes()
    openclaw_mcp = (dist_root / "openclaw" / "fixture-alpha" / ".mcp.json").read_bytes()
    assert claude_mcp == openclaw_mcp


@pytest.mark.integration
def test_agy_plugins_dir_prevents_bulk_install_overwrite(tmp_path):
    """`agy plugin install <dir>` checks `<dir>/plugins/` before bulk-scanning
    `<dir>` itself. Without `dist/plugins/<name>`, bulk-scanning the bare root
    iterates `<name>-agy`, `<name>-claude`, and `<name>-openclaw` alphabetically
    and overwrites `<name>-agy` with `<name>-openclaw` (via `claudeHandler`)."""
    import os
    import shutil
    import subprocess

    dist_root = tmp_path / "dist"
    build_all(
        TESTDATA,
        dist_root,
        marketplace_path=MARKETPLACE,
        clients=("claude", "agy", "openclaw"),
        version=VERSION,
    )

    agy_plugins_root = dist_root / "plugins"
    assert agy_plugins_root.is_dir()
    assert {p.name for p in agy_plugins_root.iterdir() if p.is_dir()} == {
        "fixture-alpha",
        "fixture-beta",
    }

    alpha_agy = agy_plugins_root / "fixture-alpha"
    assert (alpha_agy / "plugin.json").is_file()
    assert (alpha_agy / "hooks.json").is_file()
    assert (alpha_agy / "mcp_config.json").is_file()
    assert not (alpha_agy / ".claude-plugin").exists()
    assert not (alpha_agy / ".mcp.json").exists()

    if shutil.which("agy"):
        fake_home = tmp_path / "home"
        fake_home.mkdir()
        env = {**os.environ, "HOME": str(fake_home)}
        res = subprocess.run(
            ["agy", "plugin", "install", str(dist_root)],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        assert res.returncode == 0, f"agy plugin install failed:\n{res.stdout}\n{res.stderr}"
        import_manifest = json.loads(
            (fake_home / ".gemini" / "config" / "import_manifest.json").read_text(encoding="utf-8")
        )
        assert {entry["name"]: entry["source"] for entry in import_manifest["imports"]} == {
            "fixture-alpha": "antigravity",
            "fixture-beta": "antigravity",
        }
        installed_alpha = fake_home / ".gemini" / "config" / "plugins" / "fixture-alpha"
        assert (installed_alpha / "plugin.json").is_file()
        assert (installed_alpha / "hooks.json").is_file()
        assert (installed_alpha / "mcp_config.json").is_file()
        assert not (installed_alpha / ".claude-plugin").exists()
        assert not (installed_alpha / ".mcp.json").exists()


# --- per-plugin clients -------------------------------------------------------


def test_every_client_has_an_adapter():
    assert set(CLIENT_ADAPTERS) == set(CLIENTS)


def _fixture_marketplace(tmp_path: Path, beta_clients: str) -> Path:
    text = MARKETPLACE.read_text(encoding="utf-8").replace(
        'name = "fixture-beta"', f'name = "fixture-beta"\nclients = {beta_clients}'
    )
    path = tmp_path / "marketplace.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_plugin_builds_only_for_its_listed_clients(tmp_path):
    """A plugin that lists its clients is skipped for the others, and a dist
    left from an earlier build for a dropped client is deleted: it would
    otherwise still be published and installed."""
    marketplace = _fixture_marketplace(tmp_path, '["claude"]')
    dist_root = tmp_path / "dist"
    stale = dist_root / "fixture-beta-agy"
    stale.mkdir(parents=True)

    built = build_all(TESTDATA, dist_root, marketplace_path=marketplace, version=VERSION)

    assert [d.name for d in built["fixture-beta"]] == ["fixture-beta-claude"]
    assert not stale.exists()
    assert (dist_root / "fixture-alpha-agy").is_dir()


def test_unknown_client_in_marketplace_is_a_hard_error(tmp_path):
    with pytest.raises(BuildError, match="clients"):
        load_marketplace_toml(_fixture_marketplace(tmp_path, '["claude", "codex"]'))


def test_empty_client_list_in_marketplace_is_a_hard_error(tmp_path):
    with pytest.raises(BuildError, match="clients"):
        load_marketplace_toml(_fixture_marketplace(tmp_path, "[]"))


def test_ida_auto_mode_manifest_emitted_for_claude_only(tmp_path):
    """Curated Claude Code autoMode rules compile from rules/{environment,allow,soft_deny,hard_deny}
    plus manifest/auto-mode.json into crew-claude/auto-mode.json and are not emitted to agy."""
    dist_root = tmp_path / "dist"
    build_all(
        PROJECT_ROOT,
        dist_root,
        marketplace_path=REAL_MARKETPLACE,
        clients=("claude", "agy"),
        plugins=["crew"],
        version=VERSION,
    )
    claude_auto_mode = dist_root / "crew-claude" / "auto-mode.json"
    assert claude_auto_mode.is_file()
    data = json.loads(claude_auto_mode.read_text(encoding="utf-8"))["autoMode"]
    # A settings fragment usable as a managed-settings.d drop-in: every
    # section keeps Claude Code's built-in rules via "$defaults".
    for section in ("environment", "allow", "soft_deny", "hard_deny"):
        assert data[section][0] == "$defaults"
        assert len(data[section]) > 1
    assert not any(entry.startswith("No SSH") for entry in data["hard_deny"])
    assert any(entry.startswith("No Outbound Email Sending") for entry in data["hard_deny"])
    # Compiled rule bodies have frontmatter stripped.
    assert any("## Don't Make Shit Up" in entry for entry in data["environment"])
    assert all("trigger: always_on" not in entry for entries in data.values() for entry in entries)
    assert not (dist_root / "crew-agy" / "auto-mode.json").exists()

    # Both clients ship flattened rules/ with no nested bucket directories.
    source_rules = {p.name for p in (PROJECT_ROOT / "plugins" / "crew" / "rules").rglob("*.md")}
    for client in ("claude", "agy"):
        rules_dir = dist_root / f"crew-{client}" / "rules"
        assert not any(p.is_dir() for p in rules_dir.iterdir())
        assert {p.name for p in rules_dir.glob("*.md")} == source_rules


def test_flatten_rules_raises_on_duplicate_basename(tmp_path):
    from build.tree import flatten_rules

    rules_dir = tmp_path / "rules"
    (rules_dir / "environment").mkdir(parents=True)
    (rules_dir / "soft_deny").mkdir(parents=True)
    (rules_dir / "environment" / "dup.md").write_text("env", encoding="utf-8")
    (rules_dir / "soft_deny" / "dup.md").write_text("deny", encoding="utf-8")

    with pytest.raises(BuildError, match="duplicate rule filename"):
        flatten_rules(rules_dir, "crew")


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("no frontmatter\n", "has no YAML frontmatter"),
        ("---\ntrigger: always_on\n---\nbody\n", "non-empty description"),
        ("---\ndescription: d\ntrigger: manual\n---\nbody\n", "trigger: always_on"),
        ("---\ndescription: [unclosed\n---\nbody\n", "invalid YAML frontmatter"),
    ],
)
def test_flatten_rules_fails_build_on_bad_rule_frontmatter(tmp_path, text, error):
    """axioms-ownership.md: rule frontmatter is validated strictly at build time."""
    from build.tree import flatten_rules

    rules_dir = tmp_path / "rules"
    (rules_dir / "environment").mkdir(parents=True)
    (rules_dir / "environment" / "r.md").write_text(text, encoding="utf-8")

    with pytest.raises(BuildError, match=error):
        flatten_rules(rules_dir, "crew")


def test_flatten_rules_accepts_valid_rule_frontmatter(tmp_path):
    from build.tree import flatten_rules

    rules_dir = tmp_path / "rules"
    (rules_dir / "environment").mkdir(parents=True)
    (rules_dir / "environment" / "r.md").write_text(
        "---\ndescription: d\ntrigger: always_on\n---\nbody\n", encoding="utf-8"
    )
    flatten_rules(rules_dir, "crew")
    assert (rules_dir / "r.md").is_file()


def test_compile_auto_mode_skips_none_bucket(tmp_path):
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    src_dir = tmp_path / "src"
    (src_dir / "rules" / "allow").mkdir(parents=True)
    (src_dir / "rules" / "none").mkdir(parents=True)
    (src_dir / "rules" / "allow" / "do-thing.md").write_text(
        "---\ndescription: Allow\ntrigger: always_on\n---\n\nAllow body.", encoding="utf-8"
    )
    (src_dir / "rules" / "none" / "note.md").write_text(
        "---\ndescription: None\ntrigger: always_on\n---\n\nNot compiled.", encoding="utf-8"
    )
    build_dir = tmp_path / "build"
    (build_dir / "rules" / "allow").mkdir(parents=True)
    (build_dir / "rules" / "none").mkdir(parents=True)
    # The staged build copy is the source verbatim (frontmatter included), as in a real build.
    for rel in ("allow/do-thing.md", "none/note.md"):
        (build_dir / "rules" / rel).write_text(
            (src_dir / "rules" / rel).read_text(encoding="utf-8"), encoding="utf-8"
        )

    ctx = BuildContext(
        plugin=Plugin(
            directory="test",
            marketplace_name="test",
            description="desc",
            category="productivity",
            source_dir=src_dir,
        ),
        client="claude",
        version=VERSION,
        manifests={"plugin": {"name": "test"}},
    )
    adapt_claude(build_dir, ctx)

    auto_mode = json.loads((build_dir / "auto-mode.json").read_text(encoding="utf-8"))["autoMode"]
    assert auto_mode == {"allow": ["$defaults", "Allow body."]}
    assert not any("Not compiled." in e for entries in auto_mode.values() for e in entries)
    assert {p.name for p in (build_dir / "rules").iterdir()} == {"do-thing.md", "note.md"}


def _expected_receiver_check_paragraph() -> str:
    from build.agents import strip_frontmatter

    body = strip_frontmatter(
        (PROJECT_ROOT / "plugins" / "crew" / "rules" / "none" / "do-one-thing.md").read_text(
            encoding="utf-8"
        )
    )
    return [p.strip() for p in body.split("\n\n") if p.strip()][-1]


def test_claude_and_agy_crew_agents_inject_receiver_check_and_drop_prose_axioms_from_auto_mode(
    tmp_path,
):
    """ADR 0011: crew-claude (and its verbatim Cowork copy) and customization-inheriting
    crew-agy agents (james, pauli; plus their verbatim dist/plugins/crew copy)
    receive the verbatim closing receiver-check paragraph from rules/none/do-one-thing.md
    prepended at the top of the agent body; agents declaring `receiver_check: custom`
    (bayard, with the build-only key stripped across claude, agy, and openclaw),
    headless-bare (inheritCustomizations: false), openclaw, and non-crew plugins do not;
    moved prose axioms leave auto-mode.json while remaining in rules/."""
    dist_root = tmp_path / "dist"
    build_all(
        PROJECT_ROOT,
        dist_root,
        marketplace_path=REAL_MARKETPLACE,
        clients=("claude", "agy", "openclaw"),
        plugins=["crew", "ida", "ida-telegram"],
        version=VERSION,
    )

    receiver_check = _expected_receiver_check_paragraph()

    for claude_agents_dir in (
        dist_root / "crew-claude" / "agents",
        dist_root / "cowork" / "crew" / "agents",
    ):
        claude_agents = sorted(claude_agents_dir.glob("*.md"))
        assert [p.name for p in claude_agents] == [
            "bayard.md",
            "james.md",
            "pauli.md",
            "worker.md",
        ]
        for agent_name in ("james.md", "pauli.md", "worker.md"):
            agent_path = claude_agents_dir / agent_name
            raw = agent_path.read_text(encoding="utf-8")
            built_body = raw.split("---", 2)[2].strip()
            assert built_body.startswith(f"{receiver_check}\n\n"), agent_path
            assert built_body.count(receiver_check) == 1, agent_path
            assert not built_body.endswith(receiver_check), agent_path
        bayard_path = claude_agents_dir / "bayard.md"
        bayard_raw = bayard_path.read_text(encoding="utf-8")
        bayard_fm = yaml.safe_load(bayard_raw.split("---", 2)[1])
        assert "receiver_check" not in bayard_fm, bayard_path
        assert receiver_check not in bayard_raw, bayard_path

    # Customization-inheriting crew-agy agents without receiver_check: custom
    # (and verbatim dist/plugins/crew copy) receive the verbatim receiver-check
    # paragraph directly after # Agent System Instructions; bayard (receiver_check: custom)
    # and headless-bare (inheritCustomizations: false) do not.
    for agy_agents_dir in (
        dist_root / "crew-agy" / "agents",
        dist_root / "plugins" / "crew" / "agents",
    ):
        agy_agents = sorted(agy_agents_dir.glob("*.md"))
        assert [p.name for p in agy_agents] == [
            "bayard.md",
            "headless-bare.md",
            "james.md",
            "pauli.md",
        ]
        for agent_name in ("james.md", "pauli.md"):
            agent_path = agy_agents_dir / agent_name
            built_body = agent_path.read_text(encoding="utf-8").split("---", 2)[2].strip()
            assert built_body.startswith(f"# Agent System Instructions\n\n{receiver_check}\n\n"), (
                agent_path
            )
            assert built_body.count(receiver_check) == 1, agent_path
            assert built_body.count("# Agent System Instructions") == 1, agent_path
            assert not built_body.endswith(receiver_check), agent_path
        bayard_path = agy_agents_dir / "bayard.md"
        bayard_raw = bayard_path.read_text(encoding="utf-8")
        bayard_fm = yaml.safe_load(bayard_raw.split("---", 2)[1])
        assert "receiver_check" not in bayard_fm, bayard_path
        assert receiver_check not in bayard_raw, bayard_path
        headless_bare = agy_agents_dir / "headless-bare.md"
        assert receiver_check not in headless_bare.read_text(encoding="utf-8"), headless_bare

    # openclaw (and verbatim dist/openclaw/crew) and non-crew plugins across all clients
    # must neither receive the injected paragraph nor leak build-only receiver_check keys.
    for openclaw_dir in (
        dist_root / "crew-openclaw" / "agents",
        dist_root / "openclaw" / "crew" / "agents",
    ):
        for agent_path in sorted(openclaw_dir.glob("*.md")):
            raw = agent_path.read_text(encoding="utf-8")
            fm = yaml.safe_load(raw.split("---", 2)[1])
            assert "receiver_check" not in fm, agent_path
            assert receiver_check not in raw, agent_path
    for other_agent in (
        dist_root / "ida-claude" / "agents" / "ida.md",
        dist_root / "ida-agy" / "agents" / "ida.md",
        dist_root / "plugins" / "ida" / "agents" / "ida.md",
        dist_root / "ida-telegram-claude" / "agents" / "telegram-ida.md",
    ):
        assert receiver_check not in other_agent.read_text(encoding="utf-8"), other_agent

    # Non-per-action prose axioms are excluded from auto-mode.json but stay flattened in rules/.
    auto_mode = json.loads(
        (dist_root / "crew-claude" / "auto-mode.json").read_text(encoding="utf-8")
    )["autoMode"]
    all_entries = [entry for entries in auto_mode.values() for entry in entries]
    for heading in (
        "## Do One Thing",
        "## Closure",
        "## Halt on Failure",
        "## Check Before Retrying Writes",
    ):
        assert not any(heading in entry for entry in all_entries), heading
    assert len(auto_mode["soft_deny"]) == 4  # "$defaults" + 3 remaining per-action rules
    for client in ("claude", "agy"):
        rule_names = {p.name for p in (dist_root / f"crew-{client}" / "rules").glob("*.md")}
        assert {
            "do-one-thing.md",
            "closure.md",
            "halt-on-failure.md",
            "check-before-retrying-writes.md",
        } <= rule_names
        assert "fail-fast.md" not in rule_names


@pytest.mark.parametrize("client", ["claude", "agy"])
@pytest.mark.parametrize(
    ("rule_content", "error_match"),
    [
        (None, "missing rules/none/do-one-thing.md"),
        (
            "---\ndescription: d\ntrigger: always_on\n---\n\n## Do One Thing\n\nBody only.\n",
            "missing its closing receiver-check paragraph",
        ),
    ],
)
def test_crew_build_fails_closed_when_receiver_check_missing(
    tmp_path, client, rule_content, error_match
):
    """ADR 0011: crew builds for Claude and agy fail closed if rules/none/do-one-thing.md
    or its closing receiver-check paragraph is missing; non-crew plugins do not."""
    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    adapt_fn = adapt_claude if client == "claude" else adapt_agy

    src_dir = tmp_path / "src"
    src_dir.mkdir()
    if rule_content is not None:
        rule_file = src_dir / "rules" / "none" / "do-one-thing.md"
        rule_file.parent.mkdir(parents=True)
        rule_file.write_text(rule_content, encoding="utf-8")

    build_dir = tmp_path / "build"
    (build_dir / "agents").mkdir(parents=True)
    (build_dir / "agents" / "pauli.md").write_text(
        "---\nname: pauli\ndescription: Keeper.\n---\n\nBody.\n", encoding="utf-8"
    )

    crew_ctx = BuildContext(
        plugin=Plugin(
            directory="crew",
            marketplace_name="crew",
            description="desc",
            category="productivity",
            source_dir=src_dir,
        ),
        client=client,
        version=VERSION,
        manifests={"plugin": {"name": "crew"}},
    )
    with pytest.raises(BuildError, match=error_match):
        adapt_fn(build_dir, crew_ctx)

    ida_ctx = BuildContext(
        plugin=Plugin(
            directory="ida",
            marketplace_name="ida",
            description="desc",
            category="productivity",
            source_dir=tmp_path / "ida_src",
        ),
        client=client,
        version=VERSION,
        manifests={"plugin": {"name": "ida"}},
    )
    adapt_fn(build_dir, ida_ctx)
    assert (build_dir / "agents" / "pauli.md").is_file()


def test_agy_adapt_agents_prepends_after_existing_heading_and_allows_none_ctx(tmp_path):
    """ADR 0011: agy _adapt_agents places prepend_body directly after # Agent System
    Instructions whether or not the source body already includes that heading, skips
    agents with inheritCustomizations: false, and remains safe when called with ctx=None."""
    from build.clients.agy import _adapt_agents

    build_dir = tmp_path / "build"
    agents_dir = build_dir / "agents"
    agents_dir.mkdir(parents=True)
    (agents_dir / "with-heading.md").write_text(
        "---\nname: with-heading\ndescription: Has heading.\n---\n\n"
        "# Agent System Instructions\n\nExisting body.\n",
        encoding="utf-8",
    )
    (agents_dir / "bare.md").write_text(
        "---\nname: bare\ndescription: Opts out.\ninheritCustomizations: false\n---\n\n"
        "# Agent System Instructions\n\nBare body.\n",
        encoding="utf-8",
    )

    prepend = "**Check every incoming brief before acting**: test check."
    _adapt_agents(build_dir, prepend_body=prepend)

    with_heading_body = (
        (agents_dir / "with-heading.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
    )
    assert with_heading_body == f"# Agent System Instructions\n\n{prepend}\n\nExisting body."

    bare_body = (agents_dir / "bare.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
    assert bare_body == "# Agent System Instructions\n\nBare body."
    assert prepend not in bare_body

    # Direct call with ctx=None and no prepend_body preserves existing behavior.
    plain_dir = tmp_path / "plain"
    (plain_dir / "agents").mkdir(parents=True)
    (plain_dir / "agents" / "plain.md").write_text(
        "---\nname: plain\ndescription: Plain.\n---\n\nPlain body.\n", encoding="utf-8"
    )
    _adapt_agents(plain_dir)
    plain_body = (
        (plain_dir / "agents" / "plain.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
    )
    assert plain_body == "# Agent System Instructions\n\nPlain body."


@pytest.mark.parametrize("client", ["claude", "agy", "openclaw"])
@pytest.mark.parametrize("bad_value", ["none", True, ""])
def test_receiver_check_invalid_value_fails_closed(tmp_path, client, bad_value):
    """ADR 0011: any unrecognized `receiver_check` frontmatter value fails closed with
    BuildError across Claude, agy, and OpenClaw adapters instead of silently opting out
    or leaking an unknown key."""
    from build.clients.agy import _adapt_agents as adapt_agy_agents
    from build.clients.claude import _adapt_agents as adapt_claude_agents
    from build.clients.openclaw import _adapt_agents as adapt_openclaw_agents

    build_dir = tmp_path / "build"
    (build_dir / "agents").mkdir(parents=True)
    fm_yaml = yaml.safe_dump(
        {"name": "sample", "description": "Sample agent.", "receiver_check": bad_value},
        sort_keys=False,
    )
    (build_dir / "agents" / "sample.md").write_text(
        f"---\n{fm_yaml}---\n\nBody.\n", encoding="utf-8"
    )

    with pytest.raises(BuildError, match="receiver_check"):
        if client == "claude":
            adapt_claude_agents(build_dir, prepend_body="**Check**: test.")
        elif client == "agy":
            adapt_agy_agents(build_dir, prepend_body="**Check**: test.")
        else:
            adapt_openclaw_agents(build_dir)


def _make_sample_skill_repo(tmp_path: Path, skill_dir: str, frontmatter: str) -> tuple[Path, Path]:
    """Create a minimal plugin repo with one SKILL.md and return (project_root, marketplace)."""
    root = tmp_path / "repo"
    marketplace = root / "marketplace.toml"
    plugin_manifest = root / "plugins" / "sample" / "manifest" / "plugin.json"
    skill_md = root / "plugins" / "sample" / "skills" / skill_dir / "SKILL.md"
    plugin_manifest.parent.mkdir(parents=True, exist_ok=True)
    skill_md.parent.mkdir(parents=True, exist_ok=True)
    marketplace.write_text(
        'name = "sample-mkt"\n'
        'description = "Sample marketplace"\n'
        '\n[owner]\nname = "Test"\nemail = "test@example.invalid"\n'
        "\n[[plugins]]\n"
        'directory = "sample"\n'
        'name = "sample"\n'
        'description = "Sample plugin"\n'
        'category = "productivity"\n',
        encoding="utf-8",
    )
    plugin_manifest.write_text(
        json.dumps(
            {
                "manifestVersion": "1.0",
                "name": "sample",
                "clients": {"__base__": {}, "claude": {}, "agy": {}},
            }
        ),
        encoding="utf-8",
    )
    skill_md.write_text(f"---\n{frontmatter}\n---\n\n# Sample\n", encoding="utf-8")
    return root, marketplace


def test_skill_frontmatter_rejects_nonstandard_type_field(tmp_path):
    root, marketplace = _make_sample_skill_repo(
        tmp_path,
        "q",
        "name: q\ntype: command\ndescription: Sample intake skill.",
    )
    with pytest.raises(BuildError, match="type"):
        build_all(
            root,
            tmp_path / "dist",
            marketplace_path=marketplace,
            clients=("claude",),
            version=VERSION,
        )


def test_skill_frontmatter_rejects_name_mismatch_and_missing_description(tmp_path):
    root_mismatch, mkt_mismatch = _make_sample_skill_repo(
        tmp_path / "mismatch",
        "dir-name",
        "name: other-name\ndescription: Sample skill.",
    )
    with pytest.raises(BuildError, match="does not match directory name"):
        build_all(
            root_mismatch,
            tmp_path / "mismatch" / "dist",
            marketplace_path=mkt_mismatch,
            clients=("claude",),
            version=VERSION,
        )

    root_nodesc, mkt_nodesc = _make_sample_skill_repo(
        tmp_path / "nodesc",
        "no-desc",
        "name: no-desc",
    )
    with pytest.raises(BuildError, match="description"):
        build_all(
            root_nodesc,
            tmp_path / "nodesc" / "dist",
            marketplace_path=mkt_nodesc,
            clients=("claude",),
            version=VERSION,
        )


def test_skill_frontmatter_accepts_valid_standard_and_claude_fields(tmp_path):
    import subprocess

    root, marketplace = _make_sample_skill_repo(
        tmp_path,
        "sample-skill",
        "\n".join(
            [
                "name: sample-skill",
                "description: Sample skill with valid standard and Claude Code fields.",
                "allowed-tools: [Read, mcp__pkb__*]",
                'argument-hint: "[target]"',
                "disable-model-invocation: true",
                "user-invocable: true",
            ]
        ),
    )
    subprocess.run(["git", "init", str(root)], check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "--allow-empty",
            "-m",
            "init",
        ],
        check=True,
        capture_output=True,
    )
    dist_root = tmp_path / "dist"
    build_all(
        root,
        dist_root,
        marketplace_path=marketplace,
        clients=("claude", "agy"),
        version=VERSION,
    )
    assert (dist_root / "sample-claude" / "skills" / "sample-skill" / "SKILL.md").is_file()
    assert (dist_root / "sample-agy" / "skills" / "sample-skill" / "SKILL.md").is_file()


def test_mcp_tools_dropped_on_agy_with_warning(tmp_path, capsys):
    import yaml

    from build.clients.agy import adapt as adapt_agy
    from build.clients.claude import adapt as adapt_claude
    from build.context import BuildContext, Plugin

    source_text = (
        "---\n"
        "name: mcp-scoped\n"
        "description: Scoped MCP agent\n"
        "tools:\n"
        "  - Read\n"
        "  - mcp__pkb__pkb_search\n"
        "disallowedTools:\n"
        "  - mcp__pkb__pkb_delete\n"
        "---\n\nBody"
    )

    agy_dir = tmp_path / "mcp-agy"
    (agy_dir / "agents").mkdir(parents=True)
    (agy_dir / "agents" / "mcp-scoped.md").write_text(source_text, encoding="utf-8")
    adapt_agy(
        agy_dir,
        BuildContext(
            plugin=Plugin(
                directory="mcp-plug",
                marketplace_name="mcp-plug",
                description="desc",
                category="productivity",
                source_dir=agy_dir,
            ),
            client="agy",
            version=VERSION,
            manifests={"plugin": {"name": "mcp-plug"}},
        ),
    )
    captured = capsys.readouterr().out
    assert "scoping dropped because MCP tools attach unfiltered on agy" in captured
    assert "mcp__pkb__pkb_search" in captured
    assert "mcp__pkb__pkb_delete" in captured
    agy_fm = yaml.safe_load((agy_dir / "agents" / "mcp-scoped.md").read_text().split("---")[1])
    assert agy_fm["tools"] == ["read_file"]

    claude_dir = tmp_path / "mcp-claude"
    (claude_dir / "agents").mkdir(parents=True)
    (claude_dir / "agents" / "mcp-scoped.md").write_text(source_text, encoding="utf-8")
    adapt_claude(
        claude_dir,
        BuildContext(
            plugin=Plugin(
                directory="mcp-plug",
                marketplace_name="mcp-plug",
                description="desc",
                category="productivity",
                source_dir=claude_dir,
            ),
            client="claude",
            version=VERSION,
            manifests={"plugin": {"name": "mcp-plug"}},
        ),
    )
    claude_fm = yaml.safe_load(
        (claude_dir / "agents" / "mcp-scoped.md").read_text().split("---")[1]
    )
    assert claude_fm["tools"] == ["Read", "mcp__pkb__pkb_search"]


def test_ida_builds_for_agy_and_crew_omits_ida(built_real):
    ida_agy = built_real / "ida-agy"
    assert (ida_agy / "plugin.json").is_file()
    assert (ida_agy / "skills" / "rewrite" / "SKILL.md").is_file()
    ida_agy_nope = (ida_agy / "skills" / "nope" / "SKILL.md").read_text(encoding="utf-8")
    plugins_ida_nope = (built_real / "plugins" / "ida" / "skills" / "nope" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    for nope_text in (ida_agy_nope, plugins_ida_nope):
        assert "ida:rewrite" not in nope_text
        assert "`rewrite`" in nope_text
    assert not (ida_agy / "agents" / "ida.agy.yaml").exists()

    ida_agy_raw = (ida_agy / "agents" / "ida.md").read_text(encoding="utf-8")
    ida_agy_fm = yaml.safe_load(ida_agy_raw.split("---")[1])
    assert ida_agy_fm["tools"] == [
        "ask_question",
        "invoke_subagent",
        "manage_subagents",
        "manage_task",
        "schedule",
        "send_message",
        "update_steps",
        "read_file",
    ]
    assert not any(t.startswith("mcp_") for t in ida_agy_fm["tools"])

    ida_agy_body = ida_agy_raw.split("---", 2)[2]
    for prefixed in ("ida:ida", "ida:rewrite", "crew:pauli", "crew:james", "crew:bayard"):
        assert prefixed not in ida_agy_body
    for bare in ("`ida`", "`rewrite`", "`pauli`", "`james`", "`bayard`"):
        assert bare in ida_agy_body

    ida_claude = built_real / "ida-claude"
    ida_claude_nope = (ida_claude / "skills" / "nope" / "SKILL.md").read_text(encoding="utf-8")
    cowork_ida_nope = (built_real / "cowork" / "ida" / "skills" / "nope" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "`ida:rewrite`" in ida_claude_nope
    assert "`ida:rewrite`" in cowork_ida_nope
    assert not (ida_claude / "agents" / "ida.agy.yaml").exists()
    ida_claude_raw = (ida_claude / "agents" / "ida.md").read_text(encoding="utf-8")
    ida_claude_fm = yaml.safe_load(ida_claude_raw.split("---")[1])
    assert "mcp__pkb__hearsay_verify_claims" in ida_claude_fm["tools"]
    assert "Skill" in ida_claude_fm["tools"]
    expected_agent_tool = (
        "Agent(ida:ida, crew:pauli, crew:james, crew:bayard, crew:worker, "
        "ida-telegram:telegram-ida)"
    )
    assert expected_agent_tool in ida_claude_fm["tools"]
    assert "Agent" not in ida_claude_fm["tools"]
    assert "ScheduleWakeup" not in ida_claude_fm["tools"]
    assert {"CronCreate", "CronList", "CronDelete"} <= set(ida_claude_fm["tools"])

    ida_cowork_fm = yaml.safe_load(
        (built_real / "cowork" / "ida" / "agents" / "ida.md")
        .read_text(encoding="utf-8")
        .split("---")[1]
    )
    assert "ScheduleWakeup" not in ida_cowork_fm["tools"]
    assert {"CronCreate", "CronList", "CronDelete"} <= set(ida_cowork_fm["tools"])

    ida_openclaw = built_real / "ida-openclaw"
    assert (ida_openclaw / "skills" / "nope" / "SKILL.md").is_file()
    assert (built_real / "openclaw" / "ida" / "skills" / "nope" / "SKILL.md").is_file()
    ida_openclaw_raw = (ida_openclaw / "agents" / "ida.md").read_text(encoding="utf-8")
    ida_openclaw_fm = yaml.safe_load(ida_openclaw_raw.split("---")[1])
    assert expected_agent_tool in ida_openclaw_fm["tools"]
    assert "Agent" not in ida_openclaw_fm["tools"]
    assert "ScheduleWakeup" not in ida_openclaw_fm["tools"]
    assert {"CronCreate", "CronList", "CronDelete"} <= set(ida_openclaw_fm["tools"])
    ida_openclaw_pkg_fm = yaml.safe_load(
        (built_real / "openclaw" / "ida" / "agents" / "ida.md")
        .read_text(encoding="utf-8")
        .split("---")[1]
    )
    assert "ScheduleWakeup" not in ida_openclaw_pkg_fm["tools"]
    for prefixed in ("ida:ida", "ida:rewrite", "crew:pauli", "crew:james", "crew:bayard"):
        assert prefixed in ida_claude_raw

    assert not (built_real / "crew-agy" / "agents" / "ida.md").exists()
    assert not (built_real / "crew-claude" / "agents" / "ida.md").exists()


def test_headless_bare_and_worker_build_translation_adr0018(built_real):
    """ADR 0018 build-translation regression check on dist/ artifacts: confirms
    non-shell headless-bare tools and symmetric loopback chrome-devtools args
    survive agy adaptation (both dist/crew-agy and dist/plugins/crew) and
    worker.md carries the updated non-shell --settings across Claude and Cowork."""
    for headless_path in (
        built_real / "crew-agy" / "agents" / "headless-bare.md",
        built_real / "plugins" / "crew" / "agents" / "headless-bare.md",
    ):
        raw = headless_path.read_text(encoding="utf-8")
        fm = yaml.safe_load(raw.split("---")[1])
        assert fm["tools"] == ["read_file", "write_file", "edit_file", "search_web"], headless_path
        assert "run_command" not in fm["tools"], headless_path
        assert "commandExecutionPolicy" not in fm, headless_path
        chrome_args = fm["mcpServers"][0]["args"]
        for pattern in (
            "--blocked-url-pattern=*://localhost:*/*",
            "--blocked-url-pattern=*://127.0.0.1:*/*",
            "--blocked-url-pattern=*://[::1]:*/*",
        ):
            assert pattern in chrome_args, (headless_path, pattern)

    for worker_path in (
        built_real / "crew-claude" / "agents" / "worker.md",
        built_real / "cowork" / "crew" / "agents" / "worker.md",
    ):
        raw = worker_path.read_text(encoding="utf-8")
        assert '"command(*)"' not in raw, worker_path
        assert '"enableTerminalSandbox"' not in raw, worker_path
        for deny in (
            '"read_url(localhost)"',
            '"read_url(127.0.0.1)"',
            '"read_url([::1])"',
            '"execute_url(localhost)"',
            '"execute_url(127.0.0.1)"',
            '"execute_url([::1])"',
        ):
            assert deny in raw, (worker_path, deny)
