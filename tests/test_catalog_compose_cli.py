"""`specir catalog compose` escribe en el store del proyecto la composición de su catálogo:
sincroniza primero las specs del catálogo al store (`sync_catalog`: un `SpecDoc` por spec),
carga el catálogo con el loader, arma el `CatalogCompositionDoc` con sus categorías y
diagramas (en el orden del loader; un ítem por spec, con el id de su `SpecDoc`, que es el
`activeSpecId` de surface, con la descripción/notas/etiquetas/rótulo/nav de su vista; una
vista solo-`src` entra con su propio id y su `src` relativo a la raíz del proyecto), el
título del catálogo y los paneles `diagram`/`source` de surface, y lo crea o actualiza vía
`sldb.api`; una segunda corrida es no-op.

La aceptación de surface se comprueba sin node: `parse_screen_composition` replica en
Python, estructuralmente, a `parseScreenComposition`
(`surface/src/core/screen-composition.ts` de sldb): categorías con ítems
(`diagrams`/`items` con `id`) y paneles con `view`.
"""

from __future__ import annotations

from pathlib import Path

import sldb.api as api
import yaml
from click.testing import CliRunner

from specir.cli import main
from specir.models.catalog_composition import CatalogCompositionDoc
from specir.catalog.loader import load_catalog

def _spec(spec_id: str, title: str, diagram_type: str) -> dict:
    data = {"nodes": {"a": {"label": "A"}}, "edges": []} if diagram_type == "component" else {"start": "a", "steps": {"a": {"label": "A"}}, "end": "a"}
    return {"id": spec_id, "title": title, "type": diagram_type, "version": "0.1", "data": data}


# El id de cada spec es distinto del id de su vista a propósito: la composición debe
# llevar el id del `SpecDoc` que crea el sync, no el de la vista.
SPECS = {
    "alpha-spec": _spec("alpha-spec", "Alpha Spec", "component"),
    "beta-spec": _spec("beta-spec", "Beta Spec", "activity"),
    "gamma-spec": _spec("gamma-spec", "Gamma Spec", "component"),
    "delta-spec": _spec("delta-spec", "Delta Spec", "activity"),
    "epsilon-spec": _spec("epsilon-spec", "Epsilon Spec", "activity"),
    "zeta-spec": _spec("zeta-spec", "Zeta Spec", "activity"),
}

VISTAS = {
    "title": "Catálogo Demo",
    "project": "demo",
    "vistas": [
        {"id": "alpha", "title": "Alpha", "category": "Arquitectura", "specs": ["specs/alpha-spec.yml"],
         "desc": "La vista alpha", "notes": ["nota alpha"], "tags": ["arquitectura"], "lbl": "Rótulo alpha", "nav": "NavAlpha"},
        {"id": "beta", "title": "Beta", "category": "Flujos", "specs": ["specs/beta-spec.yml"]},
        {"id": "gamma", "title": "Gamma", "category": "Arquitectura", "specs": ["specs/gamma-spec.yml"]},
        {"id": "delta", "title": "Delta", "category": "Flujos", "specs": ["specs/delta-spec.yml", "specs/epsilon-spec.yml"]},
        {"id": "raw", "title": "Raw", "category": "Flujos", "src": "raw.mmd",
         "desc": "La vista cruda", "notes": ["nota cruda"], "tags": ["cruda"], "lbl": "Rótulo raw", "nav": "NavRaw"},
    ],
}

# `raw` va sin spec: su tipo ("activity") lo infiere el loader de su categoría ("flujo").
EXPECTED = [
    ("Arquitectura", [("alpha-spec", "Alpha Spec", "component"), ("gamma-spec", "Gamma Spec", "component")]),
    ("Flujos", [("beta-spec", "Beta Spec", "activity"), ("delta-spec", "Delta Spec", "activity"), ("epsilon-spec", "Epsilon Spec", "activity"), ("raw", "Raw", "activity")]),
]


def _panel_of(value, field):
    if not isinstance(value, dict) or not str(value.get("view", "")).strip():
        return None
    return {"view": str(value["view"]).strip(), "binds_to": str(value.get("binds_to", "")).strip(), "field": field}


def _panels_of(payload):
    if isinstance(payload.get("panels"), list):
        panels = [p for p in (_panel_of(p, "panels") for p in payload["panels"]) if p]
        return panels if len(panels) == len(payload["panels"]) else None
    return [p for p in (_panel_of(v, k) for k, v in payload.items()) if p]


def _item_of(raw):
    if not isinstance(raw, dict) or not str(raw.get("id", "")).strip():
        return None
    item_id = str(raw["id"]).strip()
    return {"id": item_id, "title": str(raw.get("title", "")).strip() or item_id, "diagram_type": str(raw.get("diagram_type", ""))}


def _category_of(raw):
    if not isinstance(raw, dict) or not str(raw.get("name", "")).strip():
        return None
    raw_items = raw.get("diagrams", raw.get("items"))
    if not isinstance(raw_items, list):
        return None
    items = [i for i in (_item_of(i) for i in raw_items) if i]
    return {"name": str(raw["name"]).strip(), "items": items} if items else None


def parse_screen_composition(payload):
    """Equivalente estructural en Python a `parseScreenComposition` de surface (sldb)."""
    if not isinstance(payload, dict):
        return None
    panels = _panels_of(payload)
    raw_categories = payload.get("categories") if isinstance(payload.get("categories"), list) else []
    categories = [c for c in (_category_of(c) for c in raw_categories) if c]
    if panels is None or not categories or not panels:
        return None
    return {
        "title": str(payload.get("title", "")).strip(),
        "categories": categories,
        "panels": panels,
        "description": str(payload.get("description", "")),
    }


def write_vistas(root: Path, vistas: dict = VISTAS) -> Path:
    (root / "specs").mkdir(parents=True, exist_ok=True)
    for spec_id, spec in SPECS.items():
        (root / "specs" / f"{spec_id}.yml").write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    (root / "raw.mmd").write_text("flowchart TD\n  a --> b\n", encoding="utf-8")
    config = root / "vistas.yml"
    config.write_text(yaml.safe_dump(vistas, allow_unicode=True), encoding="utf-8")
    return config


def stored_payload(store: Path, name: str) -> dict:
    return api.serialize_document(api.runtime_document(store, None, f"CatalogCompositionDoc/{name}"))["payload"]


def compose(config: Path, store: Path):
    return CliRunner().invoke(main, ["catalog", "compose", "--config", str(config), "--store", str(store)])


def test_compose_writes_the_catalog_composition_into_the_store(tmp_path: Path) -> None:
    config = write_vistas(tmp_path / "proj")
    store = tmp_path / "proj" / ".sldb"

    result = compose(config, store)

    assert result.exit_code == 0, result.output
    assert "created: CatalogCompositionDoc/demo-catalog-composition" in result.output
    # La vista solo-`src` entra (sin aviso de no montable) como ítem con su propio id.
    assert "not mountable" not in result.output
    rows = api.select_documents(store, {"model": "CatalogCompositionDoc"})
    assert [row["name"] for row in rows] == ["demo-catalog-composition"]
    # El sync dejó un `SpecDoc` por spec en el store (la vista solo-`src` no tiene ninguno).
    spec_doc_names = {row["name"] for row in api.select_documents(store, {"model": "SpecDoc"})}
    assert spec_doc_names == {spec_id for _name, diagrams in EXPECTED for spec_id, _title, _type in diagrams if spec_id != "raw"}
    assert "raw" not in spec_doc_names

    payload = stored_payload(store, "demo-catalog-composition")
    composition = CatalogCompositionDoc.model_validate(payload)
    loaded = load_catalog(config)
    # Las categorías y diagramas son los del loader, en su orden; un ítem por spec (la vista
    # `delta`, con dos specs, da dos), con el id de su `SpecDoc` —surface lo usa como
    # `activeSpecId`— y el título y tipo de ese `SpecDoc`.
    assert composition.title == loaded.title == "Catálogo Demo"
    assert [(c.name, [(d.id, d.title, d.diagram_type) for d in c.diagrams]) for c in composition.categories] == EXPECTED
    assert {d.id for c in composition.categories for d in c.diagrams} <= spec_doc_names | {"raw"}
    # Los campos del ítem vienen de su vista del loader (`desc`/`lbl`/`src` incluidos); el
    # `src` de la vista solo-src va relativo a la raíz del proyecto (la carpeta del store).
    by_id = {d.id: d for c in composition.categories for d in c.diagrams}
    alpha = by_id["alpha-spec"]
    assert (alpha.description, alpha.notes, alpha.tags, alpha.label, alpha.nav, alpha.src) == (
        "La vista alpha", ["nota alpha"], ["arquitectura", "project:demo", "type:component"], "Rótulo alpha", "NavAlpha", "",
    )
    raw = by_id["raw"]
    assert (raw.description, raw.notes, raw.tags, raw.label, raw.nav, raw.src) == (
        "La vista cruda", ["nota cruda"], ["cruda", "project:demo", "type:activity"], "Rótulo raw", "NavRaw", "raw.mmd",
    )
    assert composition.graph_editor.view == "diagram"
    assert composition.text_editor.view == "source"
    assert composition.text_editor.binds_to == "selected_node"

    # La forma que surface acepta: categorías con ítems y paneles con vista.
    parsed = parse_screen_composition(payload)
    assert parsed is not None
    assert parsed["title"] == "Catálogo Demo"
    assert parsed["categories"] == [
        {"name": name, "items": [{"id": spec_id, "title": title, "diagram_type": diagram_type} for spec_id, title, diagram_type in diagrams]}
        for name, diagrams in EXPECTED
    ]
    assert [(p["field"], p["view"]) for p in parsed["panels"]] == [("graph_editor", "diagram"), ("text_editor", "source")]


def test_a_second_compose_run_changes_nothing(tmp_path: Path) -> None:
    config = write_vistas(tmp_path / "proj")
    store = tmp_path / "proj" / ".sldb"
    first = compose(config, store)
    assert first.exit_code == 0, first.output
    document = tmp_path / "proj" / "specir" / "demo-catalog-composition.md"
    before = document.read_bytes()

    second = compose(config, store)

    assert second.exit_code == 0, second.output
    assert "unchanged: CatalogCompositionDoc/demo-catalog-composition" in second.output
    assert document.read_bytes() == before
    assert stored_payload(store, "demo-catalog-composition") == stored_payload(store, "demo-catalog-composition")


def test_compose_updates_the_document_when_the_catalog_changes(tmp_path: Path) -> None:
    config = write_vistas(tmp_path / "proj")
    store = tmp_path / "proj" / ".sldb"
    assert compose(config, store).exit_code == 0

    changed = {**VISTAS, "vistas": [*VISTAS["vistas"], {"id": "zeta", "title": "Zeta", "category": "Flujos", "specs": ["specs/zeta-spec.yml"]}]}
    write_vistas(tmp_path / "proj", changed)
    result = compose(config, store)

    assert result.exit_code == 0, result.output
    assert "updated: CatalogCompositionDoc/demo-catalog-composition" in result.output
    composition = CatalogCompositionDoc.model_validate(stored_payload(store, "demo-catalog-composition"))
    assert [(c.name, [d.id for d in c.diagrams]) for c in composition.categories] == [
        ("Arquitectura", ["alpha-spec", "gamma-spec"]),
        ("Flujos", ["beta-spec", "delta-spec", "epsilon-spec", "raw", "zeta-spec"]),
    ]
    # Y el `SpecDoc` de la spec nueva también quedó en el store.
    assert "zeta-spec" in {row["name"] for row in api.select_documents(store, {"model": "SpecDoc"})}
    # Y correrlo otra vez sobre el catálogo ya actualizado vuelve a ser no-op.
    assert "unchanged:" in compose(config, store).output
