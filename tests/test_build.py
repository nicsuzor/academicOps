"""Silent/irreversible build invariants not caught by client plugin validators."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from build.build import build_all
from build.clients.agy import adapt as adapt_agy
from build.clients.claude import adapt as adapt_claude
from build.context import BuildContext, Plugin
from build.tools import load_tool_config

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTDATA = PROJECT_ROOT / "build" / "testdata"
MARKETPLACE = TESTDATA / "marketplace.toml"
VERSION = "0.0.0.dev0"


def _ctx(plugin_dir: Path, client: str, manifests: dict) -> BuildContext:
    return BuildContext(
        plugin=Plugin(
            directory=plugin_dir.name,
            marketplace_name=plugin_dir.name,
            description="desc",
            category="productivity",
            source_dir=plugin_dir,
        ),
        client=client,
        version=VERSION,
        manifests=manifests,
    )


def test_disallowed_tools_subtraction(tmp_path: Path) -> None:
    """agy has no disallowedTools key, so adapt_agy must subtract them from tools."""
    accepted_tools, _ = load_tool_config()

    # Case 1: explicit tools + disallowedTools
    plugin_dir1 = tmp_path / "disallowed-explicit"
    agents_dir1 = plugin_dir1 / "agents"
    agents_dir1.mkdir(parents=True)
    (agents_dir1 / "agent1.md").write_text(
        "---\nname: agent1\ndescription: Explicit tools\ntools:\n  - Read\n  - Write\ndisallowedTools: Write\n---\n\nBody",
        encoding="utf-8",
    )
    adapt_agy(plugin_dir1, _ctx(plugin_dir1, "agy", {"plugin": {"name": "disallowed-explicit"}}))
    res1 = yaml.safe_load((agents_dir1 / "agent1.md").read_text(encoding="utf-8").split("---")[1])
    assert res1["tools"] == ["read_file"]
    assert "disallowedTools" not in res1

    # Case 2: implicit full vocabulary + disallowedTools
    plugin_dir2 = tmp_path / "disallowed-implicit"
    agents_dir2 = plugin_dir2 / "agents"
    agents_dir2.mkdir(parents=True)
    (agents_dir2 / "agent2.md").write_text(
        "---\nname: agent2\ndescription: Implicit tools\ndisallowedTools: Write, Edit\n---\n\nBody",
        encoding="utf-8",
    )
    adapt_agy(plugin_dir2, _ctx(plugin_dir2, "agy", {"plugin": {"name": "disallowed-implicit"}}))
    res2 = yaml.safe_load((agents_dir2 / "agent2.md").read_text(encoding="utf-8").split("---")[1])
    expected_tools = [t for t in accepted_tools if t not in ("write_file", "edit_file")]
    assert res2["tools"] == expected_tools
    assert "disallowedTools" not in res2

    # Case 3: scoped Bash(...) + native agy disallowedTools: run_command
    plugin_dir3 = tmp_path / "disallowed-native-agy"
    agents_dir3 = plugin_dir3 / "agents"
    agents_dir3.mkdir(parents=True)
    (agents_dir3 / "agent3.md").write_text(
        "---\nname: agent3\ndescription: Scoped bash with disallowed run_command\ntools:\n  - Bash(gh pr view:*)\n  - WebSearch\ndisallowedTools: run_command\n---\n\nBody",
        encoding="utf-8",
    )
    adapt_agy(plugin_dir3, _ctx(plugin_dir3, "agy", {"plugin": {"name": "disallowed-native-agy"}}))
    res3 = yaml.safe_load((agents_dir3 / "agent3.md").read_text(encoding="utf-8").split("---")[1])
    assert res3["tools"] == ["search_web"]
    assert "run_command" not in res3["tools"]


def test_compile_auto_mode_skips_none_bucket(tmp_path: Path) -> None:
    """rules/none/ ships in flattened rules/ without entering Claude's auto-mode.json."""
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


def test_claude_excludes_rule_matching_output_style_while_other_clients_keep_it(
    tmp_path: Path,
) -> None:
    """build_all unlinks Claude duplicate rules, strips agy prefixes before rule append-section expansion, and preserves axioms."""
    repo_root = tmp_path / "repo"
    p_dir = repo_root / "plugins" / "p"
    (p_dir / "manifest").mkdir(parents=True)
    (p_dir / "rules" / "allow").mkdir(parents=True)
    (p_dir / "output-styles").mkdir(parents=True)
    (p_dir / "skills" / "s").mkdir(parents=True)

    (repo_root / "marketplace.toml").write_text(
        'name = "m"\ndescription = "d"\n[owner]\nname = "o"\n[[plugins]]\ndirectory = "p"\nname = "p"\ndescription = "d"\ncategory = "productivity"\n',
        encoding="utf-8",
    )
    (p_dir / "manifest" / "plugin.json").write_text(
        json.dumps(
            {
                "manifestVersion": "1.0",
                "name": "p",
                "clients": {
                    "__base__": {
                        "name": "p",
                        "description": "d",
                        "author": {"name": "o"},
                        "license": "MIT",
                    },
                    "claude": {},
                    "agy": {},
                    "openclaw": {},
                },
            }
        ),
        encoding="utf-8",
    )
    (p_dir / "skills" / "s" / "SKILL.md").write_text(
        "---\nname: s\ndescription: Skill\n---\n\n## Shared\n\nUse `ida:helper` cold.\n\n## Other\n\nIgnored.\n",
        encoding="utf-8",
    )
    (p_dir / "rules" / "allow" / "axiom.md").write_text(
        "---\ndescription: Axiom\ntrigger: always_on\n---\n\nAxiom body.\n", encoding="utf-8"
    )
    (p_dir / "rules" / "serious.md").write_text(
        "---\ndescription: Style\ntrigger: always_on\nappend-section: 'skills/s/SKILL.md#Shared'\n---\n\nStyle header.\n",
        encoding="utf-8",
    )
    (p_dir / "output-styles" / "serious.md").write_text(
        "---\nname: Serious\ndescription: Style\nappend-section: 'skills/s/SKILL.md#Shared'\n---\n\nStyle header.\n",
        encoding="utf-8",
    )

    subprocess.run(["git", "init", str(repo_root)], check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(repo_root),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@e",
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
        repo_root,
        dist_root,
        marketplace_path=repo_root / "marketplace.toml",
        clients=("claude", "agy", "openclaw"),
        version=VERSION,
    )

    c_build = dist_root / "p-claude"
    assert {p.name for p in (c_build / "rules").iterdir()} == {"axiom.md"}
    c_style = (c_build / "output-styles" / "serious.md").read_text(encoding="utf-8")
    assert "append-section" not in c_style
    assert "Use `ida:helper` cold." in c_style
    assert "Ignored." not in c_style
    auto_mode = json.loads((c_build / "auto-mode.json").read_text(encoding="utf-8"))["autoMode"]
    assert auto_mode == {"allow": ["$defaults", "Axiom body."]}

    for dist_name, expected_line in (
        ("p-agy", "Use `helper` cold."),
        ("p-openclaw", "Use `ida:helper` cold."),
    ):
        bdir = dist_root / dist_name
        assert {p.name for p in (bdir / "rules").iterdir()} == {"axiom.md", "serious.md"}
        assert not (bdir / "output-styles").exists()
        rule_text = (bdir / "rules" / "serious.md").read_text(encoding="utf-8")
        assert "append-section" not in rule_text
        assert expected_line in rule_text
        assert "Ignored." not in rule_text


@pytest.mark.integration
def test_agy_plugins_dir_prevents_bulk_install_overwrite(tmp_path: Path) -> None:
    """`agy plugin install <dir>` checks `<dir>/plugins/` before bulk-scanning `<dir>`."""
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
    assert not (alpha_agy / ".claude-plugin").exists()
    assert not (alpha_agy / ".mcp.json").exists()


@pytest.mark.integration
@pytest.mark.skipif(shutil.which("agy") is None, reason="agy CLI not installed")
def test_agy_plugin_install_uses_plugins_subdir(tmp_path: Path) -> None:
    """Real `agy plugin install <dir>` installs antigravity plugins from `<dir>/plugins/`."""
    dist_root = tmp_path / "dist"
    build_all(
        TESTDATA,
        dist_root,
        marketplace_path=MARKETPLACE,
        clients=("claude", "agy", "openclaw"),
        version=VERSION,
    )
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
    assert not (installed_alpha / ".claude-plugin").exists()
    assert not (installed_alpha / ".mcp.json").exists()


@pytest.mark.integration
def test_passthrough_plugins_copy_verbatim_into_dist(tmp_path: Path) -> None:
    """Plugins marked passthrough=true copy verbatim without manifest or adapter transforms."""
    dist_root = tmp_path / "dist"
    build_all(
        PROJECT_ROOT,
        dist_root,
        marketplace_path=PROJECT_ROOT / "build" / "marketplace.toml",
        clients=("claude", "agy"),
        plugins=["tracing_agy", "tracing_claude"],
        version=VERSION,
    )

    agy_src = PROJECT_ROOT / "plugins" / "tracing_agy"
    agy_dist = dist_root / "tracing_agy-agy"
    assert (agy_dist / "plugin.json").read_text(encoding="utf-8") == (
        agy_src / "plugin.json"
    ).read_text(encoding="utf-8")
    assert (agy_dist / "hooks.json").read_text(encoding="utf-8") == (
        agy_src / "hooks.json"
    ).read_text(encoding="utf-8")
    assert (dist_root / "plugins" / "tracing_agy" / "hooks.json").is_file()
    assert not (dist_root / "tracing_agy-claude").exists()

    claude_src = PROJECT_ROOT / "plugins" / "tracing_claude"
    claude_dist = dist_root / "tracing_claude-claude"
    assert (claude_dist / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8") == (
        claude_src / ".claude-plugin" / "plugin.json"
    ).read_text(encoding="utf-8")
    assert (claude_dist / "hooks" / "hooks.json").read_text(encoding="utf-8") == (
        claude_src / "hooks" / "hooks.json"
    ).read_text(encoding="utf-8")
    assert not (dist_root / "tracing_claude-agy").exists()
