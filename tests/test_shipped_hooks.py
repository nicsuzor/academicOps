"""Execution, wiring parity, mode, and portability checks against the built dist/ tree.

These tests build the real `plugins/` into a temporary directory, then execute
every shipped hook command the way its client invokes it (through a shell, with
`${CLAUDE_PLUGIN_ROOT}` expanded for Claude Code and cwd set to the plugin root
for agy) and verify handler/config parity, executable `#!` bits, and portable
`pyproject.toml` files.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

from build.build import build_all
from build.marketplace import load_marketplace_toml
from build.tree import has_shebang

_REPO_ROOT = Path(__file__).resolve().parent.parent
_LIB_HOOKS = _REPO_ROOT / "lib" / "hooks"
_MARKETPLACE = _REPO_ROOT / "build" / "marketplace.toml"
_CLIENTS = ("claude", "agy")
_VERSION = "0.0.0.dev0"
_WILDCARD_EVENT = "*"
_HOOKS_JSON_PATH = {"claude": Path("hooks/hooks.json"), "agy": Path("hooks.json")}
_CLAUDE_PLUGIN_ROOT_VAR = "${CLAUDE_PLUGIN_ROOT}"

if str(_LIB_HOOKS) not in sys.path:
    sys.path.insert(0, str(_LIB_HOOKS))

from dispatch import TO_CANONICAL

_PAYLOADS: dict[str, dict] = {
    "SessionStart": {"hook_event_name": "SessionStart", "session_id": "test-session"},
    "UserPromptSubmit": {
        "hook_event_name": "UserPromptSubmit",
        "session_id": "test-session",
        "prompt": "what did we decide about the build?",
    },
    "PreToolUse": {
        "hook_event_name": "PreToolUse",
        "session_id": "test-session",
        "tool_name": "Bash",
        "tool_input": {"command": "git commit -m x"},
    },
    "PostToolBatch": {
        "hook_event_name": "PostToolBatch",
        "session_id": "test-session",
        "tool_calls": [
            {"tool_name": "Read", "tool_use_id": "a", "tool_input": {}, "tool_response": {}},
            {"tool_name": "Agent", "tool_use_id": "b", "tool_input": {}, "tool_response": {}},
        ],
    },
    "Stop": {"hook_event_name": "Stop", "session_id": "test-session"},
    "SubagentStop": {"hook_event_name": "SubagentStop", "session_id": "test-session"},
    "SessionEnd": {
        "hook_event_name": "SessionEnd",
        "session_id": "test-session",
        "transcript_path": "/nonexistent/test-session.jsonl",
    },
}

_READ_REGISTERED_EVENTS = (
    "import importlib.util, json, sys\n"
    "hooks_dir, client = sys.argv[1], sys.argv[2]\n"
    "sys.path.insert(0, hooks_dir)\n"
    "spec = importlib.util.spec_from_file_location('handlers', hooks_dir + '/handlers.py')\n"
    "module = importlib.util.module_from_spec(spec)\n"
    "spec.loader.exec_module(module)\n"
    "runs = lambda h: getattr(h, 'only_on_clients', None) is None "
    "or client in h.only_on_clients\n"
    "events = [e for e, hs in module.HANDLERS.items() if any(runs(h) for h in hs)]\n"
    "print(json.dumps(sorted(events)))\n"
)


def _build_real_plugins(root: Path) -> None:
    build_all(_REPO_ROOT, root, marketplace_path=_MARKETPLACE, version=_VERSION)


@pytest.fixture(scope="session")
def dist_root(build_once) -> Path:
    return build_once("shipped-dist", _build_real_plugins)


@pytest.fixture(scope="session")
def pristine_dist(build_once) -> Path:
    return build_once("pristine-dist", _build_real_plugins)


def _build_dirs(dist_root: Path) -> list[tuple[str, str, Path]]:
    entries = load_marketplace_toml(_MARKETPLACE)["plugins"]
    out = []
    for entry in entries:
        name = entry["name"]
        for client in _CLIENTS:
            build_dir = dist_root / f"{name}-{client}"
            if build_dir.is_dir():
                out.append((name, client, build_dir))
    return out


def _hooks_config(client: str, build_dir: Path) -> dict:
    path = build_dir / _HOOKS_JSON_PATH[client]
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _hook_handlers(client: str, build_dir: Path) -> list[tuple[str, dict]]:
    handlers: list[tuple[str, dict]] = []

    def collect(wire_event: str, entries: list) -> None:
        for entry in entries:
            if isinstance(entry, dict) and "hooks" in entry:
                handlers.extend((wire_event, hook) for hook in entry["hooks"])
            else:
                handlers.append((wire_event, entry))

    config = _hooks_config(client, build_dir)
    if client == "claude":
        for wire_event, entries in config.get("hooks", {}).items():
            collect(wire_event, entries)
        return handlers
    for spec in config.values():
        for wire_event, entries in spec.items():
            if wire_event == "enabled":
                continue
            collect(wire_event, entries)
    return handlers


def _hook_commands(client: str, build_dir: Path) -> list[tuple[str, str]]:
    return [
        (wire_event, handler["command"])
        for wire_event, handler in _hook_handlers(client, build_dir)
        if "command" in handler
    ]


def _run_shipped_hook(
    client: str,
    build_dir: Path,
    command: str,
    payload: dict,
) -> subprocess.CompletedProcess[str]:
    resolved = command.replace(_CLAUDE_PLUGIN_ROOT_VAR, str(build_dir))
    env = dict(os.environ)
    env.pop("CLAUDE_CODE_REMOTE", None)
    env.pop("VIRTUAL_ENV", None)
    for k in list(env):
        if k.startswith(("GH_", "GITHUB_", "GIT_CONFIG_")):
            env.pop(k, None)
    for k in (
        "AOPS_BOT_GH_TOKEN",
        "AOPS_GIT_CONFIG_GLOBAL",
        "CLAUDE_ENV_FILE",
        "GENAI_ENGINE_TRACE_ENDPOINT",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
        "GENAI_ENGINE_TRACE_PROTOCOL",
        "GENAI_ENGINE_TASK_ID",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
        "OTEL_EXPORTER_OTLP_HEADERS",
        "OTEL_EXPORTER_OTLP_TRACES_HEADERS",
        "OTEL_EXPORTER_OTLP_PROTOCOL",
        "OTEL_EXPORTER_OTLP_TRACES_PROTOCOL",
        "PHOENIX_PROJECT_NAME",
        "OTEL_SERVICE_NAME",
        "HEARSAY_URL",
    ):
        env.pop(k, None)
    return subprocess.run(
        resolved,
        shell=True,
        cwd=None if client == "claude" else build_dir,
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )


def _registers_wildcard(hooks_dir: Path) -> bool:
    handlers = hooks_dir / "handlers.py"
    if not handlers.is_file():
        return False
    return f'"{_WILDCARD_EVENT}"' in handlers.read_text(encoding="utf-8")


def _registered_events(hooks_dir: Path, client: str) -> set[str]:
    proc = subprocess.run(
        [sys.executable, "-c", _READ_REGISTERED_EVENTS, str(hooks_dir), client],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"{hooks_dir}: {proc.stderr}"
    return set(json.loads(proc.stdout))


def test_every_shipped_hook_command_runs(dist_root: Path) -> None:
    """Every command in built hooks.json exits 0 and emits valid JSON when non-empty."""
    ran = 0
    agy_commands = 0
    for name, client, build_dir in _build_dirs(dist_root):
        for wire_event, command in _hook_commands(client, build_dir):
            if client == "agy":
                agy_commands += 1
            canonical = TO_CANONICAL.get(client, {}).get(wire_event)
            payload = _PAYLOADS.get(canonical or wire_event, {"hook_event_name": wire_event})
            proc = _run_shipped_hook(client, build_dir, command, payload)
            assert proc.returncode == 0, (
                f"{name}-{client} {wire_event}: `{command}` exited {proc.returncode}\n"
                f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}"
            )
            if proc.stdout.strip():
                json.loads(proc.stdout)
            ran += 1
    assert ran > 0, "no shipped hook commands were found to run"
    assert agy_commands > 0, "no agy hook commands were found at all"


def test_registered_handler_events_are_exactly_the_wired_events(dist_root: Path) -> None:
    """Every canonical event registered in handlers.py matches hooks.json in both directions."""
    checked = 0
    for name, client, build_dir in _build_dirs(dist_root):
        hooks_dir = build_dir / "hooks"
        if not (hooks_dir / "handlers.py").is_file():
            continue
        if _registers_wildcard(hooks_dir):
            continue

        registered = _registered_events(hooks_dir, client)
        assert registered, f"{name}-{client}: handlers.py registers nothing"

        expected = {
            wire
            for wire, canonical in TO_CANONICAL.get(client, {}).items()
            if canonical in registered
        }
        wired = {wire for wire, _ in _hook_commands(client, build_dir)}

        assert wired == expected, (
            f"{name}-{client}: handlers register {sorted(registered)}; "
            f"this client fires {sorted(expected)}; hooks.json wires {sorted(wired)}"
        )
        checked += 1
    assert checked > 0, "no hook-bearing plugins were checked"


def test_every_shipped_shebang_file_is_executable(pristine_dist: Path) -> None:
    """Every shipped `#!` file carries execute permission."""
    not_executable = [
        str(path.relative_to(pristine_dist))
        for path in sorted(pristine_dist.rglob("*"))
        if path.is_file()
        and not path.is_symlink()
        and has_shebang(path)
        and not os.access(path, os.X_OK)
    ]
    assert not_executable == []


def test_every_shipped_plugin_contains_portable_pyproject_toml(pristine_dist: Path) -> None:
    """Every built plugin ships a pyproject.toml free of absolute Unix or Windows paths."""
    failures = []
    for name, client, build_dir in _build_dirs(pristine_dist):
        pyproject = build_dir / "pyproject.toml"
        if not pyproject.is_file():
            failures.append(f"{name}-{client}: missing pyproject.toml")
            continue
        content = pyproject.read_text(encoding="utf-8")
        for line in content.splitlines():
            line_stripped = line.strip()
            if any(p in line_stripped for p in ("file:///", 'path = "/', "path = '/")):
                failures.append(f"{name}-{client} pyproject.toml contains absolute path: {line}")
            if re.search(r"[A-Za-z]:[\\/]", line_stripped):
                failures.append(
                    f"{name}-{client} pyproject.toml contains Windows drive path: {line}"
                )
    assert not failures, "Shipped plugin pyproject.toml validation failed:\n" + "\n".join(failures)
