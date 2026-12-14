"""La notación ORCA (`src/specir/data/notations/orca.yml`, sembrada por `specir install` como un
yml más, sin código por notación): el objeto es la entidad, el atributo su `EntityAttributeDoc`,
la relación `relates_to` entre entidades y la llamada a la acción se arma con lo que ya existe
(la acción de interfaz que invoca, la operación de API, el handler, la operación de dominio que
ejecuta y escribe, y la tabla en que la entidad persiste). Sobre el blog extraído, una vista con
la notación se resuelve sin documentos sin glifo ni aristas sin link."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

import sldb.api as api
from conftest import REPO

sys.path.insert(0, str(REPO / "tests" / "extract"))
from extraction import documents, new_project  # noqa: E402

from specir.extract import extract, extract_frontend  # noqa: E402
from specir.install import notation_paths, package_pythonpath  # noqa: E402
from specir.visual.notation_style import load_notation  # noqa: E402

FRONTEND = REPO / "tests" / "fixtures" / "blog_frontend"
GLYPH_MODELS = ["DomainEntityDoc", "EntityAttributeDoc", "DomainOperationDoc", "InterfaceActionDoc", "ApiOperationDoc", "HandlerDoc", "TableDoc"]
LINK_RELATIONS = ["has_attribute", "relates_to", "persisted_in", "writes", "invokes", "handled_by", "executes"]


@pytest.fixture(scope="module")
def orca():
    return load_notation(REPO / "src" / "specir" / "data" / "notations" / "orca.yml")


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = new_project(tmp_path_factory.mktemp("orca"))
    extract(root)
    shutil.copytree(FRONTEND, root / "frontend")
    extract_frontend(root)
    return root


def test_orca_is_a_seeded_notation_with_objects_attributes_relations_and_actions(orca) -> None:
    assert REPO / "src" / "specir" / "data" / "notations" / "orca.yml" in list(notation_paths())
    assert orca.name == "orca"
    assert [glyph.model for glyph in orca.glyphs] == GLYPH_MODELS
    assert [link.relation for link in orca.links] == LINK_RELATIONS


def test_the_orca_view_shows_object_attributes_relations_and_actions_without_gaps(project, orca) -> None:
    held = documents(project)
    assert {d.payload["title"] for d in held.values() if d.model_name == "EntityAttributeDoc"} >= {"Post.title", "Comment.post"}
    view = {
        "id": "blog-orca",
        "name": "blog-orca",
        "title": "Blog, objetos y relaciones",
        "nodes": [{"model": model} for model in GLYPH_MODELS],
        "relations": LINK_RELATIONS,
        "notation": "NotationDoc:orca",
        "direction": "both",
    }
    result = api.evaluate_projection_view(project / ".sldb", view, pythonpath=package_pythonpath())
    assert result["gaps"] == [], result.get("notation")
    styled = result["notation"]["nodes"]
    assert result["nodes"], "the extracted blog must contribute documents"
    for node in result["nodes"]:
        look = styled[node["id"]]
        assert look["glyph"], node
    styled_edges = result["notation"]["edges"]
    assert result["edges"], "the extracted blog must contribute relations"
    assert {edge["relation_type"] for edge in result["edges"]} == set(LINK_RELATIONS)
    for edge, look in zip(result["edges"], styled_edges, strict=False):
        assert look is not None and look["link"], (edge, look)
    assert {edge["relation_type"] for edge in result["edges"] if edge["relation_type"] == "relates_to"} == {"relates_to"}
    legend = result["notation"]["legend"]
    assert {entry["glyph"] for entry in legend["glyphs"]} == {f"GlyphDoc:orca.{glyph.id}" for glyph in orca.glyphs}
    assert {entry["relation"] for entry in legend["links"]} == set(LINK_RELATIONS)
