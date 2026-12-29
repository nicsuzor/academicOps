"""The documented-reference check (scripts/check_refs.py) catches broken refs and bad allowlists."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_refs import RefCheck  # noqa: E402


@pytest.fixture
def fake_repo(tmp_path: Path) -> Path:
    """A minimal git repo with the same config shape as the real one."""
    (tmp_path / "specs" / "decisions").mkdir(parents=True)
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / "real.md").write_text("real\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(
        "[tool.refcheck]\n"
        'include = ["specs/**/*.md"]\n'
        'links_only = ["specs/decisions/*.md"]\n'
        "\n"
        "[[tool.refcheck.allow]]\n"
        'docs = "specs/allowed.md"\n'
        'refs = ["lib/elsewhere.md"]\n'
        'reason = "test fixture"\n',
        encoding="utf-8",
    )
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    return tmp_path


def _write(repo: Path, rel: str, body: str) -> None:
    path = repo / "specs" / rel
    path.write_text(body, encoding="utf-8")
    subprocess.run(["git", "add", str(path)], cwd=repo, check=True)


def test_broken_reference_fails(fake_repo: Path) -> None:
    """Code spans and markdown links fail in regular docs; links_only checks links but not spans."""
    _write(
        fake_repo,
        "doc.md",
        "See `lib/gone_span.md` and [the rules](../lib/gone_link.md).\n",
    )
    _write(
        fake_repo,
        "decisions/0001-sample.md",
        "Removed `lib/old_span.md` but [live](../../lib/real.md) and [dead](../../lib/gone_adr.md).\n",
    )
    misses, _ = RefCheck(fake_repo).run()
    reported = {(m.doc, m.ref) for m in misses}
    assert reported == {
        ("specs/doc.md", "lib/gone_span.md"),
        ("specs/doc.md", "../lib/gone_link.md"),
        ("specs/decisions/0001-sample.md", "../../lib/gone_adr.md"),
    }


def test_allowance_is_scoped_and_reports_unused(fake_repo: Path) -> None:
    """Allowances stay scoped to their doc and ref, and unused entries are reported."""
    _write(fake_repo, "allowed.md", "See `lib/elsewhere.md` and `lib/gone.md`.\n")
    _write(fake_repo, "other.md", "See `lib/elsewhere.md`.\n")
    misses, unused = RefCheck(fake_repo).run()
    assert {(m.doc, m.ref) for m in misses} == {
        ("specs/allowed.md", "lib/gone.md"),
        ("specs/other.md", "lib/elsewhere.md"),
    }
    assert unused == []

    _write(fake_repo, "allowed.md", "Nothing to see.\n")
    _, unused = RefCheck(fake_repo).run()
    assert [a.docs for a in unused] == ["specs/allowed.md"]
