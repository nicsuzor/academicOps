#!/usr/bin/env python3
"""Assembles dist/<marketplace-name>-<client>/ (or dist/<marketplace-name>/ when unified)
for every plugin and client.

Assembles dist/ output for each plugin and client. Stages, in order: inject, render
manifests, adapt to client, package. Then generate the marketplace manifests.

Usage (always as a module -- `python build/build.py` breaks the `build.*`
package imports):
    uv run python -m build.build                       # build everything, both clients
    uv run python -m build.build --plugins aops pkb     # build a subset
    uv run python -m build.build --clients claude       # one client only
    uv run python -m build.build --version              # print the version and exit
"""

import argparse
import json
import os
import shutil
import subprocess
import tarfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from build.clients import agy as agy_client
from build.clients import claude as claude_client
from build.clients import openclaw as openclaw_client
from build.context import CLIENTS, BuildContext, Plugin
from build.errors import BuildError
from build.manifest import merge_one_level, render_template, template_stem
from build.marketplace import (
    generate_agy_dist,
    generate_cowork_dist,
    generate_local_marketplace,
    generate_openclaw_dist,
    generate_production_marketplace,
    load_marketplace_toml,
)
from build.skills import validate_skills
from build.tree import (
    assert_no_build_artifacts,
    copytree_filtered,
    flatten_rules,
    ignore,
    mark_shebangs_executable,
)
from build.version import get_current_version, validate_version

CLIENT_ADAPTERS = {
    "claude": claude_client.adapt,
    "agy": agy_client.adapt,
    "openclaw": openclaw_client.adapt,
}

_STAGE_EXCLUDE_TOP = frozenset({"manifest"})  # manifest/ is rendered per client, never shipped raw

_DEFAULT_PLUGIN_DEPENDENCIES = (
    "pydantic>=2.0",
    "fastmcp>=2.13.1",
    "click>=8.2.0",
    "pyyaml>=6.0",
    "opentelemetry-sdk>=1.40.0",
    "opentelemetry-api>=1.20.0",
    "opentelemetry-exporter-otlp-proto-grpc>=1.40.0",
    "opentelemetry-exporter-otlp-proto-http>=1.40.0",
    "opentelemetry-exporter-otlp-json-file>=0.65b0",
    "requests>=2.32.0",
)


def _render_default_pyproject(plugin: Plugin, version: str) -> str:
    deps = "\n".join(f"  {json.dumps(dep)}," for dep in _DEFAULT_PLUGIN_DEPENDENCIES)
    return (
        "[project]\n"
        f"name = {json.dumps(plugin.marketplace_name)}\n"
        f"version = {json.dumps(version)}\n"
        f"description = {json.dumps(plugin.description)}\n"
        'requires-python = ">=3.11"\n'
        "dependencies = [\n"
        f"{deps}\n"
        "]\n"
    )


def discover_plugins(
    project_root: Path, decl: dict[str, Any], requested: list[str] | None
) -> list[Plugin]:
    declared = {entry["directory"]: entry for entry in decl["plugins"]}
    directories = requested if requested is not None else list(declared.keys())

    plugins = []
    for directory in directories:
        if directory not in declared:
            raise BuildError(f"'{directory}' is not declared in marketplace.toml [[plugins]]")
        source_dir = project_root / "plugins" / directory
        if not source_dir.exists():
            raise BuildError(f"plugin source missing: {source_dir} (declared as '{directory}')")
        plugins.append(
            Plugin(
                directory=directory,
                marketplace_name=declared[directory]["name"],
                description=declared[directory]["description"],
                category=declared[directory]["category"],
                source_dir=source_dir,
                clients=tuple(declared[directory].get("clients", CLIENTS)),
                unified=declared[directory].get("unified", False),
            )
        )
    return plugins


def _stage_plugin(plugin: Plugin, stage_dir: Path, version: str) -> None:
    """Stages 1-2: a client-agnostic copy built once, then reused for every client."""
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True)

    copytree_filtered(plugin.source_dir, stage_dir, exclude_top=_STAGE_EXCLUDE_TOP)
    flatten_rules(stage_dir / "rules", plugin.directory)
    validate_skills(stage_dir, plugin.directory)

    repo_root = plugin.source_dir.parent.parent
    plugin_pyproject = plugin.source_dir / "pyproject.toml"
    plugin_uvlock = plugin.source_dir / "uv.lock"

    # The OTel span pipeline and header helper are shared code (crew's lifecycle
    # tracing, native OTel header emission, and premise-check verdict spans), so
    # they live in lib/hooks/ and are injected like dispatch.py.
    staged_hooks_dir = stage_dir / "hooks"
    for hook_name in ("claude_code_tracer.py", "dispatch.py", "otel_headers_helper.py"):
        shared_hook = repo_root / "lib" / "hooks" / hook_name
        staged_hook = staged_hooks_dir / hook_name
        uses_dispatch = (staged_hooks_dir / "handlers.py").is_file()
        if uses_dispatch and shared_hook.is_file() and not staged_hook.exists():
            shutil.copy2(shared_hook, staged_hook)

    if plugin_pyproject.exists():
        shutil.copy2(plugin_pyproject, stage_dir / "pyproject.toml")
        if plugin_uvlock.exists():
            shutil.copy2(plugin_uvlock, stage_dir / "uv.lock")
    else:
        (stage_dir / "pyproject.toml").write_text(
            _render_default_pyproject(plugin, version),
            encoding="utf-8",
        )


def _render_manifests(
    plugin: Plugin, client: str, version: str, owner: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    """Stage 3."""
    manifest_dir = plugin.source_dir / "manifest"
    manifests: dict[str, dict[str, Any]] = {}

    if manifest_dir.exists():
        for template_path in sorted(manifest_dir.glob("*.json")):
            stem = template_stem(template_path)
            data = render_template(template_path, client)
            manifests[stem] = data

    base_plugin = {
        "name": plugin.marketplace_name,
        "description": plugin.description,
        "author": {"name": owner.get("name", "")},
        "license": "MIT",
    }

    plugin_data = base_plugin
    if "plugin" in manifests:
        plugin_data = merge_one_level(base_plugin, manifests["plugin"])

    plugin_data["version"] = version
    manifests["plugin"] = plugin_data

    return manifests


def _prune_empty_dirs(build_dir: Path) -> None:
    for dirpath in sorted(build_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if dirpath.is_dir() and not any(dirpath.iterdir()):
            dirpath.rmdir()


def _package(build_dir: Path, dist_root: Path) -> Path:
    """Stage 5: tar per build dir. Tarballs contain the directory itself at the
    archive root."""
    archive_path = dist_root / f"{build_dir.name}.tar.gz"
    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(build_dir, arcname=build_dir.name)
    return archive_path


def _finalize_and_package(build_dir: Path, dist_root: Path) -> Path:
    _prune_empty_dirs(build_dir)
    # A shipped `#!` file is an entry point; copy2 would otherwise ship it with
    # whatever mode the source repo happened to commit.
    mark_shebangs_executable(build_dir)
    assert_no_build_artifacts(build_dir)
    _package(build_dir, dist_root)  # stage 5
    return build_dir


def _build_plugin_client(
    plugin: Plugin,
    client: str,
    stage_dir: Path,
    dist_root: Path,
    version: str,
    owner: dict[str, Any],
) -> Path:
    adapter = CLIENT_ADAPTERS[client]  # build_all has checked the client

    build_dir = dist_root / f"{plugin.marketplace_name}-{client}"
    if build_dir.exists():
        shutil.rmtree(build_dir)
    shutil.copytree(stage_dir, build_dir, ignore=ignore())

    manifests = _render_manifests(plugin, client, version, owner)  # stage 3
    ctx = BuildContext(plugin=plugin, client=client, version=version, manifests=manifests)
    adapter(build_dir, ctx)  # stage 4

    return _finalize_and_package(build_dir, dist_root)


def _build_unified_plugin(
    plugin: Plugin,
    stage_dir: Path,
    dist_root: Path,
    version: str,
    owner: dict[str, Any],
) -> Path:
    """Assemble one client-agnostic dist/<name>/ carrying both `.claude-plugin/plugin.json`
    and root `plugin.json`."""
    build_dir = dist_root / plugin.marketplace_name
    if build_dir.exists():
        shutil.rmtree(build_dir)
    shutil.copytree(stage_dir, build_dir, ignore=ignore())

    if (build_dir / "agents").is_dir() or (build_dir / "commands").is_dir():
        raise BuildError(
            f"{plugin.directory}: unified plugins cannot ship client-specific agents/ or commands/"
        )

    claude_manifests = _render_manifests(plugin, "claude", version, owner)
    agy_manifests = _render_manifests(plugin, "agy", version, owner)
    if any(
        manifests.get(key)
        for manifests in (claude_manifests, agy_manifests)
        for key in ("hooks", "mcp", "auto-mode")
    ):
        raise BuildError(
            f"{plugin.directory}: unified plugins cannot ship client-specific hooks, mcp, or auto-mode manifests"
        )

    claude_manifest_path = build_dir / ".claude-plugin" / "plugin.json"
    claude_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    claude_manifest_path.write_text(
        json.dumps(claude_manifests["plugin"], indent=2) + "\n", encoding="utf-8"
    )
    (build_dir / "plugin.json").write_text(
        json.dumps(agy_manifests["plugin"], indent=2) + "\n", encoding="utf-8"
    )

    return _finalize_and_package(build_dir, dist_root)


def generate_image_metadata(
    project_root: Path,
    resolved_version: str,
    dist_root: Path,
    plugins_built: dict[str, list[Path]],
) -> Path:
    commit_sha = ""
    short_sha = ""
    is_dirty = False
    sha_res = subprocess.run(
        ["git", "-C", str(project_root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    commit_sha = sha_res.stdout.strip()
    short_sha = commit_sha[:8]
    status_res = subprocess.run(
        ["git", "-C", str(project_root), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=True,
    )
    is_dirty = bool(status_res.stdout.strip())

    dist_ref = os.environ.get("AOPS_DIST_REF", "dev")
    repo_url = os.environ.get("AOPS_REPO_URL", "https://github.com/nicsuzor/academicOps.git")
    built_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    plugins_map = {name: resolved_version for name in plugins_built}

    data = {
        "schema_version": "1.0",
        "aops_version": resolved_version,
        "dist_source": os.environ.get("AOPS_DIST_SOURCE", "local"),
        "commit_sha": commit_sha,
        "short_sha": short_sha,
        "is_dirty": is_dirty,
        "dist_ref": dist_ref,
        "repo_url": repo_url,
        "built_at": built_at,
        "plugins": plugins_map,
    }

    out_path = dist_root / ".aops-image-metadata.json"
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return out_path


def build_all(
    project_root: Path,
    dist_root: Path,
    *,
    marketplace_path: Path | None = None,
    clients: tuple[str, ...] = ("claude", "agy"),
    plugins: list[str] | None = None,
    version: str | None = None,
) -> dict[str, list[Path]]:
    for client in clients:
        if client not in CLIENT_ADAPTERS:
            raise BuildError(
                f"unknown client {client!r} -- expected one of {sorted(CLIENT_ADAPTERS)}"
            )
    marketplace_path = marketplace_path or (project_root / "build" / "marketplace.toml")
    decl = load_marketplace_toml(marketplace_path)
    resolved_version = version or get_current_version(project_root)
    try:
        validate_version(resolved_version)
    except ValueError as err:
        raise BuildError(str(err)) from err

    dist_root.mkdir(parents=True, exist_ok=True)
    stage_root = dist_root / ".stage"

    built: dict[str, list[Path]] = {}
    try:
        for plugin in discover_plugins(project_root, decl, plugins):
            stage_dir = stage_root / plugin.directory
            _stage_plugin(plugin, stage_dir, resolved_version)
            if plugin.unified:
                # Clean up stale per-client distributions left from before this
                # plugin became unified so they are not published or installed.
                for stale_client in CLIENTS:
                    shutil.rmtree(
                        dist_root / f"{plugin.marketplace_name}-{stale_client}",
                        ignore_errors=True,
                    )
                    (dist_root / f"{plugin.marketplace_name}-{stale_client}.tar.gz").unlink(
                        missing_ok=True
                    )
                if any(c in plugin.clients for c in clients):
                    build_dir = _build_unified_plugin(
                        plugin, stage_dir, dist_root, resolved_version, decl["owner"]
                    )
                    built.setdefault(plugin.marketplace_name, []).append(build_dir)
                continue
            for client in clients:
                if client not in plugin.clients:
                    # A dist left from before the plugin dropped this client
                    # would still be published and installed.
                    shutil.rmtree(
                        dist_root / f"{plugin.marketplace_name}-{client}", ignore_errors=True
                    )
                    continue
                build_dir = _build_plugin_client(
                    plugin, client, stage_dir, dist_root, resolved_version, decl["owner"]
                )
                built.setdefault(plugin.marketplace_name, []).append(build_dir)
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    if "claude" in clients or "openclaw" in clients:
        generate_local_marketplace(decl, resolved_version, dist_root)
        generate_production_marketplace(decl, resolved_version, dist_root)
        generate_cowork_dist(decl, resolved_version, dist_root)
        generate_openclaw_dist(decl, resolved_version, dist_root)
    if "agy" in clients:
        generate_agy_dist(decl, dist_root)

    generate_image_metadata(project_root, resolved_version, dist_root, built)

    return built


def main() -> None:
    parser = argparse.ArgumentParser(description="Build academicOps plugin distributions")
    parser.add_argument(
        "--plugins", nargs="+", default=None, help="Build only these plugin directories"
    )
    parser.add_argument(
        "--clients",
        nargs="+",
        default=list(CLIENTS),
        choices=list(CLIENTS),
    )
    parser.add_argument("--version", action="store_true", help="Print the current version and exit")
    parser.add_argument(
        "--set-version", type=str, default=None, help="Override the derived version"
    )
    parser.add_argument("--project-root", type=Path, default=None)
    parser.add_argument("--dist-root", type=Path, default=None)
    args = parser.parse_args()

    project_root = args.project_root or Path(__file__).resolve().parent.parent

    if args.version:
        print(get_current_version(project_root))
        return

    dist_root = args.dist_root or (project_root / "dist")
    built = build_all(
        project_root,
        dist_root,
        clients=tuple(args.clients),
        plugins=args.plugins,
        version=args.set_version,
    )
    for name, dirs in sorted(built.items()):
        print(f"✓ built {name}: " + ", ".join(d.name for d in dirs))


if __name__ == "__main__":
    main()
