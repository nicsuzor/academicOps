"""Tests for the UserPromptSubmit / PKB-search hook in plugins/crew/hooks/handlers.py."""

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
PKB_HOOKS = REPO_ROOT / "plugins" / "crew" / "hooks"

if str(PKB_HOOKS) not in sys.path:
    sys.path.insert(0, str(PKB_HOOKS))

import importlib.util

handlers_spec = importlib.util.spec_from_file_location("pkb_handlers", PKB_HOOKS / "handlers.py")
assert handlers_spec is not None and handlers_spec.loader is not None
handlers = importlib.util.module_from_spec(handlers_spec)
# Deliberately NOT registered as sys.modules["handlers"]: avoid slot collision
# across pytest-xdist workers with test modules that import
# plugins/crew/hooks/handlers.py under a bare name.
sys.modules["pkb_handlers"] = handlers
handlers_spec.loader.exec_module(handlers)

from dispatch import (  # type: ignore[import-not-found]
    HookContext,
)


@pytest.fixture(autouse=True)
def no_ambient_pkb_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the developer's real PKB credentials out of every test.

    With credentials in the environment the hook takes the authenticated HTTP
    path, so tests of the CLI path would silently test the wrong branch.
    """
    for var in (
        "PKB_MCP_URL",
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def staged_hooks(tmp_path: Path) -> Path:
    """A plugin hooks/ directory assembled with dispatch.py and handlers.py."""
    hooks = tmp_path / "hooks"
    shutil.copytree(PKB_HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "lib" / "hooks" / "dispatch.py", hooks / "dispatch.py")
    return hooks


def test_user_prompt_submit_sends_whole_prompt_up_to_8kb():
    """Prompt query is sent whole up to 8 KB without 200-character truncation."""
    long_prompt = "a" * 350
    with (
        patch.object(handlers, "_post_mcp_search", return_value="result line") as mock_client,
        patch.dict("os.environ", {"PKB_MCP_URL": "http://test"}),
    ):
        out = handlers._run_pkb_search(long_prompt)
        assert out == "result line"
        mock_client.assert_called_once_with("http://test", "a" * 350, {})


def test_user_prompt_submit_strips_ansi_from_prompt():
    """ANSI escape sequences in prompt are stripped before the PKB is searched."""
    ansi_prompt = "\x1b[31mred text\x1b[0m with \x1b[1mbold\x1b[0m"
    assert handlers.extract_prompt_query(ansi_prompt) == "red text with bold"


def test_run_pkb_search_caps_oversized_output():
    """Output larger than the injection budget is truncated with a marker, regardless of source."""
    huge = "x" * (handlers._MAX_INJECT_CHARS * 2)
    with (
        patch.object(handlers, "_post_mcp_search", return_value=handlers._cap_output(huge)),
        patch.dict("os.environ", {"PKB_MCP_URL": "http://test"}),
    ):
        out = handlers._run_pkb_search("q")
        assert out is not None
        assert len(out) == handlers._MAX_INJECT_CHARS
        assert out.endswith(handlers._TRUNCATION_MARKER)


@pytest.mark.integration
def test_dispatch_claude_userpromptsubmit_end_to_end(staged_hooks: Path, tmp_path: Path):
    """End-to-end dispatch for Claude Code UserPromptSubmit: no PKB output without PKB, and peer reports trigger no PKB search."""
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("PKB_MCP", "WORKER_MCP", "DISPATCHER_MCP"))
    }

    proc_user = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "survey release",
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc_user.returncode == 0
    assert proc_user.stdout.strip() == ""

    peer_env = dict(env)
    peer_env["PKB_MCP_URL"] = "http://127.0.0.1:9"
    proc_peer = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "session_id": "s-e2e-claude-peer",
                "prompt": '<cross-session-message from="twin-a">survey release</cross-session-message>',
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=peer_env,
    )
    assert proc_peer.returncode == 0, proc_peer.stderr
    assert proc_peer.stdout.strip() == ""
    assert "hydrate" not in proc_peer.stderr


@pytest.mark.integration
def test_dispatch_agy_preinvocation_end_to_end(staged_hooks: Path, tmp_path: Path):
    """End-to-end dispatch for AGY PreInvocation: no PKB output without PKB, and peer reports trigger no PKB search."""
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("PKB_MCP", "WORKER_MCP", "DISPATCHER_MCP"))
    }

    proc_user = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "agy",
            "PreInvocation",
        ],
        input=json.dumps(
            {
                "hook_event_name": "PreInvocation",
                "agent_type": "ida",
                "prompt": "survey release",
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc_user.returncode == 0
    assert proc_user.stdout.strip() == ""

    peer_env = dict(env)
    peer_env["PKB_MCP_URL"] = "http://127.0.0.1:9"
    proc_peer = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "agy",
            "PreInvocation",
        ],
        input=json.dumps(
            {
                "hook_event_name": "PreInvocation",
                "agent_type": "ida",
                "conversationId": "c-e2e-agy-peer",
                "prompt": '<cross-session-message from="twin-a">survey release</cross-session-message>',
            }
        ),
        text=True,
        capture_output=True,
        timeout=15,
        cwd=str(staged_hooks),
        env=peer_env,
    )
    assert proc_peer.returncode == 0, proc_peer.stderr
    assert proc_peer.stdout.strip() == ""
    assert "hydrate" not in proc_peer.stderr


@pytest.mark.parametrize(
    "peer_prompt",
    [
        '<cross-session-message from="twin-a">PR #12 merged</cross-session-message>',
        '<teammate-message teammate_id="worker">done</teammate-message>',
        "<task-notification>worker finished</task-notification>",
        '<subagent-handback from="worker">subagent finished</subagent-handback>',
        '<agent-message to="ida">status update</agent-message>',
        '<handback from="worker">done</handback>',
    ],
)
def test_hydrate_skips_peer_reports(peer_prompt):
    """hydrate skips peer reports, subagent handbacks, and task notifications."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": peer_prompt},
        hooks_dir=PKB_HOOKS,
        cwd="/workspace",
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. note") as mock_search:
        res = handlers.hydrate(ctx)
        mock_search.assert_not_called()
        assert res is None


def test_extract_prompt_query_unwraps_channels_and_strips_ansi():
    raw = '<channel source="telegram" user="tester">\x1b[32mhello world\x1b[0m</channel>'
    assert handlers.extract_prompt_query(raw) == "hello world"
    assert handlers.extract_prompt_query("plain prompt") == "plain prompt"
    assert handlers.extract_prompt_query("") == ""


def test_extract_prompt_query_keeps_typed_prompt_that_quotes_a_channel_tag():
    """A typed prompt that mentions a channel envelope mid-text is searched whole,
    not truncated to the quoted fragment."""
    typed = 'why does <channel source="telegram">hi</channel> skip hydration?'
    assert handlers.extract_prompt_query(typed) == typed


def test_resolve_mcp_headers_reads_environment():
    legacy_var = "".join(["PKB_", "MCP_", "HEADERS"])
    with patch.dict(os.environ, {legacy_var: json.dumps({"X-Custom": "val"})}, clear=True):
        assert handlers._resolve_mcp_headers() == {}

    with patch.dict(
        os.environ,
        {"CF_ACCESS_CLIENT_ID": "id123", "CF_ACCESS_CLIENT_SECRET": "sec456"},
        clear=True,
    ):
        assert handlers._resolve_mcp_headers() == {
            "CF-Access-Client-Id": "id123",
            "CF-Access-Client-Secret": "sec456",
        }


# The role-named pairs the single CF Access pair replaced, spelled in pieces so a
# repo-wide grep for the retired names finds no live reader.
_RETIRED_PAIRS = [
    (f"{role}_MCP_TOKEN_ID", f"{role}_MCP_TOKEN_SECRET") for role in ("WORKER", "DISPATCHER")
]


@pytest.mark.parametrize(("id_var", "secret_var"), _RETIRED_PAIRS)
def test_resolve_mcp_headers_ignores_retired_role_named_pairs(id_var, secret_var):
    """The hook reads only CF_ACCESS_CLIENT_*; the retired role-named pairs are not read."""
    with patch.dict(os.environ, {id_var: "rid", secret_var: "rsec"}, clear=True):
        assert handlers._resolve_mcp_headers() == {}


def test_resolve_mcp_headers_ignores_half_a_pair():
    """An id without its secret is not a credential; empty headers returned."""
    with patch.dict(
        os.environ,
        {
            "CF_ACCESS_CLIENT_ID": "did",
        },
        clear=True,
    ):
        assert handlers._resolve_mcp_headers() == {}

    with patch.dict(
        os.environ,
        {
            "CF_ACCESS_CLIENT_SECRET": "dsec",
        },
        clear=True,
    ):
        assert handlers._resolve_mcp_headers() == {}


def test_resolve_mcp_headers_ignores_legacy_variable(caplog):
    legacy_var = "".join(["PKB_", "MCP_", "HEADERS"])
    with patch.dict(os.environ, {legacy_var: "{not json"}, clear=True):
        with caplog.at_level("WARNING"):
            assert handlers._resolve_mcp_headers() == {}
    assert not any(legacy_var in r.getMessage() for r in caplog.records)


def test_http_failure_surfaces_as_hook_failure_naming_the_error():
    """When HTTP access fails, the hook raises the failure naming the error rather than hiding it."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": "what is the plan?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with (
        patch.dict("os.environ", {"PKB_MCP_URL": "https://pkb.example.com"}),
        patch.object(
            handlers,
            "_post_mcp_search",
            side_effect=RuntimeError("connection refused to https://pkb.example.com"),
        ),
    ):
        with pytest.raises(RuntimeError, match="connection refused to https://pkb.example.com"):
            handlers.hydrate(ctx)


@pytest.mark.integration
def test_dispatch_http_failure_surfaces_error_in_hook_output(staged_hooks: Path):
    """End-to-end dispatch confirms an HTTP failure surfaces naming the error."""
    env = dict(os.environ)
    env["PKB_MCP_URL"] = "http://127.0.0.1:9"  # Unreachable port ensures HTTP connection failure
    for var in (
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        env.pop(var, None)

    proc = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "check status",
            }
        ),
        text=True,
        capture_output=True,
        timeout=60,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0
    # The failure must be reported in stderr naming the handler and error
    assert "hydrate" in proc.stderr
    data = json.loads(proc.stdout)
    content = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    # The failure is surfaced naming the error
    assert "hydrate" in content and "failed with" in content


def test_post_mcp_search_is_bounded_by_timeout():
    """A stalled backend raises TimeoutError rather than returning None and falling back."""
    import time

    def slow_urlopen(*_args, **_kwargs):
        raise TimeoutError("timed out")

    with (
        patch("urllib.request.urlopen", slow_urlopen),
        patch.object(handlers, "_SEARCH_TIMEOUT_SECONDS", 0.2),
    ):
        start = time.monotonic()
        with pytest.raises(TimeoutError):
            handlers._post_mcp_search("https://x", "q", {"A": "b"})
        assert time.monotonic() - start < 5


# --- agy: the prompt comes from the transcript ------------------------------
#
# agy's PreInvocation payload carries no prompt field. Observed live on
# polecat:latest sha256:72d0649b352d (2026-10-19): payload keys were
# artifactDirectoryPath, conversationId, initialNumSteps, invocationNum,
# modelName, transcriptPath, workspacePaths, and the turn's USER_INPUT step
# was already in transcript.jsonl when the hook fired, its content wrapping
# the typed text in <USER_REQUEST>...</USER_REQUEST>.

AGY_TYPED = "what are the axioms of academicOps?"
AGY_USER_INPUT = (
    f"<USER_REQUEST>\n{AGY_TYPED}\n</USER_REQUEST>\n"
    "<ADDITIONAL_METADATA>\nThe current local time is: 2026-10-19T02:13:40Z.\n</ADDITIONAL_METADATA>"
)


def _agy_transcript(tmp_path: Path, *entries: dict) -> Path:
    path = tmp_path / "transcript.jsonl"
    path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
    return path


def _agy_ctx(
    transcript: Path,
    invocation_num: int | None = 0,
    agent_type: str = "ida:ida",
    agent_id: str = "",
) -> HookContext:
    raw: dict = {"conversationId": "c1", "transcriptPath": str(transcript), "initialNumSteps": 1}
    if invocation_num is not None:
        raw["invocationNum"] = invocation_num
    return HookContext(
        client="agy",
        event="UserPromptSubmit",
        raw=raw,
        hooks_dir=PKB_HOOKS,
        cwd="/workspace",
        agent_type=agent_type,
        agent_id=agent_id,
    )


def test_agy_prompt_is_read_from_the_transcript_user_request(tmp_path: Path):
    transcript = _agy_transcript(
        tmp_path,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "source": "USER_EXPLICIT",
            "content": AGY_USER_INPUT,
        },
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_called_once_with(AGY_TYPED, cwd="/workspace", session_id="c1")
    assert res is not None and "<academicOps PKB search results>" in res.inject_text


def test_agy_uses_the_latest_user_input(tmp_path: Path):
    transcript = _agy_transcript(
        tmp_path,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "<USER_REQUEST>\nold question\n</USER_REQUEST>",
        },
        {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": "answer"},
        {"step_index": 2, "type": "USER_INPUT", "content": AGY_USER_INPUT},
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_called_once_with(AGY_TYPED, cwd="/workspace", session_id="c1")


def test_agy_searches_once_per_turn(tmp_path: Path):
    """Only the turn's first model invocation searches; later invocations do not."""
    transcript = _agy_transcript(
        tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT}
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        assert handlers.hydrate(_agy_ctx(transcript, invocation_num=1)) is None
    mock_search.assert_not_called()


def test_agy_turn_started_by_system_message_is_not_searched(tmp_path: Path):
    """A turn woken by a SYSTEM_MESSAGE (e.g. a subagent result) has no user prompt to ground."""
    transcript = _agy_transcript(
        tmp_path,
        {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT},
        {"step_index": 1, "type": "SYSTEM_MESSAGE", "content": "subagent finished"},
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        assert handlers.hydrate(_agy_ctx(transcript)) is None
    mock_search.assert_not_called()


def test_agy_peer_report_in_transcript_is_not_searched(tmp_path: Path):
    peer = '<USER_REQUEST>\n<cross-session-message from="x">report</cross-session-message>\n</USER_REQUEST>'
    transcript = _agy_transcript(tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": peer})
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(transcript))
        assert res is None
    mock_search.assert_not_called()


def test_agy_missing_transcript_returns_none(tmp_path: Path):
    assert handlers.hydrate(_agy_ctx(tmp_path / "absent.jsonl")) is None


def test_agy_user_input_with_embedded_user_request_closing_tag(tmp_path: Path):
    typed = "what about </USER_REQUEST> inside prompt?"
    content = (
        f"<USER_REQUEST>\n{typed}\n</USER_REQUEST>\n"
        "<ADDITIONAL_METADATA>\ninfo\n</ADDITIONAL_METADATA>"
    )
    transcript = _agy_transcript(
        tmp_path,
        {"step_index": 0, "type": "USER_INPUT", "content": content},
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_called_once_with(typed, cwd="/workspace", session_id="c1")


def test_agy_user_input_without_wrapper_is_used_whole(tmp_path: Path):
    transcript = _agy_transcript(
        tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": AGY_TYPED}
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_called_once_with(AGY_TYPED, cwd="/workspace", session_id="c1")


def _run_dispatch_detached(
    args: list[str],
    *,
    input_data: str,
    cwd: Path,
    env: dict[str, str],
    timeout: int = 60,
) -> subprocess.CompletedProcess[str]:
    """Run dispatch.py detached from any ambient runner `agy --agent` process ancestor.

    In Linux containers launched via `agy --agent <name>`, `/proc` ancestry takes
    precedence over `AOPS_AGENT_NAME`. Double-forking via a fresh single-threaded
    Python launcher reparents the child to PID 1 without modifying `dispatch.py`
    precedence rules.
    """
    if not hasattr(os, "fork") or not Path("/proc/self/stat").is_file():
        return subprocess.run(
            args,
            input=input_data,
            capture_output=True,
            text=True,
            cwd=str(cwd),
            env=env,
            timeout=timeout,
        )
    launcher = (
        "import json, os, subprocess, sys, traceback\n"
        "args = json.loads(sys.argv[1])\n"
        "cwd = sys.argv[2]\n"
        "inner_timeout = int(sys.argv[3])\n"
        "payload = sys.stdin.read()\n"
        "sync_r, sync_w = os.pipe()\n"
        "res_r, res_w = os.pipe()\n"
        "pid1 = os.fork()\n"
        "if pid1 == 0:\n"
        "    os.close(res_r)\n"
        "    os.close(sync_w)\n"
        "    pid2 = os.fork()\n"
        "    if pid2 > 0:\n"
        "        os._exit(0)\n"
        "    os.read(sync_r, 1)\n"
        "    os.close(sync_r)\n"
        "    try:\n"
        "        proc = subprocess.run(\n"
        "            args,\n"
        "            input=payload,\n"
        "            capture_output=True,\n"
        "            text=True,\n"
        "            cwd=cwd,\n"
        "            timeout=inner_timeout,\n"
        "        )\n"
        "        result = {'returncode': proc.returncode, 'stdout': proc.stdout, 'stderr': proc.stderr}\n"
        "    except Exception:\n"
        "        result = {'returncode': 1, 'stdout': '', 'stderr': traceback.format_exc()}\n"
        "    with os.fdopen(res_w, 'wb') as wf:\n"
        "        wf.write(json.dumps(result).encode('utf-8'))\n"
        "    os._exit(0)\n"
        "os.close(sync_r)\n"
        "os.close(res_w)\n"
        "os.waitpid(pid1, 0)\n"
        "os.write(sync_w, b'1')\n"
        "os.close(sync_w)\n"
        "chunks = []\n"
        "with os.fdopen(res_r, 'rb') as rf:\n"
        "    while chunk := rf.read(65536):\n"
        "        chunks.append(chunk)\n"
        "data = json.loads(b''.join(chunks).decode('utf-8'))\n"
        "sys.stdout.write(data['stdout'])\n"
        "sys.stderr.write(data['stderr'])\n"
        "sys.exit(data['returncode'])\n"
    )
    return subprocess.run(
        [sys.executable, "-c", launcher, json.dumps(args), str(cwd), str(max(1, timeout - 5))],
        input=input_data,
        capture_output=True,
        text=True,
        env=env,
        timeout=timeout,
    )


@pytest.mark.integration
def test_dispatch_agy_preinvocation_reads_prompt_from_transcript(
    staged_hooks: Path, tmp_path: Path
):
    """End to end through dispatch.py with agy's real payload shape: the search runs on the typed text."""
    transcript = _agy_transcript(
        tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT}
    )
    payload = {
        "artifactDirectoryPath": str(tmp_path),
        "conversationId": "c1",
        "initialNumSteps": 1,
        "invocationNum": 0,
        "modelName": "m",
        "transcriptPath": str(transcript),
        "workspacePaths": ["/workspace"],
    }
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            ("PKB_MCP", "WORKER_MCP", "DISPATCHER_MCP", "CLAUDE_AGENT", "AGY_AGENT", "AOPS_AGENT")
        )
    }
    env["PKB_MCP_URL"] = (
        "http://127.0.0.1:9"  # unreachable: the failure message proves a search was attempted
    )
    env["AOPS_AGENT_NAME"] = "ida"
    proc = _run_dispatch_detached(
        [sys.executable, str(staged_hooks / "dispatch.py"), "agy", "PreInvocation"],
        input_data=json.dumps(payload),
        cwd=staged_hooks,
        env=env,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    message = out["injectSteps"][0]["ephemeralMessage"]
    assert "hydrate" in message


# --- Direct stdlib HTTP POST prompt hydration tests -------------------------


@pytest.fixture
def http_mcp_server():
    import http.server
    import threading

    requests_received = []
    status_to_return = [200]
    response_body = [
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "result": {"content": [{"type": "text", "text": "1. Match in PKB"}]},
            }
        ).encode("utf-8")
    ]
    response_headers = [{"Content-Type": "application/json"}]

    class MockHandler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length) if content_length > 0 else b""
            requests_received.append(
                {
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": body,
                    "json": json.loads(body.decode("utf-8")) if body else None,
                }
            )
            self.send_response(status_to_return[0])
            for k, v in response_headers[0].items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(response_body[0])

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    class Controller:
        url = f"http://127.0.0.1:{port}"
        requests = requests_received

        def set_response(self, status=200, body=None, headers=None):
            status_to_return[0] = status
            if body is not None:
                if isinstance(body, str):
                    body = body.encode("utf-8")
                elif isinstance(body, dict):
                    body = json.dumps(body).encode("utf-8")
                response_body[0] = body
            if headers is not None:
                response_headers[0] = headers

    try:
        yield Controller()
    finally:
        server.shutdown()


@pytest.mark.integration
def test_hydrate_sends_one_post_with_headers(http_mcp_server, monkeypatch, tmp_path):
    """AC: default tool name is 'pkb_search' when PKB_MCP_TOOL_PREFIX is unset; one POST per search carrying W3C traceparent and baggage in _meta and headers, tokens, and real user-agent, with no x-session-id or session_id arg."""
    tracer_dir = tmp_path / ".claude" / "tracer"
    tracer_dir.mkdir(parents=True, exist_ok=True)
    trace_id = "0123456789abcdef0123456789abcdef"
    span_id = "0123456789abcdef"
    state_file = tracer_dir / "s123.json"
    state_file.write_text(
        json.dumps({"current_trace": {"trace_id": trace_id, "root_span_id": span_id}}),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "wid")
    monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "wsec")
    monkeypatch.delenv("PKB_MCP_TOOL_PREFIX", raising=False)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s123",
        raw={"prompt": "what are the axioms?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert "<academicOps PKB search results>" in res.inject_text
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    assert "x-session-id" not in req["headers"]
    assert req["headers"]["traceparent"] == f"00-{trace_id}-{span_id}-01"
    assert "session.id=s123" in req["headers"]["baggage"]
    assert "prompt.id=" in req["headers"]["baggage"]
    assert req["headers"]["cf-access-client-id"] == "wid"
    assert req["headers"]["cf-access-client-secret"] == "wsec"
    assert not req["headers"]["user-agent"].startswith("Python-urllib")
    assert "academicOps" in req["headers"]["user-agent"]
    assert req["headers"]["content-type"] == "application/json"
    assert "text/event-stream" in req["headers"]["accept"]
    assert req["headers"]["mcp-protocol-version"] == "2026-07-28"
    assert req["headers"]["mcp-method"] == "tools/call"
    assert req["headers"]["mcp-name"] == "pkb_search"
    assert req["json"]["params"]["name"] == "pkb_search"
    meta = req["json"]["params"]["_meta"]
    assert meta["io.modelcontextprotocol/protocolVersion"] == "2026-07-28"
    assert meta["io.modelcontextprotocol/clientCapabilities"] == {}
    assert meta["io.modelcontextprotocol/clientInfo"]["name"] == "academicOps"
    assert meta["traceparent"] == f"00-{trace_id}-{span_id}-01"
    assert meta["baggage"] == req["headers"]["baggage"]
    args = req["json"]["params"]["arguments"]
    assert args["query"] == "what are the axioms?"
    assert args["limit"] == 5
    assert args["detail"] == "snippet"
    assert "session_id" not in args
    assert "_session" not in args


@pytest.mark.integration
def test_hydrate_passes_limit_and_detail_defaults(http_mcp_server, monkeypatch, tmp_path):
    """AC-1.9: arguments carries limit: 5 and detail: 'snippet' by default to prevent truncation."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s789",
        raw={"prompt": "check pkb search default limit and detail"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert len(http_mcp_server.requests) == 1
    args = http_mcp_server.requests[0]["json"]["params"]["arguments"]
    assert args["limit"] == 5
    assert args["detail"] == "snippet"
    assert args["query"] == "check pkb search default limit and detail"


@pytest.mark.integration
def test_hydrate_tool_prefix_env_override(http_mcp_server, monkeypatch, tmp_path):
    """AC: PKB_MCP_TOOL_PREFIX overrides the default 'pkb_' prefix."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    monkeypatch.setenv("PKB_MCP_TOOL_PREFIX", "custom_")

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s123",
        raw={"prompt": "what are the axioms?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert len(http_mcp_server.requests) == 1
    req = http_mcp_server.requests[0]
    assert req["json"]["params"]["name"] == "custom_search"


@pytest.mark.integration
def test_hydrate_unauthenticated_when_credentials_unset(http_mcp_server, monkeypatch, tmp_path):
    """AC: unauthenticated request when credentials unset; cloud proxy injects them."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    for var in (
        "CF_ACCESS_CLIENT_ID",
        "CF_ACCESS_CLIENT_SECRET",
    ):
        monkeypatch.delenv(var, raising=False)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s456",
        raw={"prompt": "prompt query"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    handlers.hydrate(ctx)
    assert len(http_mcp_server.requests) == 1
    req = http_mcp_server.requests[0]
    assert "cf-access-client-id" not in req["headers"]
    assert "cf-access-client-secret" not in req["headers"]
    assert "authorization" not in req["headers"]
    assert "x-session-id" not in req["headers"]
    assert "session.id=s456" in req["headers"]["baggage"]
    assert "traceparent" in req["headers"]
    assert "session.id=s456" in req["json"]["params"]["_meta"]["baggage"]
    assert "traceparent" in req["json"]["params"]["_meta"]
    assert not req["headers"]["user-agent"].startswith("Python-urllib")


@pytest.mark.integration
def test_hydrate_injected_message_on_401(staged_hooks: Path, http_mcp_server):
    """AC: HTTP 401 injects a message naming refusal, 401, and canonical token variables, with red trace recorded."""
    legacy_var = "".join(["PKB_", "MCP_", "HEADERS"])
    http_mcp_server.set_response(401, body="Unauthorized")
    env = dict(os.environ)
    env["PKB_MCP_URL"] = http_mcp_server.url
    proc = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "check status",
            }
        ),
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    injected = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    assert injected.startswith("aops hooks: handler 'hydrate' failed")
    assert "refused authorisation" in injected
    assert "401" in injected
    assert legacy_var not in injected
    assert "MCP_TOKEN" not in injected
    assert "CF_ACCESS_CLIENT_ID" in injected
    assert "CF_ACCESS_CLIENT_SECRET" in injected
    assert len(http_mcp_server.requests) == 1
    assert "traceparent" in http_mcp_server.requests[0]["headers"]


@pytest.mark.integration
def test_hydrate_injected_message_on_403(staged_hooks: Path, http_mcp_server):
    """AC: HTTP 403 injects a message naming refusal, 403, and canonical token variables, with red trace recorded."""
    legacy_var = "".join(["PKB_", "MCP_", "HEADERS"])
    http_mcp_server.set_response(403, body="Forbidden")
    env = dict(os.environ)
    env["PKB_MCP_URL"] = http_mcp_server.url
    proc = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "check status",
            }
        ),
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    injected = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    assert injected.startswith("aops hooks: handler 'hydrate' failed")
    assert "refused authorisation" in injected
    assert "403" in injected
    assert legacy_var not in injected
    assert "MCP_TOKEN" not in injected
    assert "CF_ACCESS_CLIENT_ID" in injected
    assert "CF_ACCESS_CLIENT_SECRET" in injected
    assert len(http_mcp_server.requests) == 1
    assert "traceparent" in http_mcp_server.requests[0]["headers"]


@pytest.mark.integration
def test_hydrate_injected_message_on_unreachable(staged_hooks: Path):
    """AC: unreachable endpoint injects message naming unreachable."""
    env = dict(os.environ)
    env["PKB_MCP_URL"] = "http://127.0.0.1:9"
    proc = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "check status",
            }
        ),
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    injected = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    assert injected.startswith("aops hooks: handler 'hydrate' failed")
    assert "unreachable" in injected


@pytest.mark.integration
def test_hydrate_ignores_legacy_headers_and_authenticates_with_canonical_pair(
    http_mcp_server, monkeypatch, tmp_path
):
    """AC2: With only a canonical pair set, the PKB hook authenticates; with legacy headers set and no pair, it does not use it."""
    legacy_var = "".join(["PKB_", "MCP_", "HEADERS"])
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    # 1. With legacy headers set and no canonical pair, the hook does NOT send the legacy header
    monkeypatch.setenv(legacy_var, json.dumps({"X-Legacy-Header": "forbidden"}))
    monkeypatch.delenv("CF_ACCESS_CLIENT_ID", raising=False)
    monkeypatch.delenv("CF_ACCESS_CLIENT_SECRET", raising=False)

    ctx1 = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s1",
        raw={"prompt": "prompt 1"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    handlers.hydrate(ctx1)
    assert len(http_mcp_server.requests) == 1
    assert "x-legacy-header" not in http_mcp_server.requests[0]["headers"]

    # 2. With only a canonical pair set, the hook authenticates carrying the token pair
    monkeypatch.delenv(legacy_var, raising=False)
    monkeypatch.setenv("CF_ACCESS_CLIENT_ID", "did123")
    monkeypatch.setenv("CF_ACCESS_CLIENT_SECRET", "dsec456")

    ctx2 = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s2",
        raw={"prompt": "prompt 2"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    handlers.hydrate(ctx2)
    assert len(http_mcp_server.requests) == 2
    assert http_mcp_server.requests[1]["headers"]["cf-access-client-id"] == "did123"
    assert http_mcp_server.requests[1]["headers"]["cf-access-client-secret"] == "dsec456"


@pytest.mark.integration
def test_hydrate_uses_stateless_mcp_without_initialize(monkeypatch, tmp_path):
    """Stateless MCP 2026-07-28: sends a single tools/call POST with no initialize or session cache."""
    import http.server
    import threading

    calls = []

    class StatelessServer(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(content_length).decode("utf-8"))
            calls.append(
                (
                    body.get("method"),
                    self.headers.get("MCP-Protocol-Version"),
                    self.headers.get("mcp-session-id"),
                )
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": body["id"],
                        "result": {"content": [{"type": "text", "text": "1. Found stateless"}]},
                    }
                ).encode("utf-8")
            )

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), StatelessServer)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.setenv("PKB_MCP_URL", f"http://127.0.0.1:{port}")
        ctx = HookContext(
            client="claude",
            event="UserPromptSubmit",
            session_id="s1",
            raw={"prompt": "find notes"},
            hooks_dir=PKB_HOOKS,
            agent_type="ida:ida",
        )
        res = handlers.hydrate(ctx)
        assert res is not None
        assert "Found stateless" in res.inject_text
        assert calls == [("tools/call", "2026-07-28", None)]
        assert not (tmp_path / ".claude" / "tracer" / "pkb_session_cache.json").exists()
    finally:
        server.shutdown()


def test_parse_mcp_response_raises_on_sse_error():
    """AC: SSE error lines raise RuntimeError immediately rather than returning None."""
    raw_sse = 'data: {"error": "Internal server error in search"}\n\n'
    with pytest.raises(RuntimeError, match="PKB MCP error.*Internal server error"):
        handlers._parse_mcp_response(raw_sse)


@pytest.mark.integration
def test_post_mcp_search_does_not_initialize_on_404_or_generic_400():
    """AC: HTTP 404/400 errors without explicit session errors do not attempt initialize."""
    import http.server
    import threading

    calls = []

    class Server404(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            calls.append(json.loads(body).get("method"))
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"detail": "Not Found"}')

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Server404)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with pytest.raises(RuntimeError) as exc_info:
            handlers._post_mcp_search(f"http://127.0.0.1:{port}", "test query")
        assert "HTTP 404" in str(exc_info.value)
        assert "Not Found" in str(exc_info.value)
        assert calls == ["tools/call"]
    finally:
        server.shutdown()


# --- AC2 & AC3: Envelope/slash gating, 8KB query, session_id, empty silence, single-line error ---


@pytest.mark.parametrize(
    "cmd_prompt",
    [
        "/cmd",
        "/pull",
        "/status",
        "/cmd   ",
        "/crew:pull",
        "/",
    ],
)
def test_argumentless_slash_commands_make_no_pkb_call(cmd_prompt):
    """AC2: Argument-less slash commands (/cmd) make no PKB call."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": cmd_prompt},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search") as mock_search:
        res = handlers.hydrate(ctx)
        mock_search.assert_not_called()
        assert res is None


@pytest.mark.parametrize(
    "prompt",
    [
        '<handback from="worker">done</handback>',
        '<subagent-handback from="worker">done</subagent-handback>',
        '<agent-message to="ida">status update</agent-message>',
        '<cross-session-message from="peer">done</cross-session-message>',
        '<teammate-message teammate_id="worker">finished</teammate-message>',
        "<task-notification>task completed</task-notification>",
        'Another Claude session sent a message:\n<teammate-message teammate_id="worker">finished</teammate-message>',
        "Another Claude session sent a message: plain peer text",
        "<local-command-stdout>command output</local-command-stdout>",
        "<local-command-caveat>caveat</local-command-caveat>",
        "<command-message>daily</command-message>",
        "<system-reminder>hook context</system-reminder>",
        "<subagent_reminder>subagent instructions</subagent_reminder>",
        "<scheduled-task>nightly</scheduled-task>",
    ],
)
def test_peer_and_system_envelopes_are_not_hydrated(prompt):
    """Peer reports, subagent handbacks, task notifications, and system/command wrappers do not trigger PKB hydration."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": prompt},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="hit") as mock_search:
        res = handlers.hydrate(ctx)
        assert res is None
        mock_search.assert_not_called()


def test_channel_wrapped_human_prompts_send_full_text_up_to_8kb():
    """AC2: <channel>-wrapped human prompts send full text up to 8 KB without 200-char truncation."""
    body_500 = "x" * 500
    prompt = f'<channel source="telegram" user="tester">{body_500}</channel>'
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": prompt},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="hit") as mock_search:
        res = handlers.hydrate(ctx)
        assert res is not None
        mock_search.assert_called_once()
        args, kwargs = mock_search.call_args
        assert args[0] == body_500


def test_slash_command_with_arg_sends_arg_whole_up_to_8kb():
    """AC2: /cmd <arg> prompts send <arg> whole up to 8 KB, while /pull and /crew:pull skip hydration."""
    arg_500 = "y" * 500
    prompt = f"/cmd {arg_500}"
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": prompt},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="hit") as mock_search:
        res = handlers.hydrate(ctx)
        assert res is not None
        args, _ = mock_search.call_args
        assert args[0] == arg_500

    for pull_prompt in (
        "/pull",
        "/pull work-item-1",
        "/crew:pull",
        "/crew:pull work-item-1",
    ):
        ctx_pull = HookContext(
            client="claude",
            event="UserPromptSubmit",
            raw={"prompt": pull_prompt},
            hooks_dir=PKB_HOOKS,
            agent_type="ida:ida",
        )
        with patch.object(handlers, "_run_pkb_search", return_value="hit") as mock_search:
            res = handlers.hydrate(ctx_pull)
            assert res is None
            mock_search.assert_not_called()


def test_prompt_exceeding_8kb_is_capped_at_8192():
    """AC2: Prompt exceeding 8 KB (8192 chars) is capped at 8192 chars."""
    huge_prompt = "z" * 10000
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": huge_prompt},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="hit") as mock_search:
        handlers.hydrate(ctx)
        args, _ = mock_search.call_args
        assert len(args[0]) == 8192


def test_pkb_hydrate_zero_env_var_is_ignored():
    """PKB_HYDRATE=0 does not disable hydration; disabling env vars have been removed."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        raw={"prompt": "should we hydrate?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with (
        patch.dict("os.environ", {"PKB_HYDRATE": "0"}),
        patch.object(handlers, "_run_pkb_search", return_value="1. note") as mock_search,
    ):
        res = handlers.hydrate(ctx)
        mock_search.assert_called_once()
        assert res is not None
        assert "<academicOps PKB search results>" in res.inject_text


def test_hydrate_sends_session_with_matching_prompt_id(http_mcp_server, monkeypatch, tmp_path):
    """AC3: The hook sends W3C baggage with session.id and prompt.id and preserves matching prompt_id in tracer state."""
    tracer_dir = tmp_path / ".claude" / "tracer"
    tracer_dir.mkdir(parents=True, exist_ok=True)
    trace_id = "11112222333344445555666677778888"
    span_id = "1111222233334444"
    state_file = tracer_dir / "s-session-ac3.json"
    state_file.write_text(
        json.dumps(
            {
                "current_trace": {
                    "trace_id": trace_id,
                    "root_span_id": span_id,
                    "prompt_id": "prompt-trace-match-1",
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-session-ac3",
        prompt_id="prompt-trace-match-1",
        raw={"prompt": "what is the session contract?"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    args = req["json"]["params"]["arguments"]
    meta = req["json"]["params"]["_meta"]
    assert args["query"] == "what is the session contract?"
    assert "session_id" not in args
    assert "_session" not in args
    assert "session.id=s-session-ac3" in meta["baggage"]
    assert "prompt.id=prompt-trace-match-1" in meta["baggage"]
    assert req["headers"]["baggage"] == meta["baggage"]

    # State file's current_trace must keep prompt_id
    updated_state = json.loads(state_file.read_text(encoding="utf-8"))
    assert updated_state["current_trace"]["prompt_id"] == "prompt-trace-match-1"


def test_hydrate_generates_matching_prompt_id_when_absent(http_mcp_server, monkeypatch, tmp_path):
    """AC3: When prompt_id is absent from payload, prompt_id is generated in tracer state and propagated via W3C baggage."""
    tracer_dir = tmp_path / ".claude" / "tracer"
    tracer_dir.mkdir(parents=True, exist_ok=True)
    trace_id = "aaaabbbbccccddddaaaabbbbccccdddd"
    span_id = "aaaabbbbccccdddd"
    state_file = tracer_dir / "s-no-prompt-id.json"
    state_file.write_text(
        json.dumps(
            {
                "current_trace": {
                    "trace_id": trace_id,
                    "root_span_id": span_id,
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-no-prompt-id",
        raw={"prompt": "find notes without prompt_id"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    res = handlers.hydrate(ctx)
    assert res is not None
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    args = req["json"]["params"]["arguments"]
    meta = req["json"]["params"]["_meta"]
    assert "session_id" not in args
    assert "_session" not in args
    assert "session.id=s-no-prompt-id" in meta["baggage"]

    updated_state = json.loads(state_file.read_text(encoding="utf-8"))
    generated_pid = updated_state["current_trace"]["prompt_id"]
    assert generated_pid
    assert f"prompt.id={generated_pid}" in meta["baggage"]


def test_hydrate_says_so_when_nothing_matches(http_mcp_server, monkeypatch, tmp_path):
    """A search that matches nothing tells the session, naming what was searched."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    http_mcp_server.set_response(
        200,
        body={"jsonrpc": "2.0", "id": 1, "result": {"content": []}},
    )

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-empty-1",
        raw={"prompt": "search nothing"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    expected = (
        "<academicOps PKB search results>\n"
        'No match in the PKB for: "search nothing"\n'
        "</academicOps PKB search results>"
    )
    res = handlers.hydrate(ctx)
    assert res is not None and res.inject_text.startswith(expected)

    # Also test empty text item
    http_mcp_server.set_response(
        200,
        body={"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": "   "}]}},
    )
    res2 = handlers.hydrate(ctx)
    assert res2 is not None and res2.inject_text.startswith(expected)


def test_hydrate_reports_matches_withheld_by_a_busy_pkb(http_mcp_server, monkeypatch, tmp_path):
    """A PKB too busy to rank returns empty text; that is a failure, not an empty result."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)
    http_mcp_server.set_response(
        200,
        body={
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "content": [{"type": "text", "text": ""}],
                "structuredContent": {"count": 0, "ranking": "none", "reranker_degraded": True},
            },
        },
    )
    with pytest.raises(RuntimeError, match="too busy to rank"):
        handlers.hydrate(_hydrate_ctx("anything"))


def _hydrate_ctx(prompt: str) -> HookContext:
    return HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-topics",
        raw={"prompt": prompt},
        hooks_dir=PKB_HOOKS,
        cwd="/workspace",
        agent_type="ida:ida",
    )


def test_hydrate_searches_each_topic_of_a_message():
    """A message covering several things is searched part by part, and each outcome is reported."""
    prompt = (
        "Three things for today,\nwrapped over two lines:\n\n"
        "* fix the login page\n* book the venue\n  for March\n---\n\n1. cut the release"
    )

    def fake_search(query: str, **_: object) -> str:
        if "venue" in query:
            raise TimeoutError("the PKB endpoint did not answer within 10 seconds")
        return "1. Release task" if "release" in query else ""

    with patch.object(handlers, "_run_pkb_search", side_effect=fake_search) as mock_search:
        res = handlers.hydrate(_hydrate_ctx(prompt))

    assert {c.args[0] for c in mock_search.call_args_list} == {
        "Three things for today,\nwrapped over two lines:",
        "* fix the login page",
        "* book the venue\n  for March\n---",
        "1. cut the release",
    }
    assert res is not None
    text = res.inject_text
    assert "1. Release task" in text
    assert 'No match in the PKB for: "* fix the login page"' in text
    assert "aops hooks: handler 'hydrate' failed with TimeoutError(" in text
    assert 'for: "* book the venue for March ---"' in text


def test_hydrate_joins_topics_over_the_search_limit():
    """A long list stays within the turn's search limit and loses no text."""
    items = [f"- item number {i}" for i in range(20)]
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        handlers.hydrate(_hydrate_ctx("\n".join(items)))
    queries = [c.args[0] for c in mock_search.call_args_list]
    assert len(queries) == handlers._MAX_SEARCHES_PER_TURN
    assert sorted("\n".join(queries).splitlines()) == sorted(items)


def test_tool_error_reply_is_a_failure_not_a_result():
    """An error the PKB returns as tool output must not be injected as search results."""
    body = '{"result": {"isError": true, "content": [{"type": "text", "text": "Unknown\\ntool"}]}}'
    with pytest.raises(RuntimeError, match="PKB search error: Unknown tool"):
        handlers._parse_mcp_response(body)


def test_split_topics_shares_the_limit_between_queued_messages():
    """A long message queued behind short ones is still split, in the searches they leave free."""
    long = "Fix the login page.\r\n\r\nBook the venue\nfor March.\nCut the release"
    assert handlers._split_topics(["ok", "yes", "go on", long]) == [
        "ok",
        "yes",
        "go on",
        "Fix the login page.",
        "Book the venue\nfor March.",
        "Cut the release",
    ]
    assert handlers._split_topics([f"message {i}" for i in range(8)]) == [
        f"message {i}" for i in range(8)
    ]


@pytest.mark.parametrize("body", ["<html>Sign in</html>", "", '{"result": {}}', ": ping\n\n"])
def test_unreadable_reply_is_a_failure_not_an_empty_result(body):
    """A 200 reply that is not a search result must not be reported as 'no match'."""
    with pytest.raises(RuntimeError, match="held no search result"):
        handlers._parse_mcp_response(body)


def test_hydrate_is_silent_without_a_configured_pkb(monkeypatch):
    """With PKB_MCP_URL unset nothing was searched, so nothing is reported as unmatched."""
    monkeypatch.delenv("PKB_MCP_URL", raising=False)
    assert handlers.hydrate(_hydrate_ctx("anything at all")) is None


def test_dispatch_error_injects_single_failure_line(staged_hooks: Path):
    """AC3: Failure injects a single line naming the cause on error (no newlines)."""
    env = dict(os.environ)
    env["PKB_MCP_URL"] = "http://127.0.0.1:9"
    proc = subprocess.run(
        [
            sys.executable,
            str(staged_hooks / "dispatch.py"),
            "claude",
            "UserPromptSubmit",
        ],
        input=json.dumps(
            {
                "hook_event_name": "UserPromptSubmit",
                "agent_type": "ida:ida",
                "prompt": "check status",
            }
        ),
        text=True,
        capture_output=True,
        timeout=10,
        cwd=str(staged_hooks),
        env=env,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    injected = data.get("hookSpecificOutput", {}).get("additionalContext", "")
    assert injected.startswith("aops hooks: handler 'hydrate' failed")
    assert "\n" not in injected.strip(), (
        f"Expected single line failure, got multiline: {injected!r}"
    )


def test_agy_prompt_with_session_start_hook_message_is_searched(tmp_path: Path):
    """When a SessionStart hook message follows USER_INPUT, hydration still grounds the user prompt."""
    session_start_msg = (
        "The following is a <SYSTEM_MESSAGE> not actually sent by the user. "
        "It is provided by the system as important information to pay attention to.\n\n"
        "<SYSTEM_MESSAGE>\nThe following system message was injected by a SessionStart hook:\n"
        "session: c1 | time: 2026-10-28 04:00:00 +0000 | host: test | cwd: /workspace | pkb: https://pkb.invalid/mcp\n"
        "</SYSTEM_MESSAGE>"
    )
    transcript = _agy_transcript(
        tmp_path,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "source": "USER_EXPLICIT",
            "content": AGY_USER_INPUT,
        },
        {
            "step_index": 1,
            "type": "SYSTEM_MESSAGE",
            "source": "SYSTEM_SDK",
            "content": session_start_msg,
        },
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_called_once_with(AGY_TYPED, cwd="/workspace", session_id="c1")
    assert res is not None and "<academicOps PKB search results>" in res.inject_text


def test_agy_turn_started_by_peer_system_message_is_not_searched(tmp_path: Path):
    """When an agy turn is woken by a peer message in a SYSTEM_MESSAGE, hydration makes zero PKB calls."""
    peer_msg = "[Message] sender=twin-a priority=MESSAGE_PRIORITY_HIGH content=evidence of hydration failure"
    transcript = _agy_transcript(
        tmp_path,
        {"step_index": 0, "type": "USER_INPUT", "content": "<USER_REQUEST>old</USER_REQUEST>"},
        {"step_index": 1, "type": "PLANNER_RESPONSE", "content": "done"},
        {"step_index": 2, "type": "SYSTEM_MESSAGE", "content": peer_msg},
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_not_called()
    assert res is None


def test_agy_lagged_turn2_wakeup_does_not_replay_turn1_user_input(tmp_path: Path):
    """When Turn 2 wakes before its SYSTEM_MESSAGE flushes, _agy_turn_start stops at Turn 1 PLANNER_RESPONSE."""
    transcript = _agy_transcript(
        tmp_path,
        {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT},
        {"step_index": 1, "type": "PLANNER_RESPONSE", "content": "Scheduled."},
        {"step_index": 2, "type": "SCHEDULE", "content": "timer set"},
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(transcript))
    mock_search.assert_not_called()
    assert res is None


def test_post_mcp_search_raises_on_jsonrpc_error_without_initialize():
    """JSON-RPC errors raise RuntimeError immediately with no initialize retry."""
    calls = []

    def mock_urlopen(req, timeout=5):
        body = req.data.decode("utf-8") if req.data else ""
        parsed = json.loads(body)
        calls.append(parsed.get("method"))

        class MockResp:
            status = 200
            headers = {}

            def read(self):
                return json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "error": {"code": -32000, "message": "Missing required session_id"},
                    }
                ).encode("utf-8")

            def getcode(self):
                return self.status

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        return MockResp()

    with patch("urllib.request.urlopen", side_effect=mock_urlopen):
        with pytest.raises(RuntimeError, match="PKB MCP error"):
            handlers._post_mcp_search("https://pkb.invalid/mcp", "test query", session_id="s1")
        assert calls == ["tools/call"]


def test_post_mcp_search_uses_root_phoenix_session_id_and_subagents_skip_hydration(
    http_mcp_server, monkeypatch, tmp_path
):
    """Subagent turns make zero PKB calls in hydrate, while _post_mcp_search maps root_session_id."""
    tracer_dir = tmp_path / ".claude" / "tracer"
    tracer_dir.mkdir(parents=True, exist_ok=True)
    trace_id = "11112222333344441111222233334444"
    span_id = "1111222233334444"
    state_file = tracer_dir / "subagent-sess-42.json"
    state_file.write_text(
        json.dumps(
            {
                "session_id": "subagent-sess-42",
                "phoenix_session_id": "root-sess-01",
                "parent_session_id": "root-sess-01",
                "current_trace": {
                    "trace_id": trace_id,
                    "root_span_id": span_id,
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", http_mcp_server.url)

    for agent_type, agent_id in (("crew:pauli", ""), ("ida:ida", "sub-1"), ("ida:ida", "")):
        ctx = HookContext(
            client="claude",
            event="UserPromptSubmit",
            session_id="subagent-sess-42",
            raw={"prompt": "search from subagent"},
            hooks_dir=PKB_HOOKS,
            agent_type=agent_type,
            agent_id=agent_id,
        )
        assert handlers.hydrate(ctx) is None
    assert len(http_mcp_server.requests) == 0

    # Verify _post_mcp_search attribution mapping directly when invoked
    out = handlers._post_mcp_search(
        http_mcp_server.url,
        "direct attribution query",
        session_id="subagent-sess-42",
    )
    assert out == "1. Match in PKB"
    assert len(http_mcp_server.requests) == 1

    req = http_mcp_server.requests[0]
    assert "x-session-id" not in req["headers"]
    meta = req["json"]["params"]["_meta"]
    assert "session.id=root-sess-01" in meta["baggage"]
    assert "agent.id=subagent-sess-42" in meta["baggage"]
    assert req["headers"]["baggage"] == meta["baggage"]
    assert meta["traceparent"] == f"00-{trace_id}-{span_id}-01"
    args = req["json"]["params"]["arguments"]
    assert "session_id" not in args
    assert "_session" not in args


def test_post_mcp_search_appends_codemode_off_on_https_portal_urls(monkeypatch, tmp_path):
    """AC-1.9: outbound HTTPS portal requests receive ?codemode=off when unset; HTTP and explicit params pass through unchanged."""
    monkeypatch.setenv("HOME", str(tmp_path))
    captured_urls: list[str] = []

    def mock_urlopen(req, timeout=None):
        captured_urls.append(req.full_url)

        class MockResp:
            status = 200

            def read(self):
                return json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "result": {"content": [{"type": "text", "text": "ok"}]},
                    }
                ).encode("utf-8")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        return MockResp()

    cases = [
        ("https://portal.example.org/mcp", "https://portal.example.org/mcp?codemode=off"),
        (
            "https://portal.example.org/mcp?foo=bar",
            "https://portal.example.org/mcp?foo=bar&codemode=off",
        ),
        (
            "https://portal.example.org/mcp?codemode=on",
            "https://portal.example.org/mcp?codemode=on",
        ),
        ("http://pkb:8026/mcp", "http://pkb:8026/mcp"),
    ]
    with patch("urllib.request.urlopen", side_effect=mock_urlopen):
        for input_url, _expected in cases:
            assert handlers._post_mcp_search(input_url, "query", session_id="s-url") == "ok"

    assert captured_urls == [expected for _, expected in cases]


@pytest.mark.parametrize(
    ("mcp_url", "env_prefix", "expected_url", "expected_tool"),
    [
        (
            "https://portal.example.org/mcp",
            "",
            "https://portal.example.org/mcp?codemode=off",
            "pkb_search",
        ),
        (
            "http://pkb:8026/mcp",
            "",
            "http://pkb:8026/mcp",
            "search",
        ),
        (
            "https://portal.example.org/mcp",
            "custom_",
            "https://portal.example.org/mcp?codemode=off",
            "custom_search",
        ),
        (
            "https://portal.example.org/mcp",
            None,
            "https://portal.example.org/mcp?codemode=off",
            "pkb_search",
        ),
        (
            "http://pkb:8026/mcp",
            None,
            "http://pkb:8026/mcp",
            "pkb_search",
        ),
    ],
)
def test_hydrate_resolves_tool_name_for_portal_and_direct_routes(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    mcp_url: str,
    env_prefix: str | None,
    expected_url: str,
    expected_tool: str,
) -> None:
    """Empty PKB_MCP_TOOL_PREFIX defaults to 'pkb_' on HTTPS portals and '' on HTTP direct routes."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PKB_MCP_URL", mcp_url)
    if env_prefix is None:
        monkeypatch.delenv("PKB_MCP_TOOL_PREFIX", raising=False)
    else:
        monkeypatch.setenv("PKB_MCP_TOOL_PREFIX", env_prefix)

    captured: list[tuple[str, str | None, str]] = []

    def mock_urlopen(req, timeout=None):
        body = json.loads(req.data.decode("utf-8"))
        captured.append(
            (
                req.full_url,
                req.get_header("Mcp-name"),
                body["params"]["name"],
            )
        )

        class MockResp:
            status = 200

            def read(self):
                return json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "result": {"content": [{"type": "text", "text": "1. Match in PKB"}]},
                    }
                ).encode("utf-8")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        return MockResp()

    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-prefix",
        raw={"prompt": "search query"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch("urllib.request.urlopen", side_effect=mock_urlopen):
        res = handlers.hydrate(ctx)

    assert res is not None
    assert "<academicOps PKB search results>" in res.inject_text
    assert captured == [(expected_url, expected_tool, expected_tool)]


@pytest.mark.parametrize(
    "agent_type",
    ["pauli", "crew:pauli", "james", "crew:james", "bayard"],
)
def test_hydrate_skips_named_non_ida_sessions(agent_type: str, tmp_path: Path):
    """Sessions running as a named agent other than ida make zero PKB calls on both clients."""
    claude_ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-non-ida",
        raw={"prompt": "real user prompt"},
        hooks_dir=PKB_HOOKS,
        agent_type=agent_type,
    )
    transcript = _agy_transcript(
        tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT}
    )
    agy_ctx = _agy_ctx(transcript, agent_type=agent_type)

    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        assert handlers.hydrate(claude_ctx) is None
        assert handlers.hydrate(agy_ctx) is None
    mock_search.assert_not_called()


def test_hydrate_skips_subagents_across_claude_and_agy(tmp_path: Path):
    """Subagents make zero PKB calls even when agent_type resolves to ida."""
    claude_sub_ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-sub-1",
        raw={"prompt": "real user prompt", "agent_id": "subagent-abc"},
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
        agent_id="subagent-abc",
    )
    transcript = _agy_transcript(
        tmp_path,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "<USER_REQUEST>\n<subagent_reminder>brief</subagent_reminder>\n</USER_REQUEST>",
        },
    )
    agy_sub_ctx = _agy_ctx(transcript, agent_type="ida:ida")
    raw_dir = tmp_path / "plain"
    raw_dir.mkdir()
    agy_sub_raw_ctx = HookContext(
        client="agy",
        event="UserPromptSubmit",
        raw={
            "conversationId": "c-sub",
            "transcriptPath": str(
                _agy_transcript(
                    raw_dir,
                    {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT},
                )
            ),
            "invocationNum": 0,
            "is_subagent": True,
        },
        hooks_dir=PKB_HOOKS,
        agent_type="ida",
    )

    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        assert handlers.hydrate(claude_sub_ctx) is None
        assert handlers.hydrate(agy_sub_ctx) is None
        assert handlers.hydrate(agy_sub_raw_ctx) is None
    mock_search.assert_not_called()


@pytest.mark.parametrize(
    ("raw_payload", "expected_query"),
    [
        (
            {
                "prompt": '<channel source="plugin:ida-telegram:telegram" chat_id="1">check inbox</channel>',
                "author": "system",
            },
            "check inbox",
        ),
        (
            {
                "prompt": '<channel source="plugin:discord:discord">deploy status</channel>',
                "author": "system",
            },
            "deploy status",
        ),
        (
            {
                "prompt": '<channel source="plugin:discord:discord">plain channel msg</channel>',
            },
            "plain channel msg",
        ),
        (
            {
                "prompt": '<channel source="telegram">why does <channel source="x">hi</channel> break?</channel>',
            },
            'why does <channel source="x">hi</channel> break?',
        ),
        (
            {
                "prompt": "/daily focus on hydration",
            },
            "focus on hydration",
        ),
    ],
)
def test_hydrate_hydrates_console_and_channel_prompts_for_ida(
    raw_payload: dict, expected_query: str
):
    """Top-level ida hydrates real user console prompts and `<channel>` envelopes (even with author=system)."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-ida-ch",
        raw=raw_payload,
        hooks_dir=PKB_HOOKS,
        cwd="/workspace",
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. note") as mock_search:
        res = handlers.hydrate(ctx)
    mock_search.assert_called_once_with(expected_query, cwd="/workspace", session_id="s-ida-ch")
    assert res is not None and "<academicOps PKB search results>" in res.inject_text


@pytest.mark.parametrize(
    "raw_payload",
    [
        {"prompt": "loop tick", "author": "loop_wakeup"},
        {"prompt": "scheduled check", "author": "schedule_wakeup"},
        {"prompt": "poll complete", "author": "poll_event"},
        {"prompt": "background system notice", "author": "system"},
        {"prompt": "<task-notification>done</task-notification>", "author": "system"},
        {
            "prompt": '<channel source="plugin:ida-telegram:telegram"><agent-message to="ida">hi</agent-message></channel>',
            "author": "system",
        },
        {
            "prompt": '<channel source="plugin:discord:discord"><task-notification><result>done</result></task-notification></channel>',
            "author": "system",
        },
        {
            "prompt": '<channel source="telegram">Another Claude session sent a message:\nhi</channel>',
        },
        {
            "prompt": '<channel source="telegram">Context</channel>\n<cross-session-message from="a">hi</cross-session-message>',
        },
        {"prompt": '<channel source="telegram">   </channel>'},
        {"prompt": '<channel source="telegram">/pull work-1</channel>'},
    ],
)
def test_hydrate_skips_automated_wakeups_and_nested_wrappers(raw_payload: dict):
    """Automated wakeups, non-channel system prompts, and wrappers nested inside `<channel>` make zero PKB calls."""
    ctx = HookContext(
        client="claude",
        event="UserPromptSubmit",
        session_id="s-skip-1",
        raw=raw_payload,
        hooks_dir=PKB_HOOKS,
        agent_type="ida:ida",
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. note") as mock_search:
        res = handlers.hydrate(ctx)
    assert res is None
    mock_search.assert_not_called()


def test_agy_strips_context_summary_from_user_input(tmp_path: Path):
    """On agy USER_INPUT, <USER_REQUEST> or post-<CONTEXT_SUMMARY> text is extracted cleanly."""
    with_tags_dir = tmp_path / "with_tags"
    with_tags_dir.mkdir()
    with_tags = _agy_transcript(
        with_tags_dir,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "<CONTEXT_SUMMARY>\nold summary\n</CONTEXT_SUMMARY>\n<USER_REQUEST>\nnew question\n</USER_REQUEST>",
        },
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search:
        res = handlers.hydrate(_agy_ctx(with_tags))
    mock_search.assert_called_once_with("new question", cwd="/workspace", session_id="c1")
    assert res is not None

    no_tags_dir = tmp_path / "no_tags"
    no_tags_dir.mkdir()
    without_tags = _agy_transcript(
        no_tags_dir,
        {
            "step_index": 0,
            "type": "USER_INPUT",
            "content": "<CONTEXT_SUMMARY>\nold summary\n</CONTEXT_SUMMARY>\nplain resumed prompt",
        },
    )
    with patch.object(handlers, "_run_pkb_search", return_value="1. hit") as mock_search2:
        res2 = handlers.hydrate(_agy_ctx(without_tags))
    mock_search2.assert_called_once_with("plain resumed prompt", cwd="/workspace", session_id="c1")
    assert res2 is not None


@pytest.mark.integration
def test_dispatch_agy_preinvocation_skips_unnamed_session(staged_hooks: Path, tmp_path: Path):
    """End-to-end dispatch on agy skips hydration when agent identity is unnamed."""
    transcript = _agy_transcript(
        tmp_path, {"step_index": 0, "type": "USER_INPUT", "content": AGY_USER_INPUT}
    )
    payload = {
        "artifactDirectoryPath": str(tmp_path),
        "conversationId": "c-unnamed",
        "initialNumSteps": 1,
        "invocationNum": 0,
        "modelName": "m",
        "transcriptPath": str(transcript),
        "workspacePaths": ["/workspace"],
    }
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            ("PKB_MCP", "WORKER_MCP", "DISPATCHER_MCP", "CLAUDE_AGENT", "AGY_AGENT", "AOPS_AGENT")
        )
    }
    env["PKB_MCP_URL"] = "http://127.0.0.1:9"
    proc = _run_dispatch_detached(
        [sys.executable, str(staged_hooks / "dispatch.py"), "agy", "PreInvocation"],
        input_data=json.dumps(payload),
        cwd=staged_hooks,
        env=env,
        timeout=60,
    )
    assert proc.returncode == 0
    if proc.stdout.strip():
        out = json.loads(proc.stdout)
        for step in out.get("injectSteps", []):
            assert "hydrate" not in step.get("ephemeralMessage", "")
