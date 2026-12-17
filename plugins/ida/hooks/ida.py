#!/usr/bin/env python3
"""The ida plugin's one hook script. The event name is argv[1].

Every message is checked once, as its sender tries to finish it; the sender
revises. Nothing is checked on receipt.

- SessionStart, and SubagentStart for a sub-ida: load ACCOMMODATIONS.md.
- UserPromptSubmit: keep the prompt under its prompt_id, unless an agent or a
  notification wrote it. A kept prompt is the only `ask` ever sent.
- Stop: check the reply, with the prompt kept under the same prompt_id. No
  exact match means no ask, and the checker reports the ask as not assessed.
- SubagentStop and PreToolUse(SubagentHandback): check a sub-agent's report.
  In auto mode only the handback is delivered, so only the handback is checked.

The checker at $HEARSAY_URL knows nothing about Claude Code: this script posts
`claims` (and `ask`, when kept) to its neutral `POST /adjudicate` and turns the
plain result (verdict PASS, FAIL or UNAVAILABLE) into Claude Code's keys. A
first FAIL goes back to the sender with the findings and the Argdown; a revised
message that still fails goes through with one visible line. Unset,
unreachable, an error status (503 means the judge could not run), an
unreadable reply or slower than 45 s: one visible line, never a block. The
checker itself gives up at 40 s.
"""

import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(tempfile.gettempdir()) / "ida-hearsay"
NOT_FROM_THE_USER = (
    "<agent-message",
    "<task-notification",
    "<teammate-message",
    "<cross-session-message",
)


def _key(*parts: object) -> Path:
    return STATE / "-".join(re.sub(r"[^A-Za-z0-9_-]", "", str(p)) for p in parts)


def _accommodations(event: str) -> dict:
    text = (ROOT / "ACCOMMODATIONS.md").read_text(encoding="utf-8").strip()
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _unavailable(why: str) -> dict:
    return {
        "systemMessage": _one_line(
            f"Hearsay check unavailable ({why}). This reply was not checked."
        )
    }


def _why(err: Exception) -> str:
    if isinstance(getattr(err, "reason", err), TimeoutError):
        return "server timed out"
    if isinstance(err, urllib.error.HTTPError):
        try:  # a 503 carries the checker's own reason
            why = str(json.loads(err.read().decode() or "{}").get("reason") or "").strip()
        except (OSError, ValueError, AttributeError):
            why = ""
        return why.rstrip(". ") or f"server error {err.code}"
    if isinstance(err, (ValueError, AttributeError)):
        return "unexpected reply from the server"
    return "server not reachable"


def _sent_back(result: dict) -> str:
    """What the sender reads when its message is sent back: reason, findings, Argdown."""
    parts = [
        "Hearsay sent your reply back before it reached its reader. "
        + str(result.get("reason") or "").strip()
    ]
    findings = result.get("findings")
    if isinstance(findings, list) and findings:
        parts.append("\n".join(f"- {str(f).strip()}" for f in findings))
    argdown = str(result.get("argdown") or "").strip()
    if argdown:
        parts.append(argdown)
    parts.append(
        "Revise the reply to fix this, or say plainly what you cannot support, then finish again."
    )
    return "\n\n".join(parts)


def _check(message: str, revised: bool, ask: str | None = None) -> dict:
    base = os.environ.get("HEARSAY_URL", "").strip().rstrip("/")
    if not base:
        return _unavailable("HEARSAY_URL is not set")
    body = {"claims": message}
    if ask:
        body["ask"] = ask
    request = urllib.request.Request(
        f"{base}/adjudicate",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode() or "{}")
        verdict = result.get("verdict")
    except (OSError, ValueError, AttributeError) as err:
        return _unavailable(_why(err))
    if verdict == "PASS":
        return {}
    if verdict == "FAIL" and revised:  # one revision only; never loop
        why = str(result.get("reason") or "").strip()
        return {
            "systemMessage": _one_line(
                f"Hearsay: this reply still fails its check after one revision. {why}"
            )
        }
    if verdict == "FAIL":
        return {"decision": "block", "reason": _sent_back(result)}
    if verdict == "UNAVAILABLE":
        return _unavailable(
            str(result.get("reason") or "").strip().rstrip(". ") or "no reason given"
        )
    return _unavailable("unexpected reply from the server")


def _handback(payload: dict) -> dict:
    message = str((payload.get("tool_input") or {}).get("message", ""))
    if not message.strip():
        return {}
    marker = _key("handback", payload.get("session_id", ""), payload.get("agent_id", ""))
    revised = marker.exists()
    verdict = _check(message, revised)
    if verdict.pop("decision", None) == "block":
        STATE.mkdir(parents=True, exist_ok=True)
        marker.touch()
        verdict["hookSpecificOutput"] = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": verdict.pop("reason", ""),
        }
        return verdict
    marker.unlink(missing_ok=True)
    verdict.pop("reason", None)
    return verdict


def _keep_prompt(payload: dict) -> None:
    prompt = str(payload.get("prompt", ""))
    if not payload.get("prompt_id") or prompt.lstrip().startswith(NOT_FROM_THE_USER):
        return
    STATE.mkdir(parents=True, exist_ok=True)
    day_ago = time.time() - 86400
    for old in STATE.iterdir():
        try:
            if old.stat().st_mtime < day_ago:
                old.unlink()
        except OSError:
            pass  # another hook got there first
    _key(payload["prompt_id"]).write_text(prompt, encoding="utf-8")


def handle(event: str, payload: dict) -> dict:
    message = str(payload.get("last_assistant_message") or "")
    revised = bool(payload.get("stop_hook_active"))
    if event == "SessionStart":
        return _accommodations(event)
    if event == "SubagentStart":
        is_ida = str(payload.get("agent_type", "")).split(":")[-1] == "ida"
        return _accommodations(event) if is_ida else {}
    if event == "UserPromptSubmit":
        _keep_prompt(payload)
        return {}
    if event == "Stop" and message.strip():
        kept = _key(payload.get("prompt_id", ""))
        ask = (
            kept.read_text(encoding="utf-8")
            if payload.get("prompt_id") and kept.is_file()
            else None
        )
        return _check(message, revised, ask)
    if event == "SubagentStop" and message.strip() and payload.get("permission_mode") != "auto":
        return _check(message, revised)
    if event == "PreToolUse" and payload.get("tool_name") == "SubagentHandback":
        return _handback(payload)
    return {}


def main() -> int:
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        output = handle(event, json.loads(sys.stdin.read() or "{}"))
    except Exception as err:  # a broken hook must say so, not break the session
        output = {"systemMessage": f"ida {event} hook failed: {err}"}
    if output:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
