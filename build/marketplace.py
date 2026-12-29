"""Marketplace manifest generation from build/marketplace.toml."""

import shutil
import tomllib
import zipfile
from pathlib import Path
from typing import Any

from build.context import CLIENTS
from build.errors import BuildError
from build.manifest import write_json
from build.tree import ignore

_REQUIRED_TOP = ("name", "description", "owner", "plugins")
_REQUIRED_PLUGIN = ("directory", "name", "description", "category")
_MARKETPLACE_SCHEMA = "https://anthropic.com/claude-code/marketplace.schema.json"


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


def _plugin_entry(
    entry: dict[str, Any], version: str, author_name: str, source: str
) -> dict[str, Any]:
    return {
        "name": entry["name"],
        "description": entry["description"],
        "version": version,
        "author": {"name": author_name},
        "source": source,
        "category": entry["category"],
    }


def _plugin_entries(
    decl: dict[str, Any],
    version: str,
    dist_root: Path,
    owner: dict[str, Any],
) -> list[dict[str, Any]]:
    author_name = owner.get("name", "")
    return [
        _plugin_entry(entry, version, author_name, f"./{entry['name']}-claude")
        for entry in decl["plugins"]
        if (dist_root / f"{entry['name']}-claude").exists()
    ]


def generate_local_marketplace(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/.claude-plugin/marketplace.json — `make install-dev`'s local channel."""
    out = dist_root / ".claude-plugin" / "marketplace.json"
    write_json(
        out,
        {
            "$schema": _MARKETPLACE_SCHEMA,
            "name": "aops",
            "description": f"{decl['name']} LOCAL dev build — distinct from the released '{decl['name']}' marketplace",
            "owner": {"name": "Local Dev"},
            "plugins": _plugin_entries(decl, version, dist_root, {"name": "Local Dev"}),
        },
    )
    return out


def generate_production_marketplace(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/marketplace-production.json — the marketplace index for a published copy of dist/."""
    out = dist_root / "marketplace-production.json"
    write_json(
        out,
        {
            "$schema": _MARKETPLACE_SCHEMA,
            "name": decl["name"],
            "description": decl["description"],
            "owner": decl["owner"],
            "plugins": _plugin_entries(decl, version, dist_root, decl["owner"]),
        },
    )
    return out


def _generate_channel_dist(
    decl: dict[str, Any],
    version: str,
    dist_root: Path,
    channel: str,
    client_order: tuple[str, ...],
) -> Path:
    channel_root = dist_root / channel
    if channel_root.exists():
        shutil.rmtree(channel_root)
    channel_root.mkdir(parents=True)

    author_name = decl["owner"].get("name", "")
    plugins = []
    for entry in decl["plugins"]:
        name = entry["name"]
        src = next(
            (
                dist_root / f"{name}-{c}"
                for c in client_order
                if (dist_root / f"{name}-{c}").exists()
            ),
            None,
        )
        if src is None:
            continue

        dst = channel_root / name
        shutil.copytree(src, dst, ignore=ignore())
        plugins.append(_plugin_entry(entry, version, author_name, f"./{name}"))

        zip_path = channel_root / f"{name}-v{version}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(dst.rglob("*")):
                if path.is_file():
                    zf.write(path, str(path.relative_to(channel_root)))

    label = "Cowork" if channel == "cowork" else "OpenClaw"
    write_json(
        channel_root / ".claude-plugin" / "marketplace.json",
        {
            "$schema": _MARKETPLACE_SCHEMA,
            "name": f"academicOps-{channel}",
            "description": f"{decl['name']} {label} channel — local directory marketplace",
            "owner": decl["owner"],
            "plugins": plugins,
        },
    )
    return channel_root


def generate_cowork_dist(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/cowork/ — local directory marketplace and upload zips from claude dists."""
    return _generate_channel_dist(decl, version, dist_root, "cowork", ("claude",))


def generate_openclaw_dist(decl: dict[str, Any], version: str, dist_root: Path) -> Path:
    """dist/openclaw/ — local directory marketplace and zips for OpenClaw."""
    return _generate_channel_dist(decl, version, dist_root, "openclaw", ("openclaw", "claude"))


def generate_agy_dist(decl: dict[str, Any], dist_root: Path) -> Path:
    """dist/plugins/ — Antigravity's native multi-plugin directory."""
    agy_root = dist_root / "plugins"
    if agy_root.exists():
        shutil.rmtree(agy_root)
    agy_root.mkdir(parents=True)

    for entry in decl["plugins"]:
        name = entry["name"]
        src = dist_root / f"{name}-agy"
        if src.exists():
            shutil.copytree(src, agy_root / name, ignore=ignore())
    return agy_root
