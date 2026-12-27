#!/usr/bin/env python3
"""Run a live test client against a local loopback knowledge base in an isolated home."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

CHILD_ENV_ALLOWLIST = frozenset(
    {
        "PATH",
        "LANG",
        "LC_ALL",
        "LANGUAGE",
        "TERM",
        "TZ",
        "TMPDIR",
        "USER",
        "LOGNAME",
        "SHELL",
        "UV_CACHE_DIR",
        "CLAUDE_CODE_OAUTH_TOKEN",
        "CLAUDE_CODE_PLUGIN_CACHE_DIR",
        "CLAUDE_CODE_PLUGIN_SEED_DIR",
        "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS",
        "DISABLE_AUTOUPDATER",
        "MCP_TIMEOUT",
        "MCP_TOOL_TIMEOUT",
    }
)


def _die(msg: str) -> int:
    print(f"isolated_test_kb: {msg}", file=sys.stderr)
    return 2


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _clean_settings(src: Path) -> dict[str, Any]:
    if not src.is_file():
        return {}
    loaded = json.loads(src.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        return {}
    for key in ("mcpServers", "env", "pluginConfigs"):
        loaded.pop(key, None)
    return loaded


def _symlink_existing(src_dir: Path, dst_dir: Path, names: tuple[str, ...]) -> None:
    for name in names:
        src, dst = src_dir / name, dst_dir / name
        if src.exists() and not dst.exists():
            dst.symlink_to(src)


def _prepare_claude(home: Path, url: str, src_claude: Path, cwd: Path) -> list[str]:
    claude_dir = home / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)
    _symlink_existing(src_claude, claude_dir, (".credentials.json", "plugins", "rules"))
    (claude_dir / "settings.json").write_text(
        json.dumps(_clean_settings(src_claude / "settings.json"), indent=2) + "\n",
        encoding="utf-8",
    )
    mcp = {"pkb": {"type": "http", "url": url}}
    (claude_dir / ".claude.json").write_text(
        json.dumps(
            {
                "hasCompletedOnboarding": True,
                "bypassPermissionsModeAccepted": True,
                "projects": {
                    str(cwd): {
                        "hasTrustDialogAccepted": True,
                        "hasCompletedProjectOnboarding": True,
                    }
                },
                "mcpServers": mcp,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    mcp_path = home / "mcp.json"
    mcp_path.write_text(json.dumps({"mcpServers": mcp}, indent=2) + "\n", encoding="utf-8")
    return ["claude", "--strict-mcp-config", "--mcp-config", str(mcp_path)]


def _prepare_agy(home: Path, url: str, src_gemini: Path, cwd: Path) -> list[str]:
    gemini_dir = home / ".gemini"
    cfg_dir, cli_dir = gemini_dir / "config", gemini_dir / "antigravity-cli"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cli_dir.mkdir(parents=True, exist_ok=True)
    _symlink_existing(
        src_gemini,
        gemini_dir,
        (
            "google_account_id",
            "google_accounts.json",
            "installation_id",
            "jetski-standalone-oauth-token",
            "oauth_creds.json",
            "trustedFolders.json",
        ),
    )
    _symlink_existing(
        src_gemini / "config", cfg_dir, ("plugins", "config.json", "import_manifest.json")
    )
    _symlink_existing(src_gemini / "antigravity-cli", cli_dir, ("antigravity-oauth-token",))
    (cfg_dir / "mcp_config.json").write_text(
        json.dumps({"mcpServers": {"pkb": {"serverUrl": url}}}, indent=2) + "\n",
        encoding="utf-8",
    )
    settings = _clean_settings(src_gemini / "antigravity-cli" / "settings.json")
    settings["trustedWorkspaces"] = sorted({*(settings.get("trustedWorkspaces") or []), str(cwd)})
    (cli_dir / "settings.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return ["agy", "--gemini_dir", str(gemini_dir)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pkb-bin", default=os.environ.get("PKB_BIN", ""), help="Local pkb binary.")
    ap.add_argument("--seed-dir", help="Optional directory of markdown test fixtures to copy.")
    ap.add_argument("--client", choices=("claude", "agy"), required=True)
    ap.add_argument("--cwd", help="Working directory for the test client.")
    ap.add_argument("client_args", nargs=argparse.REMAINDER, help="Client flags after `--`.")
    args = ap.parse_args(argv)

    client_args = args.client_args[1:] if args.client_args[:1] == ["--"] else args.client_args
    if not client_args:
        return _die("supply client arguments after `--`")
    pkb_bin = Path(args.pkb_bin).expanduser() if args.pkb_bin.strip() else None
    if pkb_bin is None or not pkb_bin.is_file() or not os.access(pkb_bin, os.X_OK):
        return _die("missing executable --pkb-bin / PKB_BIN (refusing fallback to PKB_MCP_URL)")

    cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd().resolve()
    with tempfile.TemporaryDirectory(prefix="aops-test-kb-") as tmp:
        root = Path(tmp)
        kb_dir, state_dir, home = root / "kb", root / "state", root / "home"
        if args.seed_dir:
            shutil.copytree(Path(args.seed_dir).resolve(), kb_dir)
        else:
            kb_dir.mkdir()
        state_dir.mkdir()

        pkb_env = {
            "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
            "HOME": str(state_dir),
            "ACA_DATA": str(kb_dir),
            "PKB_DB_PATH": str(state_dir / "vectors.bin"),
            "AOPS_DUMMY_EMBEDDER": "1",
        }
        reindex = subprocess.run(
            [str(pkb_bin), "reindex"], env=pkb_env, capture_output=True, text=True
        )
        if reindex.returncode != 0:
            return _die(f"pkb reindex failed: {reindex.stderr.strip()}")

        port = _free_loopback_port()
        url = f"http://127.0.0.1:{port}/mcp"
        proc = subprocess.Popen(
            [
                str(pkb_bin),
                "mcp",
                "--http",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--allowed-hosts",
                "localhost,127.0.0.1,::1",
            ],
            env=pkb_env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            deadline = time.monotonic() + 15.0
            while True:
                if proc.poll() is not None:
                    err = proc.stderr.read().strip() if proc.stderr else ""
                    return _die(f"pkb exited early (rc={proc.returncode}): {err}")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        break
                except OSError:
                    if time.monotonic() >= deadline:
                        return _die(f"timed out waiting for local pkb on 127.0.0.1:{port}")
                    time.sleep(0.1)

            src_home = Path.home()
            if args.client == "claude":
                src_claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (src_home / ".claude"))
                prefix_cmd = _prepare_claude(home, url, src_claude, cwd)
            else:
                src_gemini = Path(os.environ.get("GEMINI_CLI_HOME") or src_home) / ".gemini"
                prefix_cmd = _prepare_agy(home, url, src_gemini, cwd)

            child_env = {k: os.environ[k] for k in CHILD_ENV_ALLOWLIST if k in os.environ}
            child_env.update(
                {
                    "HOME": str(home),
                    "GEMINI_CLI_HOME": str(home),
                    "XDG_CACHE_HOME": str(home / ".cache"),
                    "XDG_DATA_HOME": str(home / ".local" / "share"),
                    "PKB_MCP_URL": url,
                    "PKB_MCP_TOOL_PREFIX": "",
                }
            )
            if args.client == "claude":
                child_env["CLAUDE_CONFIG_DIR"] = str(home / ".claude")

            return subprocess.run(
                [*prefix_cmd, *client_args], cwd=str(cwd), env=child_env
            ).returncode
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
