"""Behavior tests for argument-map render.py per-section Warrant Blocks.

Guards against silent regression where top-down `<+ <Rule>: sentence.` trees
(which compile with `pcs: []`, `description: None`, and edges in `relations[]`)
render empty or missing per-section Warrant Blocks with exit status 0.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_PATH = REPO_ROOT / "plugins" / "ida" / "skills" / "argument-map" / "scripts" / "render.py"

_spec = importlib.util.spec_from_file_location("argument_map_render", RENDER_PATH)
assert _spec is not None and _spec.loader is not None
_render = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_render)


def _warrant_texts(canvas: dict[str, Any]) -> dict[str, str]:
    return {
        elem["id"]: elem["originalText"]
        for elem in canvas["elements"]
        if elem["type"] == "text" and elem["id"].startswith("txt_w_")
    }


def test_section_warrant_block_populates_from_relations_and_member_text() -> None:
    ast = {
        "sections": [{"id": "s1", "title": "Summary", "level": 1}],
        "statements": {
            "Spike is retries": {
                "section": "s1",
                "tags": [],
                "members": [{"text": "Spike comes from retries.", "section": "s1"}],
            },
            "Slow spans hit 429": {
                "section": "s1",
                "tags": [],
                "members": [{"text": "Slow spans returned HTTP 429.", "section": "s1"}],
            },
        },
        "arguments": {
            "Concurrency vs quota": {
                "section": "s1",
                "description": None,
                "pcs": [],
                "tags": [],
                "members": [
                    {
                        "text": "Raising concurrency against a fixed quota causes retry storms.",
                        "section": "s1",
                    }
                ],
            }
        },
        "relations": [
            {
                "relationType": "support",
                "from": "Slow spans hit 429",
                "fromType": "equivalence-class",
                "to": "Concurrency vs quota",
                "toType": "argument",
            },
            {
                "relationType": "support",
                "from": "Concurrency vs quota",
                "fromType": "argument",
                "to": "Spike is retries",
                "toType": "equivalence-class",
            },
        ],
    }

    canvas = _render.build_excalidraw_canvas(ast, frontmatter={}, filter_section="s1")
    warrants = _warrant_texts(canvas)

    assert len(warrants) == 1
    body = next(iter(warrants.values()))
    assert "<Concurrency vs quota>" in body
    assert "Premises: [Slow spans hit 429]" in body
    assert "License → [Spike is retries]" in body
    assert "Raising concurrency against a fixed quota causes retry storms." in body


def test_section_warrant_block_matches_cross_section_rule_via_relations() -> None:
    ast = {
        "sections": [
            {"id": "s1", "title": "Summary", "level": 1},
            {"id": "s2", "title": "Detail", "level": 1},
        ],
        "statements": {
            "Main claim": {
                "section": "s1",
                "tags": [],
                "members": [{"text": "Main claim holds.", "section": "s1"}],
            },
            "Detail premise": {
                "section": "s2",
                "tags": [],
                "members": [{"text": "Detail premise holds.", "section": "s2"}],
            },
        },
        "arguments": {
            "Cross-section rule": {
                "section": "s2",
                "description": None,
                "pcs": [],
                "tags": [],
                "members": [{"text": "Detail premise warrants main claim.", "section": "s2"}],
            }
        },
        "relations": [
            {
                "relationType": "support",
                "from": "Detail premise",
                "fromType": "equivalence-class",
                "to": "Cross-section rule",
                "toType": "argument",
            },
            {
                "relationType": "support",
                "from": "Cross-section rule",
                "fromType": "argument",
                "to": "Main claim",
                "toType": "equivalence-class",
            },
        ],
    }

    canvas = _render.build_excalidraw_canvas(ast, frontmatter={}, filter_section="s1")
    warrants = _warrant_texts(canvas)

    assert list(warrants.keys()) == ["txt_w_cross_section_rule"]
    body = warrants["txt_w_cross_section_rule"]
    assert "Premises: [Detail premise]" in body
    assert "License → [Main claim]" in body
    assert "Detail premise warrants main claim." in body
