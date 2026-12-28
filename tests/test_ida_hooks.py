"""Tests for ida hooks (session metadata, PKB prompt grounding, and agent-name matching)."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import importlib.util

handlers_spec = importlib.util.spec_from_file_location("ida_handlers", IDA_HOOKS / "handlers.py")
assert handlers_spec is not None and handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(handlers_spec)
handlers_spec.loader.exec_module(handlers)

from dispatch import HookContext, Kind  # type: ignore[import-not-found]


@pytest.fixture
def staged_hooks(tmp_path: Path) -> Path:
    """A plugin hooks/ directory assembled with dispatch.py and handlers.py."""
    hooks = tmp_path / "hooks"
    shutil.copytree(IDA_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks


# ---------------------------------------------------------------------------
# Agent-name matching
# ---------------------------------------------------------------------------


def test_is_ida_variants():
    from dispatch import HookContext

    for valid_agent in ("ida", "ida:ida", "plugin:ida", "ida-prime", "ida_prime"):
        ctx = HookContext(client="claude", event="Stop", agent_type=valid_agent)
        assert handlers._is_ida(ctx) is True, f"failed for {valid_agent}"
        assert handlers.is_ida(ctx) is True, f"failed for {valid_agent}"
        assert handlers.is_agent(ctx, "ida") is True, f"failed for {valid_agent}"

    for invalid_agent in ("crew:james", "james", "pauli", "bayard", "crew:custom", ""):
        ctx = HookContext(client="claude", event="Stop", agent_type=invalid_agent)
        assert handlers._is_ida(ctx) is False, f"falsely matched for {invalid_agent}"
        assert handlers.is_ida(ctx) is False, f"falsely matched for {invalid_agent}"


def test_is_agent_variants():
    from dispatch import HookContext

    for valid_james in (
        "james",
        "crew:james",
        "james:james",
        "james-prime",
        "james_prime",
        "plugin:james",
    ):
        ctx = HookContext(client="claude", event="Stop", agent_type=valid_james)
        assert handlers.is_agent(ctx, "james") is True, f"failed for {valid_james}"
        assert handlers.is_agent(ctx, "ida", "james") is True, (
            f"failed for multi target {valid_james}"
        )
        assert handlers.is_ida(ctx, "james") is True, (
            f"failed for is_ida extra target {valid_james}"
        )

    # Also string directly and None handling
    assert handlers.is_agent("crew:james", "james") is True
    assert handlers.is_agent("ida", "ida") is True
    assert handlers.is_agent(None, "ida") is False


def test_normalize_resolves_agent_from_aliases_and_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    from dispatch import normalize

    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    for var in ("CLAUDE_AGENT_NAME", "AGY_AGENT_NAME", "AOPS_AGENT_NAME"):
        monkeypatch.delenv(var, raising=False)

    # 1. From snake_case and camelCase keys
    assert normalize("claude", "Stop", {"agent_name": "ida"}, hooks_dir).agent_type == "ida"
    assert normalize("claude", "Stop", {"agent": "ida-prime"}, hooks_dir).agent_type == "ida-prime"
    assert normalize("claude", "Stop", {"agentType": "ida:ida"}, hooks_dir).agent_type == "ida:ida"
    assert normalize("claude", "Stop", {"agentName": "ida"}, hooks_dir).agent_type == "ida"
    assert (
        normalize("claude", "Stop", {"subagentType": "crew:pauli"}, hooks_dir).agent_type
        == "crew:pauli"
    )
    assert normalize("claude", "Stop", {"subagentName": "pauli"}, hooks_dir).agent_type == "pauli"
    assert normalize("claude", "Stop", {"agentId": "sub-1"}, hooks_dir).agent_id == "sub-1"

    # 2. From environment variable
    monkeypatch.setenv("CLAUDE_AGENT_NAME", "ida")
    assert normalize("claude", "Stop", {}, hooks_dir).agent_type == "ida"


def _write_fake_proc_node(proc_root: Path, pid: int, ppid: int, comm: str, argv: list[str]) -> None:
    node = proc_root / str(pid)
    node.mkdir(parents=True, exist_ok=True)
    (node / "stat").write_text(f"{pid} ({comm}) S {ppid} 1 1 0 -1 0\n", encoding="utf-8")
    (node / "cmdline").write_bytes(b"\x00".join(a.encode("utf-8") for a in argv) + b"\x00")


def test_normalize_resolves_agy_agent_from_proc_ancestors(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    import dispatch

    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    for var in ("CLAUDE_AGENT_NAME", "AGY_AGENT_NAME", "AOPS_AGENT_NAME"):
        monkeypatch.delenv(var, raising=False)

    proc_root = tmp_path / "proc"
    (proc_root / "self").mkdir(parents=True)
    (proc_root / "self" / "stat").write_text("400 (python3) S 300 1 1\n", encoding="utf-8")
    # Build ancestor chain: 400 (python) -> 300 (sh with parens/spaces) -> 52 (agy --agent ida) -> 1 (init)
    _write_fake_proc_node(
        proc_root, 52, 1, "agy", ["/usr/local/bin/agy", "--agent", "ida", "--print", "hi"]
    )
    _write_fake_proc_node(proc_root, 300, 52, "sh (helper wrap)", ["sh", "-c", "python3"])
    _write_fake_proc_node(proc_root, 400, 300, "python3", ["python3", "dispatch.py"])

    monkeypatch.setattr(dispatch, "_PROC_ROOT", proc_root)
    monkeypatch.setattr(os, "getpid", lambda: 400)

    ctx = dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir)
    assert ctx.agent_type == "ida"

    # Supports --agent=<name> syntax
    _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--agent=pauli", "--print", "hi"])
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == "pauli"

    # Unnamed agy process (no --agent flag) returns empty string
    _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--gemini_dir", "/tmp/.gemini"])
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == ""

    # Explicit --agent CLI flag on ancestor agy overrides ambient env vars
    _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--agent", "pauli"])
    monkeypatch.setenv("AOPS_AGENT_NAME", "ida")
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == "pauli"
    monkeypatch.delenv("AOPS_AGENT_NAME")


def test_normalize_agy_ancestor_flag_overrides_ambient_aops_agent_name(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    """When AOPS_AGENT_NAME=ida is inherited from an outer env, agy --agent pauli still resolves pauli and skips PKB hydration."""
    import dispatch

    hooks_dir = tmp_path / "hooks"
    hooks_dir.mkdir()
    for var in ("CLAUDE_AGENT_NAME", "AGY_AGENT_NAME"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("AOPS_AGENT_NAME", "ida")

    proc_root = tmp_path / "proc"
    (proc_root / "self").mkdir(parents=True)
    (proc_root / "self" / "stat").write_text("400 (python3) S 300 1 1\n", encoding="utf-8")
    _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--agent", "pauli", "--print", "hi"])
    _write_fake_proc_node(proc_root, 300, 52, "sh", ["sh", "-c", "python3"])
    _write_fake_proc_node(proc_root, 400, 300, "python3", ["python3", "dispatch.py"])

    monkeypatch.setattr(dispatch, "_PROC_ROOT", proc_root)
    monkeypatch.setattr(os, "getpid", lambda: 400)

    ctx = dispatch.normalize(
        "agy",
        "UserPromptSubmit",
        {"conversationId": "conv-pauli-1", "invocationNum": 0},
        hooks_dir,
    )
    assert ctx.agent_type == "pauli"
    with patch.object(handlers, "_run_pkb_search") as mock_search:
        assert handlers.hydrate(ctx) is None
        mock_search.assert_not_called()

    # Unnamed agy (no --agent flag) still falls back to AOPS_AGENT_NAME
    _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--print", "hi"])
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == "ida"

    # Non-Linux / missing /proc/self/stat falls back to env var, or returns empty when unset
    (proc_root / "self" / "stat").unlink()
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == "ida"
    monkeypatch.delenv("AOPS_AGENT_NAME")
    assert dispatch.normalize("agy", "UserPromptSubmit", {}, hooks_dir).agent_type == ""


def test_merge_combines_multiple_refusals():
    from dispatch import Result, _merge

    r1 = Result("first reason", "user 1", Kind.REFUSE)
    r2 = Result("second reason", "user 2", Kind.REFUSE)
    merged = _merge([r1, r2])
    assert merged is not None
    assert merged.kind is Kind.REFUSE
    assert "first reason\n\nsecond reason" == merged.inject_text
    assert "user 1 user 2" == merged.user_text


def test_merge_combines_multiple_advisories():
    from dispatch import Result, _merge

    r1 = Result("first note", "user 1", Kind.ADVISE)
    r2 = Result("second note", "user 2", Kind.ADVISE)
    merged = _merge([r1, r2])
    assert merged is not None
    assert merged.kind is Kind.ADVISE
    assert "first note\n\nsecond note" == merged.inject_text
    assert "user 1 user 2" == merged.user_text


@pytest.mark.parametrize(
    ("prompt", "expected_query"),
    [
        ("what are the axioms of academicOps?", "what are the axioms of academicOps?"),
        ('<channel source="plugin:telegram:telegram" user="tester">ship it</channel>', "ship it"),
    ],
)
def test_user_messages_get_pkb_hydration(prompt, expected_query):
    session_id = f"s-test-user-{abs(hash(prompt))}"

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type="ida:ida",
        session_id=session_id,
        hooks_dir=IDA_HOOKS,
        cwd="/workspace",
        raw={"prompt": prompt},
    )

    with patch.object(handlers, "_run_pkb_search", return_value="1. Match in pkb") as mock_search:
        search_res = handlers.hydrate(ctx)
        mock_search.assert_called_once_with(expected_query, cwd="/workspace", session_id=session_id)
        assert search_res is not None
        assert "<academicOps PKB search results>" in search_res.inject_text


@pytest.mark.parametrize(
    "peer_prompt",
    [
        '<cross-session-message from="twin-a">PR #12 merged\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</cross-session-message>',
        '<teammate-message teammate_id="worker">done\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</teammate-message>',
        "<task-notification><result>worker finished\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</result></task-notification>",
        '<agent-message to="ida">report finished\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</agent-message>',
        '<subagent-handback from="worker">handback finished\n```argdown\n(1) p -- fact\n-- w --\n(2) c\n```\n</subagent-handback>',
    ],
)
def test_agent_messages_get_no_pkb_hydration(peer_prompt):
    session_id = f"s-test-peer-{abs(hash(peer_prompt))}"

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type="ida:ida",
        session_id=session_id,
        hooks_dir=IDA_HOOKS,
        cwd="/workspace",
        raw={"prompt": peer_prompt},
    )

    with patch.object(handlers, "_run_pkb_search", return_value="1. note") as mock_search:
        # Hydration skips peer/agent/handback/task envelopes
        search_res = handlers.hydrate(ctx)
        mock_search.assert_not_called()
        assert search_res is None


def test_session_start_reports_missing_pkb_url_and_still_loads_core_md(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    """SessionStart warns that PKB_MCP_URL is unset and still loads CORE.md."""
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(tmp_path / "session_pointer"))

    ws_agents = tmp_path / ".agents"
    ws_agents.mkdir(parents=True)
    ws_marker = "# Workspace Core Rules"
    (ws_agents / "CORE.md").write_text(f"{ws_marker}\n", encoding="utf-8")

    ctx = HookContext(
        client="claude",
        event="SessionStart",
        session_id="s-pkb-test",
        cwd=tmp_path,
        hooks_dir=IDA_HOOKS,
    )
    result = handlers.session_start(ctx)
    assert result is not None
    assert result.inject_text is not None
    assert result.user_text is not None

    for text in (result.inject_text, result.user_text):
        assert "PKB_MCP_URL" in text
        assert "grounding is off" in text.lower()

    crew_core = (IDA_HOOKS.parent / "CORE.md").read_text(encoding="utf-8").strip()
    assert crew_core
    assert crew_core in result.inject_text
    assert ws_marker in result.inject_text


# ---------------------------------------------------------------------------
# agy: recorded hook payload shapes
# ---------------------------------------------------------------------------

_AGY_PAYLOADS = json.loads(
    (REPO_ROOT / "tests" / "fixtures" / "agy_hook_payloads.json").read_text(encoding="utf-8")
)


@pytest.mark.parametrize(
    ("event", "payload"),
    [
        ("PreToolUse", "pre_tool_invoke_subagent"),
        ("PostToolUse", "post_tool_invoke_subagent"),
        ("PostToolUse", "post_tool_wait"),
    ],
)
def test_normalize_reads_agy_nested_tool_call(event: str, payload: str, tmp_path: Path):
    from dispatch import normalize

    raw = _AGY_PAYLOADS[payload]
    ctx = normalize("agy", event, raw, tmp_path)
    assert ctx.tool == raw["toolCall"]["name"]
    assert ctx.tool_input == raw["toolCall"]["args"]


def _session_start_parts(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    ctx = HookContext(client="claude", event="SessionStart", session_id="claude-sess")
    result = handlers.session_start(ctx)
    assert result is not None
    return result.inject_text.split("\n\n")


@pytest.fixture
def pointer_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    state = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(state))
    return state


def test_claude_user_prompt_submit_carries_no_session_start_pointer(
    pointer_state: Path, monkeypatch: pytest.MonkeyPatch
):
    from dispatch import normalize

    parts = _session_start_parts(monkeypatch)
    raw = {"session_id": "claude-sess", "prompt": "hello"}
    result = handlers.user_prompt_submit(normalize("claude", "UserPromptSubmit", raw, IDA_HOOKS))
    assert result is None or not set(result.inject_text.split("\n\n")) & set(parts)


def test_agy_session_start_renders_metadata_system_message(monkeypatch: pytest.MonkeyPatch):
    """agy SessionStart produces injectSteps containing systemMessage with version metadata."""
    from dispatch import normalize, render, to_canonical

    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_IMAGE_PLUGINS_VERSION", "v1.0-rc10")

    raw = {
        "conversationId": "agy-sess-123",
        "workspacePaths": ["/workspace"],
        "modelName": "gemini-4-flash",
    }
    assert to_canonical("agy", "SessionStart") == "SessionStart"

    ctx = normalize("agy", "SessionStart", raw, IDA_HOOKS)
    assert ctx.session_id == "agy-sess-123"
    assert ctx.cwd == "/workspace"

    res = handlers.session_start(ctx)
    assert res is not None
    assert "plugins: v1.0-rc10" in res.inject_text
    assert "session: agy-sess-123" in res.inject_text
    assert res.user_text is not None
    assert "plugins: v1.0-rc10" in res.user_text

    rendered = render("agy", "SessionStart", res)
    assert "injectSteps" in rendered
    steps = rendered["injectSteps"]
    assert len(steps) >= 1

    # First step is systemMessage persisting across turns in trajectory
    sys_step = steps[0]
    assert "systemMessage" in sys_step
    assert "systemMessage" in sys_step["systemMessage"]
    sys_text = sys_step["systemMessage"]["systemMessage"]
    assert "plugins: v1.0-rc10" in sys_text
    assert "session: agy-sess-123" in sys_text

    # Additional instructions delivered via ephemeralMessage without retired session_id pointer
    if len(steps) > 1:
        eph_step = steps[1]
        assert "ephemeralMessage" in eph_step
        assert "# Crew Core" in eph_step["ephemeralMessage"]
        assert "Pass active `session_id`" not in eph_step["ephemeralMessage"]


@pytest.mark.parametrize(
    ("client", "manifest_relpath"),
    [
        ("claude", Path(".claude-plugin") / "plugin.json"),
        ("agy", Path("plugin.json")),
    ],
)
def test_session_start_startup_line_carries_plugin_version_from_manifest(
    client: str, manifest_relpath: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """AC1: Startup line carries plugin version resolved from manifest under Claude and agy layouts."""
    from dispatch import normalize, render

    monkeypatch.delenv("AOPS_IMAGE_PLUGINS_VERSION", raising=False)
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")

    plugin_dir = tmp_path / f"plugin-{client}"
    hooks_dir = plugin_dir / "hooks"
    hooks_dir.mkdir(parents=True)

    manifest_file = plugin_dir / manifest_relpath
    manifest_file.parent.mkdir(parents=True, exist_ok=True)
    manifest_file.write_text(json.dumps({"version": "1.2.0"}), encoding="utf-8")

    raw = {
        "session_id": f"sess-{client}-1",
        "conversationId": f"sess-{client}-1",
        "cwd": "/workspace",
    }
    ctx = normalize(client, "SessionStart", raw, hooks_dir)
    res = handlers.session_start(ctx)

    assert res is not None
    startup_line = res.inject_text.splitlines()[0]
    assert "plugins: 1.2.0" in startup_line
    if res.user_text:
        user_startup_line = res.user_text.splitlines()[0]
        assert "plugins: 1.2.0" in user_startup_line

    rendered = render(client, "SessionStart", res)
    if client == "claude":
        assert "plugins: 1.2.0" in rendered["hookSpecificOutput"]["additionalContext"]
        assert "plugins: 1.2.0" in rendered["systemMessage"]
    elif client == "agy":
        sys_text = rendered["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "plugins: 1.2.0" in sys_text


def test_render_agy_formats_system_message_and_ephemeral_message():
    """_render_agy handles user_text as systemMessage and inject_text as ephemeralMessage."""
    from dispatch import Result, render

    # 1. Refusal
    refuse_res = Result(inject_text="Access denied", kind=Kind.REFUSE)
    assert render("agy", "PreToolUse", refuse_res) == {
        "decision": "deny",
        "reason": "Access denied",
    }

    # 2. General advisory without user_text
    advise_res = Result(inject_text="Advisory notice")
    assert render("agy", "PreInvocation", advise_res) == {
        "injectSteps": [{"ephemeralMessage": "Advisory notice"}]
    }

    # 3. General advisory with user_text
    with_user_res = Result(inject_text="Advisory notice", user_text="User notice")
    assert render("agy", "PreInvocation", with_user_res) == {
        "injectSteps": [
            {"systemMessage": {"systemMessage": "User notice"}},
            {"ephemeralMessage": "Advisory notice"},
        ]
    }

    # 4. SessionStart with only inject_text defaults to systemMessage
    start_res = Result(inject_text="Startup welcome")
    assert render("agy", "SessionStart", start_res) == {
        "injectSteps": [{"systemMessage": {"systemMessage": "Startup welcome"}}]
    }


def test_session_start_followed_by_user_prompt_submit_emits_pointer_once(
    pointer_state: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """AC1: crew CORE.md is emitted at SessionStart and not repeated on UserPromptSubmit."""
    from dispatch import normalize

    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")

    conv_id = "agy-once-test-conv"
    start_payload = {
        "conversationId": conv_id,
        "workspacePaths": ["/workspace"],
    }
    start_ctx = normalize("agy", "SessionStart", start_payload, IDA_HOOKS)
    start_res = handlers.session_start(start_ctx)
    assert start_res is not None
    assert "# Crew Core" in start_res.inject_text

    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"type": "SYSTEM_MESSAGE", "content": "started"}) + "\n")

    prompt_payload = {
        "conversationId": conv_id,
        "transcriptPath": str(transcript),
        "prompt": "hello",
    }
    prompt_ctx = normalize("agy", "UserPromptSubmit", prompt_payload, IDA_HOOKS)
    prompt_res = handlers.user_prompt_submit(prompt_ctx)
    if prompt_res is not None:
        assert "# Crew Core" not in prompt_res.inject_text


def test_ida_session_start_omits_retired_pkb_session_pointer(monkeypatch: pytest.MonkeyPatch):
    """Ida SessionStart no longer emits a manual MCP session_id pointer."""
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    ctx = HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-no-pointer",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)
    assert res is not None
    assert "session: sess-no-pointer" in res.inject_text
    assert "Pass active `session_id`" not in res.inject_text


def test_session_start_injects_only_workspace_core_md(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    """AC3: SessionStart injects project-local .agents/CORE.md when present in target workspace."""
    from dispatch import HookContext

    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")

    ws_dir = tmp_path / "target_workspace"
    agents_dir = ws_dir / ".agents"
    agents_dir.mkdir(parents=True)
    ws_core = agents_dir / "CORE.md"
    ws_core.write_text("# Project Local Rules\n\n- Custom workspace rule.", encoding="utf-8")

    ctx_with_core = HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-ws-1",
        cwd=str(ws_dir),
    )
    res_with_core = handlers.session_start(ctx_with_core)
    assert res_with_core is not None
    assert "# Project Local Rules" in res_with_core.inject_text
    assert "- Custom workspace rule." in res_with_core.inject_text

    # Without .agents/CORE.md
    empty_ws = tmp_path / "empty_workspace"
    empty_ws.mkdir()
    ctx_empty = HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-ws-2",
        cwd=str(empty_ws),
    )
    res_empty = handlers.session_start(ctx_empty)
    assert res_empty is not None
    assert "# Project Local Rules" not in res_empty.inject_text


def test_dispatch_normalize_env_session_id_precedence(monkeypatch: pytest.MonkeyPatch):
    """dispatch.normalize prioritizes CLAUDE_CODE_SESSION_ID / CLAUDE_SESSION_ID / ANTIGRAVITY_CONVERSATION_ID over stdin."""
    from dispatch import normalize

    claude_raw = {"session_id": "stdin-claude", "prompt": "hi"}
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "env-cc-1")
    monkeypatch.setenv("CLAUDE_SESSION_ID", "env-c-2")
    assert normalize("claude", "UserPromptSubmit", claude_raw, IDA_HOOKS).session_id == "env-cc-1"

    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID")
    assert normalize("claude", "UserPromptSubmit", claude_raw, IDA_HOOKS).session_id == "env-c-2"

    monkeypatch.delenv("CLAUDE_SESSION_ID")
    assert (
        normalize("claude", "UserPromptSubmit", claude_raw, IDA_HOOKS).session_id == "stdin-claude"
    )

    agy_raw = {"conversationId": "stdin-agy"}
    monkeypatch.setenv("ANTIGRAVITY_CONVERSATION_ID", "env-agy-1")
    assert normalize("agy", "PreToolUse", agy_raw, IDA_HOOKS).session_id == "env-agy-1"

    monkeypatch.delenv("ANTIGRAVITY_CONVERSATION_ID")
    assert normalize("agy", "PreToolUse", agy_raw, IDA_HOOKS).session_id == "stdin-agy"


def test_agy_user_prompt_submit_injects_no_caller_session_line(
    pointer_state: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """No caller_session line reaches the model: its id is the trace root, the same for a top-level
    session launched from another session and for every subagent, so it cannot say who spawned whom."""
    from dispatch import normalize

    tracer_dir = tmp_path / "tracer_state"
    tracer_dir.mkdir(parents=True)
    monkeypatch.setenv("AOPS_TRACER_STATE_DIR", str(tracer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)

    parent_sess = "agy-parent-root-1"
    sub_sess = "agy-subagent-child-1"
    (tracer_dir / f"{sub_sess}.json").write_text(
        json.dumps(
            {
                "phoenix_session_id": f"{parent_sess}/{sub_sess}",
                "parent_session_id": parent_sess,
            }
        ),
        encoding="utf-8",
    )

    # 1. SessionStart runs first and writes .ida.delivered
    start_ctx = normalize(
        "agy",
        "SessionStart",
        {"conversationId": sub_sess, "workspacePaths": ["/workspace"]},
        IDA_HOOKS,
    )
    start_res = handlers.session_start(start_ctx)
    assert start_res is not None
    assert (pointer_state / f"{sub_sess}.ida.delivered").is_file()

    # 2. PreInvocation / UserPromptSubmit carries no caller_session line
    transcript = tmp_path / "sub_transcript.jsonl"
    transcript.write_text(
        json.dumps(
            {
                "step_index": 0,
                "type": "USER_INPUT",
                "content": "<USER_REQUEST>\n<subagent_reminder>invoked by a caller agent</subagent_reminder>\nDo task\n</USER_REQUEST>",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    first_ctx = normalize(
        "agy",
        "UserPromptSubmit",
        {
            "conversationId": sub_sess,
            "invocationNum": 0,
            "transcriptPath": str(transcript),
        },
        IDA_HOOKS,
    )
    first_res = handlers.user_prompt_submit(first_ctx)
    assert first_res is None or "caller_session" not in (first_res.inject_text or "")


def _clear_polecat_session_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "POLECAT_ROLE",
        "AOPS_POLECAT_CONTAINER",
        "POLECAT_TARGET_TASK",
        "POLECAT_TASK",
        "AOPS_TASK_ID",
        "CLAUDE_AGENT_NAME",
        "AGY_AGENT_NAME",
        "AOPS_AGENT_NAME",
        "CLAUDE_ENV_FILE",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.mark.parametrize("mode", ["direct", "proc_agy", "env_agy"])
def test_session_start_omits_ida_core_for_james_polecat_worker(
    mode: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart omits crew CORE.md and .ida.delivered for james workers while keeping workspace CORE.md."""
    import dispatch

    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")

    ws_dir = tmp_path / "workspace"
    (ws_dir / ".agents").mkdir(parents=True)
    (ws_dir / ".agents" / "CORE.md").write_text("# Workspace Core Rules\n", encoding="utf-8")

    if mode == "direct":
        ctx = HookContext(
            client="agy",
            event="SessionStart",
            agent_type="james",
            session_id="s-james-direct",
            cwd=str(ws_dir),
            hooks_dir=IDA_HOOKS,
        )
    elif mode == "proc_agy":
        proc_root = tmp_path / "proc"
        (proc_root / "self").mkdir(parents=True)
        (proc_root / "self" / "stat").write_text("400 (python3) S 300 1 1\n", encoding="utf-8")
        _write_fake_proc_node(proc_root, 52, 1, "agy", ["agy", "--agent", "james"])
        _write_fake_proc_node(proc_root, 300, 52, "sh", ["sh", "-c", "python3"])
        _write_fake_proc_node(proc_root, 400, 300, "python3", ["python3", "dispatch.py"])
        monkeypatch.setattr(dispatch, "_PROC_ROOT", proc_root)
        monkeypatch.setattr(os, "getpid", lambda: 400)
        ctx = dispatch.normalize(
            "agy",
            "SessionStart",
            {"conversationId": "s-james-proc", "workspacePaths": [str(ws_dir)]},
            IDA_HOOKS,
        )
    else:
        monkeypatch.setattr(dispatch, "_PROC_ROOT", tmp_path / "no-proc")
        monkeypatch.setenv("AGY_AGENT_NAME", "james")
        ctx = dispatch.normalize(
            "agy",
            "SessionStart",
            {"conversationId": "s-james-env", "workspacePaths": [str(ws_dir)]},
            IDA_HOOKS,
        )

    assert ctx.agent_type == "james"
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" not in res.inject_text
    assert "# Workspace Core Rules" in res.inject_text
    assert not (pointer_dir / f"{ctx.session_id}.ida.delivered").exists()


@pytest.mark.parametrize("agent_type", ["headless-bare", "pauli"])
def test_session_start_omits_ida_core_for_non_ida_named_agents(
    agent_type: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart omits crew CORE.md and .ida.delivered for non-Ida named agents."""
    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")

    ctx = HookContext(
        client="claude",
        event="SessionStart",
        agent_type=agent_type,
        session_id=f"s-{agent_type}",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" not in res.inject_text
    assert not (pointer_dir / f"s-{agent_type}.ida.delivered").exists()


@pytest.mark.parametrize("agent_type", ["", "ida"])
def test_session_start_omits_ida_core_for_non_crew_polecat_role(
    agent_type: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart omits crew CORE.md when POLECAT_ROLE is a non-crew role such as worker."""
    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    monkeypatch.setenv("POLECAT_ROLE", "worker")

    ctx = HookContext(
        client="claude",
        event="SessionStart",
        agent_type=agent_type,
        session_id=f"s-role-worker-{agent_type or 'empty'}",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" not in res.inject_text
    assert not (pointer_dir / f"{ctx.session_id}.ida.delivered").exists()


@pytest.mark.parametrize(
    ("env_var", "env_val"),
    [
        ("POLECAT_TARGET_TASK", "t1"),
        ("POLECAT_TASK", "t1"),
        ("AOPS_TASK_ID", "t1"),
        ("AOPS_POLECAT_CONTAINER", "1"),
    ],
)
def test_session_start_omits_ida_core_for_unnamed_polecat_task_env(
    env_var: str,
    env_val: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart omits crew CORE.md for unnamed sessions carrying polecat task/container markers."""
    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    monkeypatch.setenv(env_var, env_val)

    ctx = HookContext(
        client="claude",
        event="SessionStart",
        agent_type="",
        session_id=f"s-polecat-env-{env_var}",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" not in res.inject_text
    assert not (pointer_dir / f"{ctx.session_id}.ida.delivered").exists()


@pytest.mark.parametrize(
    ("agent_type", "polecat_role"),
    [
        ("ida", None),
        ("ida:ida", None),
        ("", "crew"),
        ("", None),
    ],
)
def test_session_start_injects_ida_core_for_interactive_ida_and_crew_role(
    agent_type: str,
    polecat_role: str | None,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart injects crew CORE.md and writes .ida.delivered for Ida or crew-role sessions."""
    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    if polecat_role is not None:
        monkeypatch.setenv("POLECAT_ROLE", polecat_role)

    safe_agent = (agent_type or "empty").replace(":", "-")
    ctx = HookContext(
        client="claude",
        event="SessionStart",
        agent_type=agent_type,
        session_id=f"s-ida-allow-{safe_agent}-{polecat_role or 'none'}",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" in res.inject_text
    assert (pointer_dir / f"{ctx.session_id}.ida.delivered").is_file()


def test_session_start_omits_ida_core_for_james_when_polecat_role_is_crew(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """SessionStart omits crew CORE.md when agent_type is non-Ida james even if POLECAT_ROLE=crew."""
    _clear_polecat_session_env(monkeypatch)
    pointer_dir = tmp_path / "session_pointer"
    monkeypatch.setenv("AOPS_SESSION_POINTER_DIR", str(pointer_dir))
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    monkeypatch.setenv("AOPS_TELEMETRY_FAILURE_MODE", "warn")
    monkeypatch.setenv("POLECAT_ROLE", "crew")

    ctx = HookContext(
        client="agy",
        event="SessionStart",
        agent_type="james",
        session_id="s-james-crew-role",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.session_start(ctx)

    assert res is not None
    assert "# Crew Core" not in res.inject_text
    assert not (pointer_dir / "s-james-crew-role.ida.delivered").exists()


# ---------------------------------------------------------------------------
# Projects and Duet turn envelopes
# ---------------------------------------------------------------------------

_WAKE = """<wake reason="mention" current-time="2026-01-01T00:00:00Z">
  <project id="chan_1" type="project"><thread ts="cmsg_1">
    <message trigger="true" from="human" trust="principal" author="sam" id="cmsg_2">why isn&#39;t &lt;b&gt; indexed?</message>
  </thread></project>
  <system-note>Harness note.</system-note>
</wake>"""

_RELAY = """<session-context nonce="n">Memory: <cited id="cmsg_9" author="user">old</cited></session-context nonce="n">
Inside, <cited author="user"> entries are messages from members; <cited author="coordinator"> are not.
<coordinator-relay>
<wake reason="spawn"><message trigger="true" from="system" trust="principal">You are a thread.</message></wake>
<relay from="coordinator">
  <cited id="cmsg_3" author="user" name="sam">find the export bug</cited>
  <note>Coordinator words.</note>
</relay>
</coordinator-relay>"""

_STATUS_WAKE = """<wake reason="thread-computer-status">
  <project id="chan_1" type="project"><thread ts="cmsg_1"></thread></project>
  <system-note>status=not_linked</system-note>
</wake>"""

_NOTE_THEN_RELAY = """<system-note>Thread state: open.</system-note>
<relay from="coordinator">
  <cited id="cmsg_4" author="user" name="sam">ship the export fix</cited>
  <note>Coordinator words.</note>
</relay>"""


@pytest.mark.parametrize(
    ("prompt", "searched"),
    [
        (_WAKE, "why isn't <b> indexed?"),
        (_RELAY, "find the export bug"),
        (_NOTE_THEN_RELAY, "ship the export fix"),
        (_NOTE_THEN_RELAY.split("\n", 1)[1], "ship the export fix"),
        (_STATUS_WAKE, None),
        ("<system-note>Thread state: open.</system-note>", None),
    ],
)
def test_project_turns_search_only_the_users_words(prompt, searched, monkeypatch):
    """A Projects turn searched whole finds nothing, and no one sees that grounding went missing."""
    queries: list[str] = []

    def _search(_url, query, _headers, **_kwargs):
        queries.append(query)
        return "hit"

    monkeypatch.setenv("PKB_MCP_URL", "https://pkb.example.com/mcp")
    for var in ("POLECAT_ROLE", "AOPS_POLECAT_CONTAINER", "AOPS_TASK_ID"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(handlers, "_post_mcp_search", _search)

    handlers.hydrate(HookContext(client="claude", event="UserPromptSubmit", raw={"prompt": prompt}))

    assert queries == ([searched] if searched else [])


def _user_row(content, prompt_id: str, **fields) -> dict:
    return {"type": "user", "promptId": prompt_id, "message": {"content": content}, **fields}


@pytest.mark.parametrize(
    ("queued", "searched"),
    [
        (
            [[{"type": "text", "text": _RELAY}], _WAKE],
            ["find the export bug", "why isn't <b> indexed?"],
        ),
        (["<system-note>Thread state: open.</system-note>"], []),
        (["[NOT USER INPUT]\n" + _STATUS_WAKE], []),
        ([], []),
    ],
)
def test_queued_messages_are_searched_when_a_notice_arrives_last(
    queued, searched, tmp_path, monkeypatch
):
    """The hook is called for the last queued message only, so the user's own go unsearched."""
    queries: list[str] = []

    def _search(_url, query, _headers, **_kwargs):
        queries.append(query)
        return "hit"

    monkeypatch.setenv("PKB_MCP_URL", "https://pkb.example.com/mcp")
    for var in ("POLECAT_ROLE", "AOPS_POLECAT_CONTAINER", "AOPS_TASK_ID"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(handlers, "_post_mcp_search", _search)
    rows = [
        _user_row(_WAKE.replace("indexed", "answered already"), "p0", queueTranscriptOnly=True),
        _user_row(_STATUS_WAKE, "p1"),
        {"type": "assistant", "message": {"content": []}},
        *(
            _user_row(c, f"q{i}", queueTranscriptOnly=True, isMeta=c != _WAKE)
            for i, c in enumerate(queued)
        ),
        {"type": "attachment"},
        ["not an object"],
    ]
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("\n".join(map(json.dumps, rows)) + "\n", encoding="utf-8")

    raw = {"prompt": _STATUS_WAKE, "prompt_id": "p2", "transcript_path": str(transcript)}
    handlers.hydrate(HookContext(client="claude", event="UserPromptSubmit", raw=raw))

    assert sorted(queries) == searched


@pytest.mark.parametrize(
    "long_result", ["LONG " * 1600, TimeoutError("no answer")], ids=["long", "timeout"]
)
def test_one_messages_search_never_hides_anothers_result(long_result, tmp_path, monkeypatch):
    """A long or failed result for one queued message must not cost the others theirs."""

    def _search(_url, query, _headers, **_kwargs):
        if query != "long paste":
            return "SHORT HIT"
        if isinstance(long_result, Exception):
            raise long_result
        return long_result

    monkeypatch.setenv("PKB_MCP_URL", "https://pkb.example.com/mcp")
    for var in ("POLECAT_ROLE", "AOPS_POLECAT_CONTAINER", "AOPS_TASK_ID"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(handlers, "_post_mcp_search", _search)
    transcript = tmp_path / "session.jsonl"
    queued = _user_row("long paste", "q0", queueTranscriptOnly=True)
    transcript.write_text(json.dumps(queued) + "\n", encoding="utf-8")

    raw = {"prompt": "short ask", "prompt_id": "p1", "transcript_path": str(transcript)}
    result = handlers.hydrate(HookContext(client="claude", event="UserPromptSubmit", raw=raw))

    assert result is not None
    assert "SHORT HIT" in result.inject_text
    assert ("LONG" in result.inject_text) == isinstance(long_result, str)
    assert ("failed with TimeoutError" in result.inject_text) == (not isinstance(long_result, str))
