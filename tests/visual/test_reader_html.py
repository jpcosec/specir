"""`--renderer reader-html`: el HTML de un solo archivo del modo lector de graph_ui, sin servidor.

El camino es el de graph_ui sin su HTTP (1a88667): store temporal con el spec,
vista resuelta con ``sldb.api.notations.resolve_view`` y ``notation-export.mjs``
vía node (elk vendorizado). La prueba parte de un spec sintético de actividad
con carriles (`tests/fixtures/reader-html/activity-carriles.yml`) y exige lo que
la tarea pide: un ``.html`` de un solo archivo que se abre sin red (sin
script/link/fetch/importmap ni ``src``/``href`` externos; el único ``http://``
admisible es el namespace del SVG y ``url(#…)`` apunta a defs internos) y que
nombra pool/carriles, pasos, la decisión, el merge y la nota del spec.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from specir.cli import main
from specir.visual.exceptions import RenderError
from specir.visual.render_file import render_to_file
from specir.visual.renderers.reader_html import find_export_script, render_reader_html

SPEC = Path(__file__).resolve().parents[1] / "fixtures" / "reader-html" / "activity-carriles.yml"

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node no está en el PATH: el exportador del lector corre vía node"
)


@pytest.fixture(scope="module", autouse=True)
def _exporter_available():
    try:
        find_export_script()
    except RenderError as exc:
        pytest.skip(str(exc))


EXTERNAL = re.compile(r"<script[^>]+src=|<link\b|importmap|fetch\(|@import|<img\b|(?:src|href)\s*=\s*[\"']https?://", re.I)


def _assert_self_contained(page: str):
    assert page.startswith("<!doctype html>") and "<svg" in page and 'class="nv-node' in page
    assert not EXTERNAL.search(page), page[:500]
    # Lo único con http:// es el namespace del SVG; url(…) solo mira a defs internos (#…).
    assert set(re.findall(r"https?://[^\s\"']+", page)) <= {"http://www.w3.org/2000/svg"}
    assert all(target.startswith("#") for target in re.findall(r"url\(([^)]+)\)", page))


def test_reader_html_names_lanes_steps_decision_merge_and_note():
    page = render_reader_html(SPEC)
    _assert_self_contained(page)
    for text in ("Autora", "Revisor", "redactar el informe", "corregir el informe", "publicar el informe"):
        assert text in page, text
    # La nota se parte en líneas <text> del SVG: se lee junta, sin etiquetas.
    drawn = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    assert "La nota va junto al paso que redacta." in drawn
    # Eventos y nodos del spec: hay nodos SVG por cada paso (initial incluido).
    assert page.count('class="nv-node') >= 5


def test_render_to_file_reader_html_writes_a_single_file(tmp_path):
    out = render_to_file(SPEC, out=tmp_path, renderer="reader-html")
    assert out.name == "activity-carriles.reader.html" and out.is_file()
    assert [p.name for p in tmp_path.iterdir()] == [out.name], "un solo archivo, sin red ni satélites"
    _assert_self_contained(out.read_text(encoding="utf-8"))


def test_cli_diagram_render_reader_html(tmp_path):
    r = CliRunner().invoke(main, ["diagram", "render", str(SPEC), "--out", str(tmp_path), "--renderer", "reader-html"])
    assert r.exit_code == 0, r.output
    assert (tmp_path / "activity-carriles.reader.html").is_file()
    assert "reader-html" in CliRunner().invoke(main, ["diagram", "render", "--help"]).output


def test_missing_graph_ui_dir_is_an_error_not_a_silent_fallback(tmp_path):
    with pytest.raises(RenderError, match="sin exportador"):
        find_export_script(tmp_path)
