"""La composición de la pantalla del catálogo viaja como documento del store: specIR registra
`CatalogCompositionDoc` en su `PackageDeclaration` y siembra un documento con las categorías del
catálogo (con sus diagramas), el panel de grafo de surface (`diagram`) y el panel de texto
(`source`) ligado al nodo seleccionado. Después de install, el store tiene la composición y
valida contra el modelo de specIR.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import sldb.api as api
from pydantic import ValidationError

from specir.install import install, package_declaration
from specir.models.catalog_composition import (
    CatalogCompositionDoc,
    CatalogDiagram,
    categories_from_items,
)
from specir.own_notations import notation_paths
from specir.catalog.loader import CatalogItem
from specir.visual.notation_style import load_notation

SEED_PATH = "specir/catalog-composition.md"


def seed_payload() -> dict:
    seeds = [seed for seed in package_declaration().seeds if seed.document and seed.document["model"] == "CatalogCompositionDoc"]
    assert len(seeds) == 1
    assert seeds[0].path == SEED_PATH
    return seeds[0].document["payload"]


def test_the_declaration_registers_the_model_and_seeds_one_document() -> None:
    declared = package_declaration()
    assert "specir.models.catalog_composition:CatalogCompositionDoc" in [model.ref for model in declared.models]
    payload = seed_payload()
    CatalogCompositionDoc.model_validate(payload)


def test_the_seeded_categories_are_the_catalog_data_specir_already_has() -> None:
    composition = CatalogCompositionDoc.model_validate(seed_payload())
    # Cada notación propia es un diagrama del catálogo, agrupado por su tipo (su categoría).
    expected: dict[str, list[str]] = {}
    for path in notation_paths():
        notation = load_notation(path)
        expected.setdefault(notation.diagram_type, []).append(notation.name)
    assert {category.name: [diagram.id for diagram in category.diagrams] for category in composition.categories} == expected
    titles = {diagram.id: diagram.title for category in composition.categories for diagram in category.diagrams}
    for path in notation_paths():
        notation = load_notation(path)
        assert titles[notation.name] == notation.title


def test_the_panels_name_the_existing_surface_views() -> None:
    composition = CatalogCompositionDoc.model_validate(seed_payload())
    # `diagram` y `source` son las vistas de surface (workbench-router): grafo y texto.
    assert composition.graph_editor.view == "diagram"
    assert composition.text_editor.view == "source"
    # El editor de texto muestra el documento del nodo seleccionado en el grafo.
    assert composition.text_editor.binds_to == "selected_node"


def test_categories_from_items_groups_a_catalog_the_same_way_by_category_does() -> None:
    def item(id: str, category: str = "") -> CatalogItem:
        return CatalogItem(
            id=id, anchor_id=id, title=f"Title {id}", category=category, desc=f"Desc {id}",
            nav=f"Nav {id}", lbl=f"Lbl {id}", src=f"{id}.mmd", notes=[f"note {id}"], tags=[f"tag-{id}"],
            diagram_type="component", store_path="store.yml", source_base_dir=".",
        )

    categories = categories_from_items([item("a", "Arquitectura"), item("b", "Flujos"), item("c", "Arquitectura"), item("d")])
    assert [(category.name, [diagram.id for diagram in category.diagrams]) for category in categories] == [
        ("Arquitectura", ["a", "c"]),
        ("Flujos", ["b"]),
        ("Otras Vistas", ["d"]),
    ]
    assert categories[0].diagrams[0] == CatalogDiagram(
        id="a", title="Title a", diagram_type="component", description="Desc a",
        notes=["note a"], tags=["tag-a"], label="Lbl a", nav="Nav a", src="a.mmd",
    )
    # Sin los campos del loader, los nuevos quedan con su default vacío (la forma de surface no cambia).
    bare = categories_from_items([{"id": "x", "title": "X"}])[0].diagrams[0]
    assert bare == CatalogDiagram(id="x", title="X")
    assert (bare.description, bare.notes, bare.tags, bare.label, bare.nav, bare.src) == ("", [], [], "", "", "")
    first = categories[0].diagrams[0]
    assert (first.description, first.notes, first.tags, first.label, first.nav, first.src) == (
        "Desc a", ["note a"], ["tag-a"], "Lbl a", "Nav a", "a.mmd",
    )


def test_the_model_rejects_a_text_panel_not_bound_to_the_selected_node() -> None:
    payload = seed_payload()
    payload["text_editor"] = {"view": "source", "binds_to": "selected_diagram"}
    with pytest.raises(ValidationError):
        CatalogCompositionDoc.model_validate(payload)
    payload = seed_payload()
    payload["graph_editor"] = {"view": "editor-inventado", "binds_to": "selected_diagram"}
    with pytest.raises(ValidationError):
        CatalogCompositionDoc.model_validate(payload)
    payload = seed_payload()
    payload["categories"] = [{"name": "X", "diagrams": []}]
    with pytest.raises(ValidationError):
        CatalogCompositionDoc.model_validate(payload)


@pytest.fixture(scope="module")
def installed_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("catalog-composition-store")
    install(root / ".sldb")
    return root


def test_after_install_the_store_has_the_composition_valid_against_the_model(installed_store: Path) -> None:
    store = installed_store / ".sldb"
    rows = api.select_documents(store, {"model": "CatalogCompositionDoc"})
    assert [row["name"] for row in rows] == ["catalog-composition"]
    payload = api.serialize_document(api.runtime_document(store, None, "CatalogCompositionDoc/catalog-composition"))["payload"]
    composition = CatalogCompositionDoc.model_validate(payload)
    assert composition == CatalogCompositionDoc.model_validate(seed_payload())
    assert (installed_store / SEED_PATH).is_file()


def test_a_second_install_keeps_the_same_composition(installed_store: Path) -> None:
    report = install(installed_store / ".sldb")
    assert report.conflicts == []
    assert any(path == SEED_PATH for path in report.present)
    store = installed_store / ".sldb"
    payload = api.serialize_document(api.runtime_document(store, None, "CatalogCompositionDoc/catalog-composition"))["payload"]
    assert CatalogCompositionDoc.model_validate(payload) == CatalogCompositionDoc.model_validate(seed_payload())
