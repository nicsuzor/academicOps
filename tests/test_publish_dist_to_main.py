"""Behavioral tests for scripts/publish-dist-to-main.sh."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "publish-dist-to-main.sh"


def _clean_env() -> dict[str, str]:
    env = dict(os.environ)
    env.pop("GITHUB_TOKEN", None)
    env.pop("GITHUB_REPOSITORY", None)
    return env


def _git(cwd: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _seed_repos(tmp_path: Path) -> tuple[Path, Path, Path]:
    bare = tmp_path / "origin.git"
    bare.mkdir()
    _git(bare, "init", "--bare", "-b", "main")

    seed = tmp_path / "seed"
    _git(tmp_path, "clone", str(bare), str(seed))
    _git(seed, "config", "user.name", "Test")
    _git(seed, "config", "user.email", "test@example.invalid")
    _write(seed / "plugins" / "legacy.txt", "stale plugin source\n")
    _write(seed / ".agents" / "CORE.md", "stale core\n")
    _write(seed / ".agents" / "templates" / "wf-stale.md", "stale template\n")
    _write(seed / ".agents" / "rules" / "stale.md", "stale rule\n")
    _write(seed / "CLAUDE.md", "stale root instructions\n")
    _write(seed / "AGENTS.md", "@.agents/CORE.md\n")
    _write(seed / "crew-claude" / "old.txt", "old bundle file\n")
    _write(seed / "tools-claude" / "old.txt", "legacy tools-claude\n")
    _write(seed / "tools-agy" / "old.txt", "legacy tools-agy\n")
    _write(seed / "tools-openclaw" / "old.txt", "legacy tools-openclaw\n")
    _git(seed, "add", "-A")
    _git(seed, "commit", "-m", "seed main")
    _git(seed, "push", "origin", "HEAD:main")

    src = tmp_path / "src"
    _git(tmp_path, "clone", str(bare), str(src))
    _git(src, "checkout", "-b", "rc/v2")
    _write(src / ".github" / "workflows" / "auto-retarget-pr.yml", "name: retarget\n")

    dist = tmp_path / "dist"
    _write(dist / "marketplace-production.json", json.dumps({"name": "test"}) + "\n")
    _write(dist / ".aops-image-metadata.json", json.dumps({"image": "test"}) + "\n")
    _write(dist / "crew-claude" / "plugin.json", "{}\n")
    _write(dist / "tools" / "plugin.json", "{}\n")
    _write(dist / "tools" / ".claude-plugin" / "plugin.json", "{}\n")
    _write(dist / "plugins" / "should-not-publish.txt", "agy multi-plugin bundle\n")
    return bare, src, dist


def test_publish_prunes_stale_source_entries_and_keeps_dist_outputs(tmp_path: Path) -> None:
    bare, src, dist = _seed_repos(tmp_path)

    res = subprocess.run(
        ["bash", str(SCRIPT), str(dist), "2.0.0"],
        cwd=src,
        env=_clean_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr

    published = set(_git(bare, "ls-tree", "-r", "--name-only", "main").splitlines())
    assert not any(p.startswith("plugins/") for p in published)
    assert not any(p.startswith(".agents/") for p in published)
    assert "CLAUDE.md" not in published
    assert "AGENTS.md" not in published
    assert "crew-claude/old.txt" not in published
    assert not any(
        p.startswith(("tools-claude/", "tools-agy/", "tools-openclaw/")) for p in published
    )
    assert {
        "crew-claude/plugin.json",
        "tools/plugin.json",
        "tools/.claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".aops-image-metadata.json",
        ".github/workflows/auto-retarget-pr.yml",
    }.issubset(published)


def test_publish_is_idempotent_after_stale_entries_are_removed(tmp_path: Path) -> None:
    _, src, dist = _seed_repos(tmp_path)

    first = subprocess.run(
        ["bash", str(SCRIPT), str(dist), "2.0.0"],
        cwd=src,
        env=_clean_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    assert first.returncode == 0, first.stderr

    second = subprocess.run(
        ["bash", str(SCRIPT), str(dist), "2.0.0"],
        cwd=src,
        env=_clean_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    assert second.returncode == 0, second.stderr
    assert "nothing to publish" in second.stdout
