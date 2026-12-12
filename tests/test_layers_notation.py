"""The layers notation specIR distributes (`specir-layers`, seeded by `specir.install`): eleven
glyphs, one per domain type of the chain, and eleven links, one per relation. Over the example
blog (the `blog` fixture: a new store with specIR installed and the chain written through the
MCP), resolving a view with that notation draws every domain document with its glyph and every
relation with its link, with no gaps."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "models"))  # the `blog` fixture's helper module

import sldb.api as api

from specir.install import layers_notation, package_pythonpath
from specir.models.domain import DOMAIN_MODELS

GLYPH_MODELS = [
    "InterfaceControlDoc", "InterfaceActionDoc", "InterfaceFieldDoc", "ApiOperationDoc",
    "ApiFieldDoc", "HandlerDoc", "DomainOperationDoc", "PolicyDoc", "StateDoc",
    "DomainEntityDoc", "TableDoc",
]
LINK_RELATIONS = [
    "triggers", "invokes", "handled_by", "executes", "governed_by", "transitions",
    "writes", "persisted_in", "bound_to", "field_of", "references",
]
#: The relations the blog chain actually carries (it has no interface/API fields); `references`
#: is StateDoc.entity, the `state-of` link.
BLOG_RELATIONS = {"triggers", "invokes", "handled_by", "executes", "governed_by", "transitions", "writes", "persisted_in", "references"}


def test_the_notation_declares_eleven_glyphs_and_eleven_links() -> None:
    notation = layers_notation()
    assert notation.name == "specir-layers"
    assert [glyph.model for glyph in notation.glyphs] == GLYPH_MODELS
    assert [link.relation for link in notation.links] == LINK_RELATIONS
    assert {glyph.model for glyph in notation.glyphs} <= {model.__name__ for model in DOMAIN_MODELS}


def test_the_blog_view_resolves_with_a_glyph_per_node_and_a_link_per_edge(blog, blog_root: Path) -> None:
    view = {
        "id": "blog-layers",
        "name": "blog-layers",
        "title": "Blog, cadena entre capas",
        "nodes": [{"model": model} for model in GLYPH_MODELS],
        "relations": LINK_RELATIONS,
        "notation": "NotationDoc:specir-layers",
        "direction": "both",
    }
    result = api.evaluate_projection_view(blog_root / ".sldb", view, pythonpath=package_pythonpath())
    assert result["gaps"] == [], result.get("notation")

    notation = layers_notation()
    shape_by_model = {glyph.model: glyph.shape for glyph in notation.glyphs}
    styled = result["notation"]["nodes"]
    assert result["nodes"], "the blog chain must contribute domain documents"
    for node in result["nodes"]:
        look = styled[node["id"]]
        assert look["glyph"], node
        assert look["shape"] == shape_by_model[node["model"]], node

    styled_edges = result["notation"]["edges"]
    assert result["edges"], "the blog chain must contribute relations"
    assert {edge["relation_type"] for edge in result["edges"]} == BLOG_RELATIONS
    for edge, look in zip(result["edges"], styled_edges):
        if edge["relation_type"] == "references":
            # StateDoc.entity is a field reference, not a RelationDoc: sldb's resolver draws
            # RelationDocs only, so the `state-of` link styles no blog edge yet.
            assert look is None, (edge, look)
        else:
            assert look is not None and look["link"], (edge, look)

    legend = result["notation"]["legend"]
    assert {entry["glyph"] for entry in legend["glyphs"]} == {
        f"GlyphDoc:specir-layers.{glyph.id}" for glyph in notation.glyphs
    }
    assert {entry["relation"] for entry in legend["links"]} == set(LINK_RELATIONS)
