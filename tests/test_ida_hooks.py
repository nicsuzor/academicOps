"""Tests for ida hooks (hearsay, honesty) and the crew session hooks they run beside.

ida owns the hearsay gate and the premise-check pointer. crew owns session
metadata, the PKB pointer, PKB prompt grounding, and agent-name matching.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
IDA_HOOKS = REPO_ROOT / "plugins" / "ida" / "hooks"

if str(IDA_HOOKS) not in sys.path:
    sys.path.insert(0, str(IDA_HOOKS))

import importlib.util

handlers_spec = importlib.util.spec_from_file_location("ida_handlers", IDA_HOOKS / "handlers.py")
assert handlers_spec is not None and handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(handlers_spec)
handlers_spec.loader.exec_module(handlers)

import hearsay_gate  # type: ignore[import-not-found]

CREW_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"
crew_spec = importlib.util.spec_from_file_location(
    "ida_tests_crew_handlers", CREW_HOOKS / "handlers.py"
)
assert crew_spec is not None and crew_spec.loader is not None
crew_handlers = importlib.util.module_from_spec(crew_spec)
sys.modules["ida_tests_crew_handlers"] = crew_handlers
crew_spec.loader.exec_module(crew_handlers)

from dispatch import HookContext, Kind, load_message_pair  # type: ignore[import-not-found]


@pytest.fixture
def staged_hooks(tmp_path: Path) -> Path:
    """A plugin hooks/ directory assembled with dispatch.py and handlers.py."""
    hooks = tmp_path / "hooks"
    shutil.copytree(IDA_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks


# ---------------------------------------------------------------------------
# 1. Hearsay hook on UserPromptSubmit for Ida
# ---------------------------------------------------------------------------


_PEER_REPORT = '<cross-session-message from="twin-a">PR #12 merged</cross-session-message>'
_USER_MESSAGE = '<channel source="plugin:telegram:telegram" user="tester">ship it</channel>'


@pytest.mark.parametrize("agent", ["ida:ida", "sara:sara"])
def test_hearsay_fires_on_a_peer_report(agent):
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type=agent,
        session_id="s-ida-1",
        hooks_dir=IDA_HOOKS,
        raw={"prompt": _PEER_REPORT},
    )
    res = handlers.rule_against_hearsay(ctx)
    assert res is not None
    assert res.kind is Kind.ADVISE
    expected_inject, expected_user = load_message_pair(IDA_HOOKS, "hearsay")
    assert res.inject_text == expected_inject
    assert res.user_text == expected_user


@pytest.mark.parametrize("agent", ["ida:ida", "sara:sara", "sara"])
@pytest.mark.parametrize("bg_val", [None, False, "false"])
def test_hearsay_fires_on_foreground_subagent_post_tool_use(agent, bg_val):
    tool_input = {"description": "foreground subagent"}
    if bg_val is not None:
        tool_input["run_in_background"] = bg_val
    ctx = HookContext(
        client="claude",
        event="PostToolUse",
        tool="Agent",
        agent_type=agent,
        session_id="s-ida-fg",
        hooks_dir=IDA_HOOKS,
        raw={
            "tool_input": tool_input,
            "tool_response": {"status": "completed", "content": [{"type": "text", "text": "X"}]},
        },
    )
    res = handlers.rule_against_hearsay(ctx)
    assert res is not None
    assert res.kind is Kind.ADVISE
    expected_inject, expected_user = load_message_pair(IDA_HOOKS, "hearsay")
    assert res.inject_text == expected_inject
    assert res.user_text == expected_user


@pytest.mark.parametrize("bg_val", [None, True, "true", "1", "yes"])
def test_hearsay_does_not_fire_on_background_subagent_post_tool_use(bg_val):
    tool_input = {"description": "bg subagent"}
    if bg_val is not None:
        tool_input["run_in_background"] = bg_val
    ctx = HookContext(
        client="claude",
        event="PostToolUse",
        tool="Agent",
        agent_type="ida:ida",
        session_id="s-ida-bg",
        hooks_dir=IDA_HOOKS,
        raw={
            "tool_input": tool_input,
            "tool_response": {"isAsync": True, "status": "async_launched", "agentId": "a1"},
        },
    )
    assert handlers.rule_against_hearsay(ctx) is None


@pytest.mark.parametrize("prompt", [_USER_MESSAGE, "what's next?"])
def test_hearsay_does_not_fire_on_the_users_own_messages(prompt):
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type="ida:ida",
        session_id="s-ida-2",
        hooks_dir=IDA_HOOKS,
        raw={"prompt": prompt},
    )
    assert handlers.rule_against_hearsay(ctx) is None


def test_hearsay_fires_for_all_agents():
    """Hearsay fires uniformly on peer reports across all agents without persona distinction."""
    for agent in ("aops:james", "james", "worker", "pauli", "rbg"):
        ctx = HookContext(
            client="claude",
            event="UserPromptSubmit",
            agent_type=agent,
            session_id=f"s-other-{agent}",
            hooks_dir=IDA_HOOKS,
            raw={"prompt": _PEER_REPORT},
        )
        res = handlers.rule_against_hearsay(ctx)
        assert res is not None, f"hearsay should fire for agent {agent}"
        assert res.kind is Kind.ADVISE


# ---------------------------------------------------------------------------
# 2. Honesty hook on Stop for all agents (blocking once)
# ---------------------------------------------------------------------------


def test_is_ida_variants():
    from dispatch import HookContext

    for valid_agent in ("ida", "ida:ida", "plugin:ida", "ida-prime", "ida_prime"):
        ctx = HookContext(client="claude", event="Stop", agent_type=valid_agent)
        assert crew_handlers._is_ida(ctx) is True, f"failed for {valid_agent}"
        assert crew_handlers.is_ida(ctx) is True, f"failed for {valid_agent}"
        assert crew_handlers.is_agent(ctx, "ida") is True, f"failed for {valid_agent}"

    for invalid_agent in ("aops:james", "james", "pauli", "marsha", "rbg", "ida:custom", ""):
        ctx = HookContext(client="claude", event="Stop", agent_type=invalid_agent)
        assert crew_handlers._is_ida(ctx) is False, f"falsely matched for {invalid_agent}"
        assert crew_handlers.is_ida(ctx) is False, f"falsely matched for {invalid_agent}"


def test_is_agent_variants():
    from dispatch import HookContext

    for valid_james in (
        "james",
        "aops:james",
        "james:james",
        "james-prime",
        "james_prime",
        "plugin:james",
    ):
        ctx = HookContext(client="claude", event="Stop", agent_type=valid_james)
        assert crew_handlers.is_agent(ctx, "james") is True, f"failed for {valid_james}"
        assert crew_handlers.is_agent(ctx, "ida", "james") is True, (
            f"failed for multi target {valid_james}"
        )
        assert crew_handlers.is_ida(ctx, "james") is True, (
            f"failed for is_ida extra target {valid_james}"
        )

    # Also string directly and None handling
    assert crew_handlers.is_agent("aops:james", "james") is True
    assert crew_handlers.is_agent("ida", "ida") is True
    assert crew_handlers.is_agent(None, "ida") is False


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
    with patch.object(crew_handlers, "_run_pkb_search") as mock_search:
        assert crew_handlers.search_the_pkb(ctx) is None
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
    from dispatch import Kind, Result, _merge

    r1 = Result("first reason", "user 1", Kind.REFUSE)
    r2 = Result("second reason", "user 2", Kind.REFUSE)
    merged = _merge([r1, r2])
    assert merged is not None
    assert merged.kind is Kind.REFUSE
    assert "first reason\n\nsecond reason" == merged.inject_text
    assert "user 1 user 2" == merged.user_text


def test_merge_combines_multiple_advisories():
    from dispatch import Kind, Result, _merge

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
def test_user_messages_get_pkb_hydration_and_no_hearsay_or_gate(prompt, expected_query):
    import premise_check_gate as pcg

    session_id = f"s-test-user-{abs(hash(prompt))}"
    pcg.clear_state(session_id)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type="ida:ida",
        session_id=session_id,
        hooks_dir=IDA_HOOKS,
        cwd="/workspace",
        raw={"prompt": prompt},
    )

    with patch.object(
        crew_handlers, "_run_pkb_search", return_value="1. Match in pkb"
    ) as mock_search:
        # 1. PKB search runs with the unwrapped query
        search_res = crew_handlers.search_the_pkb(ctx)
        mock_search.assert_called_once_with(expected_query, cwd="/workspace", session_id=session_id)
        assert search_res is not None
        assert "<academicOps PKB search results>" in search_res.inject_text

        # 2. Honesty and Hearsay do not fire on user messages
        assert handlers.honesty_on_peer_message(ctx) is None
        hearsay_res = handlers.rule_against_hearsay(ctx)
        assert hearsay_res is None

        # 3. Gate is not armed
        handlers.premise_check_arm(ctx)
        assert pcg.is_armed(session_id) is False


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
def test_agent_messages_get_hearsay_and_arm_gate_without_hydration(peer_prompt):
    import premise_check_gate as pcg

    session_id = f"s-test-peer-{abs(hash(peer_prompt))}"
    pcg.clear_state(session_id)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        agent_type="ida:ida",
        session_id=session_id,
        hooks_dir=IDA_HOOKS,
        cwd="/workspace",
        raw={"prompt": peer_prompt},
    )

    with patch.object(crew_handlers, "_run_pkb_search", return_value="1. note") as mock_search:
        # 1. Hydration skips peer/agent/handback/task envelopes
        search_res = crew_handlers.search_the_pkb(ctx)
        mock_search.assert_not_called()
        assert search_res is None

        # 2. Honesty does not fire on receiving a peer report (it fires on SubagentStart)
        assert handlers.honest_output(ctx) is None

        # 3. Hearsay fires on receiving a peer report
        hearsay_res = handlers.rule_against_hearsay(ctx)
        assert hearsay_res is not None
        expected_hearsay, _ = load_message_pair(IDA_HOOKS, "hearsay")
        assert hearsay_res.inject_text == expected_hearsay

        # 4. Gate arms
        handlers.premise_check_arm(ctx)
        assert pcg.is_armed(session_id) is True


@pytest.mark.parametrize(
    "agent", ["ida:ida", "sara:sara", "aops:james", "worker", "pauli", "marsha", "rbg", ""]
)
def test_honest_output_fires_on_subagent_start_for_all_agents(agent: str):
    """When a subagent starts on SubagentStart, honesty.md fires for all agents."""
    ctx = HookContext(
        client="claude",
        event="SubagentStart",
        agent_type=agent,
        hooks_dir=IDA_HOOKS,
        raw={"agent_id": "sub-1", "agent_type": agent},
    )
    res = handlers.honest_output(ctx)
    assert res is not None
    expected_inject, expected_user = load_message_pair(IDA_HOOKS, "honesty")
    assert res.inject_text == expected_inject
    assert res.user_text == expected_user


@pytest.mark.integration
@pytest.mark.parametrize("agent", ["ida:ida", "aops:james", "worker"])
def test_dispatch_honesty_reaches_all_agents_on_subagent_start(staged_hooks: Path, agent: str):
    """End-to-end dispatch confirms honesty.md is returned on SubagentStart."""
    payload = {
        "hook_event_name": "SubagentStart",
        "agent_type": agent,
        "agent_id": f"sub-{agent}",
        "session_id": f"s-sub-{agent}",
    }
    proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "claude", "SubagentStart"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    expected_honesty, _ = load_message_pair(staged_hooks, "honesty")
    assert expected_honesty in data["hookSpecificOutput"]["additionalContext"]


@pytest.mark.integration
@pytest.mark.parametrize(
    ("client", "wire_event", "agent"),
    [("claude", "UserPromptSubmit", "ida:ida"), ("agy", "PreInvocation", "ida")],
)
def test_dispatch_peer_report_carries_hearsay_reminder(
    staged_hooks: Path, tmp_path: Path, client: str, wire_event: str, agent: str
):
    """End-to-end dispatch: a peer report reaches the agent with the hearsay reminder."""
    env = dict(os.environ)
    env["AOPS_PREMISE_GATE_DIR"] = str(tmp_path / "gate")
    env["AOPS_SESSION_POINTER_DIR"] = str(tmp_path / "ptr")
    proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), client, wire_event],
        input=json.dumps(
            {
                "hook_event_name": wire_event,
                "agent_type": agent,
                "prompt": '<cross-session-message from="twin-a">survey release</cross-session-message>',
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    expected_inject, _ = load_message_pair(staged_hooks, "hearsay")
    assert expected_inject
    if client == "claude":
        specific = data["hookSpecificOutput"]
        assert specific["hookEventName"] == "UserPromptSubmit"
        assert expected_inject in specific["additionalContext"]
    else:
        steps = data["injectSteps"]
        assert any(expected_inject in step.get("ephemeralMessage", "") for step in steps)


@pytest.mark.integration
def test_peer_message_prompt_yields_single_user_prompt_submit_output(
    staged_hooks: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """Replaying a peer-message prompt yields one UserPromptSubmit output carrying both the reminder and the gate notice, and no empty output."""
    import os

    gate_dir = tmp_path / "gate"
    gate_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["AOPS_PREMISE_GATE_DIR"] = str(gate_dir)

    sara_checkin_prompt = (
        '<cross-session-message from="uds:/tmp/cc-socks/118.sock" from-name="sara-1015-1338" from-mode="prompting">\n'
        "Check-in ~22:0xZ: both reviews of the observability spec PR approve it. https://github.com/nicsuzor/academicOps/pull/2938 (to dev) now waits only on merge.\n\n"
        "- **Alignment, aops_01ea867b (done):** PASS. US-1 at `specs/observability/observability.md:12-20` (AC-1.1–1.5) covers tonight's thread: how /reify composed tasks, how workers ran them, how supervisors received reports and caught mistakes, and pivots from session.id and verdict.id.\n"
        "- **Rules, aops_0bd385f0 (done):** APPROVE, posted on the PR at https://github.com/nicsuzor/academicOps/pull/2938#issuecomment-6202742967. The PR adds 109 lines and deletes 430, a net cut of 321. The spec has no links, implementation names or personal names. All 3 CI checks pass.\n"
        "- **Still running, 8 polecats:** dotfiles_c782766f, aops_59789df6, dotfiles_f2046116, aops_5c58fe03, aops_4e8bf75c, dotfiles_4ef13887, aops_3ffd32e4, aops_40ad3d18. None has released.\n"
        "- **Unacknowledged requests:** none. Pauli answered all six of tonight's reify requests.\n\n"
        "```argdown\n"
        "===\n"
        "title: Sara check-in ~22:00Z\n"
        "author: sara\n"
        "date: 2026-10-15\n"
        "abstract: Both reviews of PR #2938 pass; eight polecats running; no unacknowledged requests.\n"
        "granularity:\n"
        "  level: micro\n"
        '  floor: "Accept task-record verdicts with pointers and container listings as leaf nodes."\n'
        "model:\n"
        "  mode: strict\n"
        "===\n\n"
        "[Outcome]: PR academicOps#2938 has passed its alignment and rules reviews and awaits merge; eight tasks are still running; no peer request is unacknowledged.\n\n"
        "<Checkin>: Released review records and the container list establish the state.\n\n"
        '(1) [Alignment]: aops_01ea867b `status: done`, "Verdict: PASS (APPROVE) on PR #2938", US-1 at `observability.md:12-20`. {basis: "reported-by", pointer: "pkb aops_01ea867b released 2026-10-15T21:39:35Z"}\n'
        '(2) [Rules]: aops_0bd385f0 `status: done`, review posted `issuecomment-6202742967`, "APPROVE", CI `Lint/Type Check/Pytest: SUCCESS`. {basis: "reported-by", pointer: "pkb aops_0bd385f0 released 2026-10-15T21:35:43Z"}\n'
        '-- Form check: each verdict cites PR lines and acceptance items, so both reviews pass and the PR awaits merge only {uses: [1, 2], basis: "theory", pointer: "premise-check"} --\n'
        "(3) [PR ready]\n"
        '(4) [Running]: polecat_list_containers shows 8 task containers `running`, and every matching task is `in_progress`. {basis: "observed", pointer: "polecat_list_containers all:true"}\n'
        '-- Roll-up {uses: [3, 4], basis: "theory", pointer: "Sara: Status"} --\n'
        "(5) [Outcome]\n"
        "```\n"
        "</cross-session-message>"
    )
    payload = {
        "hook_event_name": "UserPromptSubmit",
        "agent_type": "ida:ida",
        "session_id": "ff3bf890-046e-4d33-bc94-a4e33ac70e43",
        "prompt": sara_checkin_prompt,
    }
    proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "claude", "UserPromptSubmit"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert "systemMessage" not in data
    additional_context = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    assert "Premise-check gate armed by claim-59204fc6." in additional_context


@pytest.mark.integration
def test_premise_gate_outputs_match_hydration_agent_only_format_on_claude_and_agy(
    staged_hooks: Path, tmp_path: Path
):
    """Premise-check gate emits agent-only JSON without user-facing systemMessage across Claude Code and agy."""
    import os

    gate_dir = tmp_path / "gate"
    ptr_dir = tmp_path / "ptr"
    tracer_dir = tmp_path / "tracer"
    gate_dir.mkdir(parents=True, exist_ok=True)
    ptr_dir.mkdir(parents=True, exist_ok=True)
    tracer_dir.mkdir(parents=True, exist_ok=True)

    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("OTEL_", "GENAI_", "BETA_TRACING_")) and k != "PKB_MCP_URL"
    }
    env.update(
        {
            "HOME": str(tmp_path),
            "AOPS_PREMISE_GATE_DIR": str(gate_dir),
            "AOPS_SESSION_POINTER_DIR": str(ptr_dir),
            "AOPS_TRACER_STATE_DIR": str(tracer_dir),
        }
    )

    # 1. Claude Code UserPromptSubmit (arm) -> matches search_the_pkb shape (hookSpecificOutput, no systemMessage)
    claude_sid = "sess-parity-claude"
    peer_prompt = '<cross-session-message from="twin-a" id="claim-parity-1">Checked.\n```argdown\n(1) p -- src\n-- w --\n(2) c\n```\n</cross-session-message>'
    arm_proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "claude", "UserPromptSubmit"],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "session_id": claude_sid,
                "prompt": peer_prompt,
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert arm_proc.returncode == 0, arm_proc.stderr
    arm_data = json.loads(arm_proc.stdout)
    assert "systemMessage" not in arm_data
    assert arm_data["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"
    assert "claim-parity-1" in arm_data["hookSpecificOutput"]["additionalContext"]

    # 2. Claude Code PreToolUse (refuse Dump) -> permissionDecision deny, no systemMessage, tool-specific action_desc
    refuse_proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "claude", "PreToolUse"],
        input=json.dumps(
            {
                "hook_event_name": "PreToolUse",
                "agent_type": "ida:ida",
                "session_id": claude_sid,
                "tool_name": "Dump",
                "tool_input": {},
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert refuse_proc.returncode == 0, refuse_proc.stderr
    refuse_data = json.loads(refuse_proc.stdout)
    assert "systemMessage" not in refuse_data
    assert refuse_data["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert (
        "blocks handing over the session;"
        in refuse_data["hookSpecificOutput"]["permissionDecisionReason"]
    )

    # 3. Claude Code Stop (block) -> decision block, no systemMessage
    stop_proc = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "claude", "Stop"],
        input=json.dumps(
            {
                "hook_event_name": "Stop",
                "agent_type": "ida:ida",
                "session_id": claude_sid,
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert stop_proc.returncode == 0, stop_proc.stderr
    stop_data = json.loads(stop_proc.stdout)
    assert "systemMessage" not in stop_data
    assert stop_data["decision"] == "block"
    assert "blocks finishing the task or contacting the user/teammates;" in stop_data["reason"]

    # 4. agy PreInvocation (arm) -> injectSteps ephemeralMessage only, zero systemMessage
    agy_sid = "sess-parity-agy"
    transcript = tmp_path / "agy_transcript.jsonl"
    transcript.write_text(
        json.dumps(
            {
                "step_index": 0,
                "type": "SYSTEM_MESSAGE",
                "content": (
                    "[Message] timestamp=2026-11-23T00:00:00Z sender=peer-uuid-parity "
                    "priority=MESSAGE_PRIORITY_HIGH content=Report ready."
                ),
            }
        )
        + "\n",
        encoding="utf-8",
    )
    agy_arm = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "agy", "PreInvocation"],
        input=json.dumps(
            {
                "conversationId": agy_sid,
                "invocationNum": 0,
                "transcriptPath": str(transcript),
                "workspacePaths": [str(tmp_path)],
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert agy_arm.returncode == 0, agy_arm.stderr
    agy_arm_data = json.loads(agy_arm.stdout)
    steps = agy_arm_data.get("injectSteps", [])
    assert steps and all("systemMessage" not in step for step in steps)
    assert any("Premise-check gate armed by" in step.get("ephemeralMessage", "") for step in steps)

    # 5. agy PreToolUse (refuse AskUserQuestion) -> decision deny, zero systemMessage
    agy_refuse = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "agy", "PreToolUse"],
        input=json.dumps(
            {
                "conversationId": agy_sid,
                "toolCall": {"name": "AskUserQuestion", "args": {}},
                "workspacePaths": [str(tmp_path)],
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert agy_refuse.returncode == 0, agy_refuse.stderr
    agy_refuse_data = json.loads(agy_refuse.stdout)
    assert "systemMessage" not in agy_refuse_data
    assert agy_refuse_data["decision"] == "deny"
    assert "blocks asking the user a question;" in agy_refuse_data["reason"]

    # 6. agy Stop (block degrades to advisory) -> ephemeralMessage only, zero systemMessage
    agy_stop = subprocess.run(
        [sys.executable, str(staged_hooks / "dispatch.py"), "agy", "Stop"],
        input=json.dumps(
            {
                "conversationId": agy_sid,
                "workspacePaths": [str(tmp_path)],
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert agy_stop.returncode == 0, agy_stop.stderr
    agy_stop_data = json.loads(agy_stop.stdout)
    stop_steps = agy_stop_data.get("injectSteps", [])
    assert stop_steps and all("systemMessage" not in step for step in stop_steps)
    assert any(
        "blocks finishing the task or contacting the user/teammates;"
        in step.get("ephemeralMessage", "")
        for step in stop_steps
    )


def test_session_start_raises_when_pkb_mcp_url_unset(monkeypatch: pytest.MonkeyPatch):
    """SessionStart fails loudly when PKB_MCP_URL is unset (no guessing, no fallback)."""
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    ctx = HookContext(
        client="claude",
        event="SessionStart",
        session_id="s-pkb-test",
        hooks_dir=CREW_HOOKS,
    )
    with pytest.raises(RuntimeError, match="PKB_MCP_URL"):
        crew_handlers.session_start(ctx)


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


def test_agy_first_pre_invocation_delivers_the_session_start_pointer_once(
    pointer_state: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    from dispatch import normalize

    parts = _session_start_parts(monkeypatch)
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"type": "SYSTEM_MESSAGE", "content": "started"}) + "\n")

    payload = dict(_AGY_PAYLOADS["pre_invocation_first"], transcriptPath=str(transcript))
    first = handlers.user_prompt_submit(normalize("agy", "UserPromptSubmit", payload, IDA_HOOKS))
    assert first is not None
    assert first.inject_text in parts

    for later in ("pre_invocation_later", "pre_invocation_next_turn"):
        payload_later = dict(_AGY_PAYLOADS[later], transcriptPath=str(transcript))
        ctx = normalize("agy", "UserPromptSubmit", payload_later, IDA_HOOKS)
        assert handlers.user_prompt_submit(ctx) is None


def test_agy_pointer_is_per_conversation(pointer_state: Path, tmp_path: Path):
    from dispatch import normalize

    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"type": "SYSTEM_MESSAGE", "content": "started"}) + "\n")

    one = dict(_AGY_PAYLOADS["pre_invocation_first"], transcriptPath=str(transcript))
    other = dict(one, conversationId="agy-conv-2")
    assert handlers.user_prompt_submit(normalize("agy", "UserPromptSubmit", one, IDA_HOOKS))
    assert handlers.user_prompt_submit(normalize("agy", "UserPromptSubmit", other, IDA_HOOKS))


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

    ctx = normalize("agy", "SessionStart", raw, CREW_HOOKS)
    assert ctx.session_id == "agy-sess-123"
    assert ctx.cwd == "/workspace"

    res = crew_handlers.session_start(ctx)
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
        assert "# crew plugin" in eph_step["ephemeralMessage"]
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
    res = crew_handlers.session_start(ctx)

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
    from dispatch import Kind, Result, render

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


@pytest.mark.parametrize(
    ("plugin", "hooks_dir", "pointer_name"),
    [
        (handlers, IDA_HOOKS, "PREMISE_CHECK_POINTER"),
    ],
    ids=["ida"],
)
def test_session_start_followed_by_user_prompt_submit_emits_pointer_once(
    plugin,
    hooks_dir: Path,
    pointer_name: str,
    pointer_state: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """AC1: ida's premise-check pointer is emitted at SessionStart and not repeated on UserPromptSubmit."""
    from dispatch import normalize

    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    pointer = getattr(plugin, pointer_name)

    conv_id = "agy-once-test-conv"
    start_payload = {
        "conversationId": conv_id,
        "workspacePaths": ["/workspace"],
    }
    start_ctx = normalize("agy", "SessionStart", start_payload, hooks_dir)
    start_res = plugin.session_start(start_ctx)
    assert start_res is not None
    assert pointer in start_res.inject_text

    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps({"type": "SYSTEM_MESSAGE", "content": "started"}) + "\n")

    prompt_payload = {
        "conversationId": conv_id,
        "transcriptPath": str(transcript),
        "prompt": "hello",
    }
    prompt_ctx = normalize("agy", "UserPromptSubmit", prompt_payload, hooks_dir)
    prompt_res = plugin.user_prompt_submit(prompt_ctx)
    if prompt_res is not None:
        assert pointer not in prompt_res.inject_text


def test_crew_session_start_omits_retired_pkb_session_pointer(monkeypatch: pytest.MonkeyPatch):
    """Crew SessionStart no longer emits a manual MCP session_id pointer."""
    monkeypatch.delenv("CLAUDE_ENV_FILE", raising=False)
    monkeypatch.setenv("PKB_MCP_URL", "http://localhost:8000")
    ctx = HookContext(
        client="claude",
        event="SessionStart",
        session_id="sess-no-pointer",
        hooks_dir=CREW_HOOKS,
    )
    res = crew_handlers.session_start(ctx)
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
    res_with_core = crew_handlers.session_start(ctx_with_core)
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
    res_empty = crew_handlers.session_start(ctx_empty)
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


@pytest.mark.parametrize(
    "tool_name",
    [
        "mcp__chat__post_message",
        "mcp__chat__edit_message",
        "mcp__chat__request_decision",
        "mcp__hearthbot__post_message",
        "mcp__hearthbot__post_widget",
        "mcp__plugin_ida-telegram_telegram__reply",
        "mcp__plugin_ida-telegram_telegram__send_message",
        "mcp__plugin_ida-telegram_telegram__send_rich_message",
        "mcp__plugin_ida-telegram_telegram__send_widget",
        "mcp__plugin_ida-telegram_telegram__send_poll",
        "mcp__plugin_ida-telegram_telegram__send_photo",
        "mcp__plugin_ida-telegram_telegram__ask_user",
        "mcp__hearthbot__post_message",
        "mcp__hearthbot__post_widget",
        "mcp__discord__post_message",
        "mcp__custom_surface__send_reply",
        "mcp__newsurface__send_message",
        "telegram_reply",
        "telegram_send_message",
        "telegram_send_rich_message",
        "discord_reply",
        "discord_send_message",
        "AskUserQuestion",
        "AskQuestion",
        "ask_user_question",
        "ask_question",
        "ask_user",
        "reply",
    ],
)
def test_is_user_facing_tool_matches_surfaces_without_app_list(tool_name: str):
    """Surface-neutral rule matches Claude project, Telegram, Discord, console, and new MCP surfaces."""
    assert hearsay_gate.is_user_facing_tool(tool_name) is True
    assert hearsay_gate.is_channel_reply_tool(tool_name) is True
    assert hearsay_gate._is_blocked_tool(tool_name) is True


@pytest.mark.parametrize(
    "tool_name",
    [
        "",
        "SendMessage",
        "send_message",
        "mcp__services__send_message",
        "mcp__plugin_aops_services__send_message",
        "mcp__claude-code-remote__send_message",
        "mcp__claude-code-remote__send_later",
        "mcp__hearthbot__message_coordinator",
        "mcp__github__add_reply_to_pull_request_comment",
        "SubagentHandback",
        "subagent_handback",
        "invoke_subagent",
        "Agent",
        "Task",
        "Dump",
        "dump",
        "pkb_create",
        "run_command",
        "read_file",
        "mcp__plugin_ida-telegram_telegram__react",
        "mcp__plugin_ida-telegram_telegram__download_attachment",
    ],
)
def test_is_user_facing_tool_excludes_internal_and_agent_tools(tool_name: str):
    """Inter-agent messaging, subagent dispatch, and non-send tools never trigger user send checks."""
    assert hearsay_gate.is_user_facing_tool(tool_name) is False


@pytest.mark.parametrize(
    "tool_name",
    [
        "send_message",
        "SendMessage",
        "mcp__services__send_message",
        "mcp__plugin_aops_services__send_message",
        "mcp__claude-code-remote__send_message",
    ],
)
def test_agent_to_agent_sends_remain_gated_without_user_reminder(tool_name: str):
    """Agent-to-agent send_message tools stay gated by _GATED_TOOLS without user-send reminders."""
    assert hearsay_gate._is_blocked_tool(tool_name) is True
    assert hearsay_gate.is_user_facing_tool(tool_name) is False


@pytest.mark.parametrize(
    "tool_name",
    [
        "mcp__chat__post_message",
        "mcp__chat__edit_message",
        "mcp__chat__request_decision",
        "mcp__plugin_ida-telegram_telegram__reply",
        "mcp__plugin_ida-telegram_telegram__send_rich_message",
        "mcp__hearthbot__post_message",
        "AskUserQuestion",
        "ask_question",
    ],
)
def test_user_send_check_reminds_without_blocking_on_pre_tool_use(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, tool_name: str
):
    """H1 pre-send reminder returns Kind.ADVISE with all four draft checks and never blocks."""
    from dispatch import HookContext, Kind

    monkeypatch.setenv("AOPS_PREMISE_CHECK_DIR", str(tmp_path / "gate"))
    ctx = HookContext(
        client="claude",
        event="PreToolUse",
        tool=tool_name,
        session_id="s-send-check-1",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.pre_tool(ctx)
    assert res is not None
    assert res.kind is Kind.ADVISE
    assert "check, confirm, review, or notice" in res.inject_text
    assert "contradict" in res.inject_text
    assert "sets in motion" in res.inject_text
    assert "supporting premises" in res.inject_text


def test_user_send_check_skips_non_user_facing_tools_and_other_events(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    """Non-user-facing tools and non-PreToolUse events emit no send-check reminder."""
    from dispatch import HookContext

    monkeypatch.setenv("AOPS_PREMISE_CHECK_DIR", str(tmp_path / "gate"))
    for tool_name in ("send_message", "SendMessage", "read_file"):
        ctx = HookContext(
            client="claude",
            event="PreToolUse",
            tool=tool_name,
            session_id="s-send-check-2",
            hooks_dir=IDA_HOOKS,
        )
        assert handlers.pre_tool(ctx) is None

    post_ctx = HookContext(
        client="claude",
        event="PostToolUse",
        tool="mcp__chat__post_message",
        session_id="s-send-check-2",
        hooks_dir=IDA_HOOKS,
    )
    assert handlers.user_send_check(post_ctx) is None


def test_pre_tool_still_refuses_user_facing_tool_when_hearsay_gate_armed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
):
    """Armed hearsay gate still refuses user-facing tools before the H1 reminder runs."""
    from dispatch import HookContext, Kind

    monkeypatch.setenv("AOPS_PREMISE_CHECK_DIR", str(tmp_path / "gate"))
    hearsay_gate.arm("s-send-check-armed", claim_id="claim-12345678")
    ctx = HookContext(
        client="claude",
        event="PreToolUse",
        tool="mcp__chat__post_message",
        session_id="s-send-check-armed",
        hooks_dir=IDA_HOOKS,
    )
    res = handlers.pre_tool(ctx)
    assert res is not None
    assert res.kind is Kind.REFUSE
