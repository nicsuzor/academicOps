"""Marketplace manifest generation from build/marketplace.toml.

## marketplace.toml schema

    name = "academicOps"
    description = "..."

    [owner]
    name = "Nicolas Suzor"
    email = "nic@suzor.net"

    [[plugins]]
    directory = "aops"     # plugins/<directory> — source dir, matches build.py's discovery
    name = "aops"           # marketplace name; ships as dist/<name>-<client> (or dist/<name> when unified = true)
    description = "..."
    category = "productivity"
    clients = ["claude", "openclaw"]  # optional; omitted means every client
    unified = true                    # optional; emit one dist/<name> with both manifests

`name`, `description`, `owner`, and `plugins` are all required top-level keys.
Every `[[plugins]]` entry requires `directory`, `name`, `description`, `category`.
`clients` limits the plugin to the listed clients: a build for any other client
skips it and deletes a stale dist/<name>-<client>, so nothing installs it there.
`unified = true` emits a single `dist/<name>/` directory carrying both
`.claude-plugin/plugin.json` and root `plugin.json` instead of per-client copies.
"""

import json
import shutil
import tomllib
import zipfile
from pathlib import Path
from typing import Any

from build.context import CLIENTS
from build.errors import BuildError
from build.tree import ignore

_REQUIRED_TOP = ("name", "description", "owner", "plugins")
_REQUIRED_PLUGIN = ("directory", "name", "description", "category")


def load_marketplace_toml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise BuildError(f"marketplace declaration not found: {path}")

    data: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
    for key in _REQUIRED_TOP:
        if key not in data:
            raise BuildError(f"{path}: missing required top-level key '{key}'")
    for entry in data["plugins"]:
        for key in _REQUIRED_PLUGIN:
            if key not in entry:
                raise BuildError(f"{path}: [[plugins]] entry missing '{key}': {entry}")
        if "unified" in entry:
            if not isinstance(entry["unified"], bool):
                raise BuildError(
                    f"{path}: [[plugins]] '{entry['directory']}' has unified {entry['unified']!r}; "
                    "expected a boolean"
                )
            if entry["unified"] and "clients" in entry:
                raise BuildError(
                    f"{path}: [[plugins]] '{entry['directory']}' cannot set both "
                    "'unified = true' and 'clients'"
                )
        if "clients" in entry:
            listed = entry["clients"]
            if (
                not isinstance(listed, list)
                or not listed
                or any(client not in CLIENTS for client in listed)
            ):
                raise BuildError(
                    f"{path}: [[plugins]] '{entry['directory']}' has clients {listed!r}; "
                    f"expected a non-empty list drawn from {list(CLIENTS)}"
                )
    return data


def _source_dir_name(entry: dict[str, Any], client: str) -> str:
    """Return the built dist subdirectory name for a marketplace entry and client."""
    name = entry["name"]
    return name if entry.get("unified") else f"{name}-{client}"


def _plugin_entries(
    decl: dict[str, Any],
    version: str,
    dist_root: Path,
    owner: dict[str, Any],
    *,
    source_prefix: str = "",
) -> list[dict[str, Any]]:
    plugins = []
    for entry in decl["plugins"]:
        name = entry["name"]
        dir_name = _source_dir_name(entry, "claude")
        if not (dist_root / dir_name).exists():
            continue  # not built this run — reflect only what actually shipped
        plugins.append(
            {
                "name": name,
                "description": entry["description"],
                "version": version,
                "author": {"name": owner.get("name", "")},
                "source": f"./{source_prefix}{dir_name}",
                "category": entry["category"],
            }
        )
    return plugins


def generate_local_marketplace(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/.claude-plugin/marketplace.json — `make install-dev`'s local channel,
    named `aops` so it's visibly distinct from the released marketplace."""
    data = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": "aops",
        "description": f"{decl['name']} LOCAL dev build — distinct from the released '{decl['name']}' marketplace",
        "owner": {"name": "Local Dev"},
        "plugins": _plugin_entries(decl, version, dist_root, {"name": "Local Dev"}),
    }
    out = dist_root / ".claude-plugin" / "marketplace.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return out


def generate_production_marketplace(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/marketplace-production.json — the marketplace index for a published copy of dist/."""
    data = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": decl["name"],
        "description": decl["description"],
        "owner": decl["owner"],
        "plugins": _plugin_entries(decl, version, dist_root, decl["owner"]),
    }
    out = dist_root / "marketplace-production.json"
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return out


def generate_cowork_dist(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/cowork/ — a local directory marketplace assembled from the built
    claude dists (Cowork's RemotePluginManager wipes github-source marketplaces
    on every restart, so a directory source is required), plus per-plugin
    upload zips for the manual path. The zip is the directory copy, verbatim."""
    cowork_root = dist_root / "cowork"
    if cowork_root.exists():
        shutil.rmtree(cowork_root)
    cowork_root.mkdir(parents=True)

    plugins = []
    for entry in decl["plugins"]:
        name = entry["name"]
        src = dist_root / _source_dir_name(entry, "claude")
        if not src.exists():
            continue

        dst = cowork_root / name
        shutil.copytree(src, dst, ignore=ignore())
        plugins.append(
            {
                "name": name,
                "description": entry["description"],
                "version": version,
                "author": {"name": decl["owner"].get("name", "")},
                "source": f"./{name}",
                "category": entry["category"],
            }
        )

        zip_path = cowork_root / f"{name}-v{version}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(dst.rglob("*")):
                if path.is_file():
                    zf.write(path, str(path.relative_to(cowork_root)))

    data = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": "academicOps-cowork",
        "description": f"{decl['name']} Cowork channel — local directory marketplace",
        "owner": decl["owner"],
        "plugins": plugins,
    }
    marketplace_dir = cowork_root / ".claude-plugin"
    marketplace_dir.mkdir(parents=True, exist_ok=True)
    (marketplace_dir / "marketplace.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
    return cowork_root


def generate_openclaw_dist(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/openclaw/ — a local directory marketplace assembled for OpenClaw
    runtime context, with per-plugin directories and distribution zips."""
    openclaw_root = dist_root / "openclaw"
    if openclaw_root.exists():
        shutil.rmtree(openclaw_root)
    openclaw_root.mkdir(parents=True)

    plugins = []
    for entry in decl["plugins"]:
        name = entry["name"]
        src = dist_root / _source_dir_name(entry, "openclaw")
        if not src.exists():
            src = dist_root / _source_dir_name(entry, "claude")
        if not src.exists():
            continue

        dst = openclaw_root / name
        shutil.copytree(src, dst, ignore=ignore())
        plugins.append(
            {
                "name": name,
                "description": entry["description"],
                "version": version,
                "author": {"name": decl["owner"].get("name", "")},
                "source": f"./{name}",
                "category": entry["category"],
            }
        )

        zip_path = openclaw_root / f"{name}-v{version}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(dst.rglob("*")):
                if path.is_file():
                    zf.write(path, str(path.relative_to(openclaw_root)))

    data = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": "academicOps-openclaw",
        "description": f"{decl['name']} OpenClaw channel — local directory marketplace",
        "owner": decl["owner"],
        "plugins": plugins,
    }
    marketplace_dir = openclaw_root / ".claude-plugin"
    marketplace_dir.mkdir(parents=True, exist_ok=True)
    (marketplace_dir / "marketplace.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )
    return openclaw_root


def generate_agy_dist(decl: dict[str, Any], dist_root: Path) -> Path:
    """dist/plugins/ — Antigravity's native multi-plugin directory.

    When `agy plugin install <dir-or-repo-url>` is given a root directory, its
    `installFromDirectory` checks `<dir>/plugins/` before falling back to
    `isBulkDirectory(<dir>)`. Without `dist/plugins/<name>`, bulk installation
    against the distribution root iterates all `<name>-agy`, `<name>-claude`,
    and `<name>-openclaw` directories in alphabetical order, and `claudeHandler`
    imports `<name>-claude` and `<name>-openclaw` over `<name>-agy` because all
    three declare `"name": "<name>"`. Populating `dist/plugins/<name>` from the
    built `<name>-agy` artifacts causes `agy plugin install` against the bare
    distribution root to install only the `agy` plugins.
    """
    agy_root = dist_root / "plugins"
    if agy_root.exists():
        shutil.rmtree(agy_root)
    agy_root.mkdir(parents=True)

    for entry in decl["plugins"]:
        name = entry["name"]
        src = dist_root / _source_dir_name(entry, "agy")
        if not src.exists():
            continue

        dst = agy_root / name
        shutil.copytree(src, dst, ignore=ignore())

    return agy_root
