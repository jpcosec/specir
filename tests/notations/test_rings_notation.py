"""La notación de anillos concéntricos (`src/specir/data/notations/rings.yml`, sembrada por
`specir install` como un yml más): el layout declara `style: rings` con el campo del eje
anillo y su orden (el centro partido `0a`/`0b` como sectores de un anillo); la forma, el
color y el contorno salen de los ejes clase, quien y estado por `encodings` sobre un único
glifo base, leídos de `extensions` del nodo; las aristas son las dependencias
(`depends_on`). Sobre el spec sintético `tests/fixtures/reader-html/piezas-anillos.yml`
(`type: rings`, sin `metadata.x-notation`), la vista resuelta trae cada nodo con su
anillo/sector y su `stroke_style`, y el layout de anillos intacto."""

from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path

import pytest
import yaml

import sldb.api as api
from sldb.api import resolve_view
from sldb.api import SpecSync

from specir.install import notation_paths
from specir.own_notations import default_notation_path
from specir.visual.notation_style import load_notation
from specir.visual.renderers.reader_html import find_export_script, render_reader_html
from specir.visual.exceptions import RenderError

REPO = Path(__file__).resolve().parents[2]
SPEC = REPO / "tests" / "fixtures" / "reader-html" / "piezas-anillos.yml"
NOTATION = REPO / "src" / "specir" / "data" / "notations" / "rings.yml"


@pytest.fixture(scope="module")
def rings():
    return load_notation(NOTATION)


def _resolved_view():
    root = Path(tempfile.mkdtemp(prefix="specir-rings-", dir="/dev/shm" if Path("/dev/shm").is_dir() else None))
    try:
        api.init_store(root)
        report = SpecSync(root / ".sldb", out_dir=root / "sldb" / "specs").sync(SPEC, notation=NOTATION)
        assert report.problems == [], report.problems
        return resolve_view(root / ".sldb", report.spec_id)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_rings_is_a_seeded_notation_with_the_rings_layout(rings) -> None:
    assert NOTATION in list(notation_paths())
    assert rings.name == "rings"
    assert rings.diagram_type == "rings"
    assert rings.layout == {
        "kind": "graph",
        "style": "rings",
        "ring_field": "extensions.anillo",
        "ring_order": [["0a", "0b"], "1", "2", "3"],
    }
    # un solo glifo base: forma, color y contorno por eje via encodings, sin glifos cruzados
    assert [glyph.id for glyph in rings.glyphs] == ["pieza"]
    by_property = {(enc.field, enc.property): enc.map for enc in rings.encodings}
    assert by_property[("extensions.clase", "shape")] == {
        "estructura": "circle", "operación": "box", "mecanismo": "diamond", "adaptador": "rounded-box"}
    assert by_property[("extensions.quien", "fill")]["núcleo"] == "backend-fill"
    assert by_property[("extensions.quien", "stroke")]["puerta"] == "storage-stroke"
    assert by_property[("extensions.estado", "stroke_style")] == {
        "decidido": "solid", "lectura": "dashed", "abierto": "open"}
    assert [link.relation for link in rings.links] == ["depends_on"]


def test_the_example_spec_resolves_with_shape_and_color_per_axis(rings) -> None:
    view = _resolved_view()
    assert view["layout"]["style"] == "rings"
    assert view["layout"]["ring_field"] == "extensions.anillo"
    assert view["layout"]["ring_order"] == [["0a", "0b"], "1", "2", "3"]
    assert view["layout"]["rings"][0] == {
        "ring": 0, "values": ["0a", "0b"],
        "sectors": [{"value": "0a", "sector": 0, "ring": 0}, {"value": "0b", "sector": 1, "ring": 0}],
    }

    by_label = {node["label"]: node for node in view["nodes"]}
    assert set(by_label) == {
        "Árbol de una fuente", "Leer", "Nodo", "Relación", "Anclaje",
        "Proyección", "Store", "git", "Modelo", "Vista",
    }
    # forma x clase, color x quien (relleno ya resuelto por la paleta default)
    assert by_label["Leer"]["shape"] == "box"
    assert by_label["Anclaje"]["shape"] == "diamond"
    assert by_label["git"]["shape"] == "rounded-box"
    assert by_label["Árbol de una fuente"]["shape"] == "circle"
    assert by_label["git"]["style"]["fill"] != by_label["Modelo"]["style"]["fill"]
    assert by_label["Modelo"]["style"]["fill"] != by_label["Leer"]["style"]["fill"]
    # el eje anillo viaja en los datos de cada nodo, con su valor declarado
    rings_of = {label: node["data"]["extensions"]["anillo"] for label, node in by_label.items()}
    assert rings_of["Leer"] == "0a" and rings_of["Nodo"] == "0b"
    assert rings_of["Anclaje"] == "1" and rings_of["git"] == "2" and rings_of["Vista"] == "3"
    # 0a y 0b son sectores del mismo anillo (0), no dos anillos
    ring_sector = {label: (node["ring"], node["sector"]) for label, node in by_label.items()}
    assert ring_sector["Leer"] == (0, 0) and ring_sector["Nodo"] == (0, 1)
    assert ring_sector["Anclaje"] == (1, 0) and ring_sector["Vista"] == (3, 0)
    # el contorno sale del eje estado por encoding
    assert by_label["Modelo"]["stroke_style"] == "open"
    assert by_label["Vista"]["stroke_style"] == "dashed"
    assert by_label["Leer"]["stroke_style"] == "solid"

    assert len(view["links"]) == 9
    assert {link["relation"] for link in view["links"]} == {"depends_on"}


def test_the_example_spec_is_rings_by_its_type_without_x_notation() -> None:
    spec = yaml.safe_load(SPEC.read_text(encoding="utf-8")) or {}
    metadata = spec.get("metadata") or {}
    assert spec.get("type") == "rings"
    assert "x-notation" not in metadata and "x-notation" not in (metadata.get("extensions") or {})
    assert default_notation_path("rings") == NOTATION


@pytest.mark.skipif(shutil.which("node") is None, reason="node no está en el PATH: el exportador del lector corre vía node")
def test_reader_html_draws_the_example_spec_in_rings() -> None:
    try:
        find_export_script()
    except RenderError as exc:
        pytest.skip(str(exc))
    page = render_reader_html(SPEC)
    assert "<svg" in page and 'class="nv-node' in page
    for text in ("Árbol de una fuente", "Anclaje", "Modelo"):
        assert text in page or re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)).count(text) or text.split()[0] in page, text
    # los anillos declarados del eje aparecen como elementos del dibujo; 0a/0b, como sectores
    assert 'data-ring="0a"' in page and 'data-ring="0b"' in page and 'data-ring="3"' in page
    # el nodo con estado=abierto se dibuja con el contorno abierto que declara su encoding
    assert 'data-stroke-style="open"' in page
