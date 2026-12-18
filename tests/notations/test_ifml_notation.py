"""La notación IFML (`src/specir/data/notations/ifml.yml`, sembrada por `specir install` como un
yml más, sin código por notación): contenedor de vista, componentes de vista, evento y flujo de
navegación. Sobre el frontend de ejemplo extraído, una vista con la notación se resuelve sin
documentos sin glifo ni aristas sin link."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

import sldb.api as api
from conftest import REPO

sys.path.insert(0, str(REPO / "tests" / "extract"))
sys.path.insert(0, str(REPO / "tests" / "ux"))
from extraction import new_project  # noqa: E402

from specir.extract import extract, extract_frontend  # noqa: E402
from shop import shop  # noqa: E402, F401  (a fixture)
from specir.install import notation_paths, package_pythonpath  # noqa: E402
from specir.visual.notation_style import load_notation  # noqa: E402

FRONTEND = REPO / "tests" / "fixtures" / "blog_frontend"
GLYPH_MODELS = ["InterfaceViewDoc", "InterfaceScreenDoc", "InterfaceControlDoc", "InterfaceFieldDoc", "InterfaceActionDoc",
                "InterfaceStateDoc", "InterfaceMachineDoc", "InterfaceInstanceDoc", "InterfaceComponentDoc", "ApiOperationDoc"]
#: The glyphs the extracted frontend produces documents for.
EXTRACTED = ("InterfaceScreenDoc", "InterfaceControlDoc", "InterfaceFieldDoc", "InterfaceActionDoc")
LINK_RELATIONS = ["belongs_to", "triggers", "navigates_to", "invokes", "instance_of", "appears_in", "uses_machine"]


@pytest.fixture(scope="module")
def ifml():
    return load_notation(REPO / "src" / "specir" / "data" / "notations" / "ifml.yml")


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = new_project(tmp_path_factory.mktemp("ifml"))
    extract(root)
    shutil.copytree(FRONTEND, root / "frontend")
    extract_frontend(root)
    return root


def test_ifml_is_a_seeded_notation_with_standard(ifml) -> None:
    assert REPO / "src" / "specir" / "data" / "notations" / "ifml.yml" in list(notation_paths())
    assert ifml.name == "ifml"
    assert ifml.standard.name == "IFML"
    assert [glyph.model for glyph in ifml.glyphs] == GLYPH_MODELS
    assert [link.relation for link in ifml.links] == LINK_RELATIONS


def test_the_ifml_view_resolves_without_documents_without_a_glyph(project, ifml) -> None:
    view = {
        "id": "blog-ifml",
        "name": "blog-ifml",
        "title": "Blog, pantallas y navegacion",
        "nodes": [{"model": model} for model in EXTRACTED],
        "relations": LINK_RELATIONS,
        "notation": "NotationDoc:ifml",
        "direction": "both",
    }
    result = api.evaluate_projection_view(project / ".sldb", view, pythonpath=package_pythonpath())
    assert result["gaps"] == [], result.get("notation")
    styled = result["notation"]["nodes"]
    assert result["nodes"], "the extracted frontend must contribute interface documents"
    for node in result["nodes"]:
        look = styled[node["id"]]
        assert look["glyph"], node
    styled_edges = result["notation"]["edges"]
    assert result["edges"], "the extracted frontend must contribute relations"
    assert {edge["relation_type"] for edge in result["edges"]} == {"belongs_to", "triggers", "navigates_to"}
    for edge, look in zip(result["edges"], styled_edges, strict=False):
        assert look is not None and look["link"], (edge, look)
    legend = result["notation"]["legend"]
    assert {entry["glyph"] for entry in legend["glyphs"]} == {f"GlyphDoc:ifml.{glyph.id}" for glyph in ifml.glyphs}
    assert {entry["relation"] for entry in legend["links"]} == set(LINK_RELATIONS)


def test_the_interface_views_of_the_shop_resolve_with_every_node_and_edge_drawn(shop) -> None:
    for name in ("view-specir-screens", "view-specir-view-states", "view-specir-bindings"):
        result = api.evaluate_projection_view(shop / ".sldb", f"st/ViewDoc/{name}", pythonpath=package_pythonpath())
        assert result["gaps"] == [], (name, result["gaps"])
        looks = result["notation"]["nodes"]
        assert result["nodes"] and all(looks[node["id"]]["glyph"] for node in result["nodes"]), name
        assert all(look and look["link"] for look in result["notation"]["edges"]), name
    states = api.evaluate_projection_view(shop / ".sldb", "st/ViewDoc/view-specir-view-states", pythonpath=package_pythonpath())
    views = [n["id"] for n in states["nodes"] if "view-list" in n["id"] and "Edge" not in n["id"]]
    assert views and states["notation"]["nodes"][views[0]]["glyph"].endswith("nested-view")
