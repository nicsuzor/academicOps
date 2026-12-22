"""Plugin userConfig values reach the handlers as their usual variables."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

DISPATCH = Path(__file__).resolve().parents[1] / "lib" / "hooks" / "dispatch.py"


def _dispatch():
    spec = importlib.util.spec_from_file_location("dispatch_under_test", DISPATCH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_option_fills_unset_variable():
    env = {"CLAUDE_PLUGIN_OPTION_PKB_MCP_URL": "https://pkb.example/mcp"}
    _dispatch().apply_plugin_options(env)
    assert env["PKB_MCP_URL"] == "https://pkb.example/mcp"


def test_environment_wins_over_option():
    env = {
        "OTEL_EXPORTER_OTLP_ENDPOINT": "https://env.example",
        "CLAUDE_PLUGIN_OPTION_OTEL_ENDPOINT": "https://option.example",
    }
    _dispatch().apply_plugin_options(env)
    assert env["OTEL_EXPORTER_OTLP_ENDPOINT"] == "https://env.example"


def test_empty_option_sets_nothing():
    env = {"CLAUDE_PLUGIN_OPTION_CF_ACCESS_CLIENT_ID": "  "}
    _dispatch().apply_plugin_options(env)
    assert "CF_ACCESS_CLIENT_ID" not in env
