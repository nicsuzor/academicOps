"""Saved plugin settings reach the hooks as the one variable each module reads."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
IDA_HOOKS = REPO / "plugins" / "ida" / "hooks"
TRACING_CLAUDE_HOOKS = REPO / "plugins" / "tracing_claude" / "hooks"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))
if str(TRACING_CLAUDE_HOOKS) not in sys.path:
    sys.path.insert(0, str(TRACING_CLAUDE_HOOKS))

import _common  # type: ignore[import-not-found]
import claude_code_tracer  # type: ignore[import-not-found]

OPTION = "CLAUDE_PLUGIN_OPTION_HEARSAY_URL"


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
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
def test_setting_and_environment_never_outrank_each_other(env, expected, conflicts):
    for mod in (_common, claude_code_tracer):
        case_env = dict(env)
        assert mod.apply_plugin_options(case_env) == conflicts
        assert case_env.get("HEARSAY_URL") == expected


def test_session_start_names_a_conflict_without_its_values(monkeypatch, capsys):
    session_start = _load_mod("ida_session_start_opts", IDA_HOOKS / "session_start.py")
    monkeypatch.setenv(OPTION, "secret-a")
    monkeypatch.setenv("HEARSAY_URL", "secret-b")
    monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
    assert session_start.main(["session_start.py", "claude"]) == 0
    message = json.loads(capsys.readouterr().out)["systemMessage"]
    assert "HEARSAY_URL is set twice" in message
    assert "secret" not in message


def test_tracing_claude_session_start_names_a_conflict_without_its_values(monkeypatch, capsys):
    monkeypatch.setenv(
        "CLAUDE_PLUGIN_OPTION_GENAI_ENGINE_TRACE_ENDPOINT", "https://secret-a.invalid"
    )
    monkeypatch.setenv("GENAI_ENGINE_TRACE_ENDPOINT", "https://secret-b.invalid")
    monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
    assert claude_code_tracer.main(["claude_code_tracer.py", "SessionStart"]) == 0
    message = json.loads(capsys.readouterr().out)["systemMessage"]
    assert "GENAI_ENGINE_TRACE_ENDPOINT is set twice" in message
    assert "secret" not in message


@pytest.mark.parametrize("name", ["CF_ACCESS_CLIENT_ID", "CF_ACCESS_CLIENT_SECRET"])
def test_both_values_of_a_conflicting_credential_stay_out_of_traces(monkeypatch, name):
    monkeypatch.setenv(f"CLAUDE_PLUGIN_OPTION_{name}", "saved-credential")
    monkeypatch.setenv(name, "shell-credential")
    monkeypatch.setenv(f"UNUSED_{name}", "")
    assert claude_code_tracer.apply_plugin_options(os.environ) == [name]
    redacted = claude_code_tracer._redact_secrets("saved-credential shell-credential")
    assert "credential" not in redacted


def test_every_declared_setting_is_a_variable_the_hooks_read():
    ida_manifest = json.loads((REPO / "plugins" / "ida" / "manifest" / "plugin.json").read_text())
    ida_options = ida_manifest["clients"]["claude"]["userConfig"]
    ida_sources = "\n".join(path.read_text() for path in IDA_HOOKS.glob("*.py"))
    assert not [key for key in ida_options if not re.search(rf'"{key.upper()}"', ida_sources)]

    tc_manifest = json.loads(
        (REPO / "plugins" / "tracing_claude" / ".claude-plugin" / "plugin.json").read_text()
    )
    tc_options = tc_manifest["userConfig"]
    tc_sources = "\n".join(path.read_text() for path in TRACING_CLAUDE_HOOKS.glob("*.py"))
    assert not [key for key in tc_options if not re.search(rf'"{key.upper()}"', tc_sources)]
