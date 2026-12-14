"""Startup instructions stay within the size budgets in `tests/policy.toml`.

Every session pays for these files before any work starts, so they are kept
short on purpose; operational detail belongs in skills and MCP tool schemas.
The budgets themselves live in policy so they can be tuned without editing
this test.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
BUDGETS = tomllib.loads((REPO_ROOT / "tests" / "policy.toml").read_text(encoding="utf-8"))[
    "instruction_budgets"
]


def _line_count(path: Path) -> int:
    """Lines as `wc -l` counts them."""
    return path.read_bytes().count(b"\n")


def _agent_files() -> list[Path]:
    return sorted(REPO_ROOT.glob("plugins/*/agents/*.md"))


def test_agent_definitions_exist():
    assert _agent_files(), "no agent definitions found under plugins/*/agents/"


@pytest.mark.parametrize("path", _agent_files(), ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_agent_definition_is_within_its_line_budget(path: Path):
    assert _line_count(path) <= BUDGETS["agent_max_lines"]


def test_crew_core_is_within_its_budget():
    core = REPO_ROOT / "plugins" / "crew" / "CORE.md"
    assert _line_count(core) <= BUDGETS["crew_core_max_lines"]
    assert core.stat().st_size < BUDGETS["crew_core_max_bytes"]


def test_workspace_core_is_within_its_line_budget():
    assert _line_count(REPO_ROOT / ".agents" / "CORE.md") <= BUDGETS["workspace_core_max_lines"]
