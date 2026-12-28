"""Saved plugin settings reach the hooks as the one variable each handler reads."""

from __future__ import annotations

import importlib.util
import io
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
OPTION = "CLAUDE_PLUGIN_OPTION_HEARSAY_URL"


@pytest.fixture
def dispatch(monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "dispatch_under_test", REPO / "lib" / "hooks" / "dispatch.py"
    )
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, mod)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize(
    ("env", "expected", "conflicts"),
    [
        ({OPTION: "https://a.example"}, "https://a.example", []),
        ({"HEARSAY_URL": "https://a.example"}, "https://a.example", []),
        (
            {OPTION: "https://a.example", "HEARSAY_URL": "https://a.example"},
            "https://a.example",
            [],
        ),
        ({OPTION: "https://a.example", "HEARSAY_URL": "https://b.example"}, None, ["HEARSAY_URL"]),
        ({OPTION: "  "}, None, []),
    ],
    ids=["setting", "environment", "same-value", "conflict", "blank"],
)
def test_setting_and_environment_never_outrank_each_other(dispatch, env, expected, conflicts):
    assert dispatch.apply_plugin_options(env) == conflicts
    assert env.get("HEARSAY_URL") == expected


def test_session_start_names_a_conflict_without_its_values(dispatch, monkeypatch, capsys):
    monkeypatch.setenv(OPTION, "secret-a")
    monkeypatch.setenv("HEARSAY_URL", "secret-b")
    monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
    assert dispatch.main(["dispatch.py", "claude", "SessionStart"]) == 0
    message = json.loads(capsys.readouterr().out)["systemMessage"]
    assert "HEARSAY_URL is set twice" in message
    assert "secret" not in message


@pytest.mark.parametrize("plugin", ["crew", "ida-hooks"])
def test_every_declared_setting_is_a_variable_the_hooks_read(plugin):
    manifest = json.loads((REPO / "plugins" / plugin / "manifest" / "plugin.json").read_text())
    options = manifest["clients"]["claude"]["userConfig"]
    sources = "\n".join(
        path.read_text()
        for folder in (REPO / "plugins" / plugin / "hooks", REPO / "lib" / "hooks")
        for path in folder.glob("*.py")
    )
    unread = [key for key in options if not re.search(rf'"{key.upper()}"', sources)]
    assert not unread
