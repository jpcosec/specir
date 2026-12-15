"""`specir catalog export` publica el catálogo como sitio HTML estático: compone la
composición del catálogo en el store (`specir catalog compose`) y la exporta con
`sldb.api.export_static_site` (cover = esa composición, una página por `SpecDoc`, con el
diagrama embebido del lector de graph_ui cuando está disponible; sin graph_ui, la página
queda con la ficha del documento).

La página vieja del catálogo (the former catalog page package) ya no existe: este módulo es su
reemplazo y comprueba además que el comando retirado no responde.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from click.testing import CliRunner

from specir.cli import main
from specir.visual.exceptions import RenderError
from specir.visual.renderers.reader_html import find_export_script


def _spec(spec_id: str, title: str, diagram_type: str) -> dict:
    data = {"nodes": {"a": {"label": "A"}}, "edges": []} if diagram_type == "component" else {"start": "a", "steps": {"a": {"label": "A"}}, "end": "a"}
    return {"id": spec_id, "title": title, "type": diagram_type, "version": "0.1", "data": data}


def write_catalog(root: Path) -> Path:
    (root / "specs").mkdir(parents=True, exist_ok=True)
    for spec_id, title, kind in (("alpha-spec", "Alpha Spec", "component"), ("beta-spec", "Beta Spec", "activity")):
        (root / "specs" / f"{spec_id}.yml").write_text(yaml.safe_dump(_spec(spec_id, title, kind), allow_unicode=True), encoding="utf-8")
    config = root / "vistas.yml"
    config.write_text(yaml.safe_dump({
        "title": "Catálogo Demo",
        "project": "demo",
        "vistas": [
            {"id": "alpha", "title": "Alpha", "category": "Arquitectura", "specs": ["specs/alpha-spec.yml"]},
            {"id": "beta", "title": "Beta", "category": "Flujos", "specs": ["specs/beta-spec.yml"]},
        ],
    }, allow_unicode=True), encoding="utf-8")
    return config


def _graph_ui_available() -> bool:
    try:
        find_export_script()
    except RenderError:
        return False
    import shutil
    return shutil.which("node") is not None


def test_catalog_export_publishes_the_composition_as_a_static_site(tmp_path: Path) -> None:
    config = write_catalog(tmp_path / "proj")
    store = tmp_path / "proj" / ".sldb"
    out = tmp_path / "site"

    result = CliRunner().invoke(main, ["catalog", "export", "--config", str(config), "--store", str(store), "--out", str(out)])

    assert result.exit_code == 0, result.output
    index = (out / "index.html").read_text(encoding="utf-8")
    assert "Catálogo Demo" in index
    assert "Arquitectura" in index and "Flujos" in index
    pages = sorted(out.glob("*.html"))
    assert [p.name for p in pages] == ["index.html", "search.html"] or len(pages) >= 4
    # Una página por SpecDoc de la composición, con su ficha (título).
    bodies = {p.name: p.read_text(encoding="utf-8") for p in pages}
    assert any("Alpha Spec" in body for body in bodies.values())
    assert any("Beta Spec" in body for body in bodies.values())
    # La composición quedó sembrada en el store (el cover de la exportación).
    assert (tmp_path / "proj" / "specir" / "demo-catalog-composition.md").is_file()
    if _graph_ui_available():
        # El diagrama del lector de graph_ui va embebido en la página del SpecDoc.
        assert any("<svg" in body for body in bodies.values()), "sin diagrama embebido pese a graph_ui disponible"


def test_catalog_export_without_graph_ui_keeps_the_document_sheet(tmp_path: Path, monkeypatch) -> None:
    import specir.catalog.static_site as static_site

    def _missing(*args, **kwargs):
        raise RenderError("sin graph_ui")

    monkeypatch.setattr(static_site, "render_reader_html_view", _missing)
    config = write_catalog(tmp_path / "proj")
    store = tmp_path / "proj" / ".sldb"
    out = tmp_path / "site"

    result = static_site.export_catalog(config, store, out)

    assert result.pages == 2
    assert (out / "index.html").is_file()
    bodies = [p.read_text(encoding="utf-8") for p in out.glob("*.html")]
    assert any("Alpha Spec" in body for body in bodies)


def test_catalog_export_embeds_the_reader_diagram_when_graph_ui_is_available(tmp_path: Path, monkeypatch) -> None:
    import shutil
    if shutil.which("node") is None:
        import pytest
        pytest.skip("node no está en el PATH")
    # Un exportador de graph_ui de mentira: el script que `find_export_script` acepta en la raíz.
    fake = tmp_path / "graph_ui"
    fake.mkdir()
    (fake / "notation-export.mjs").write_text(
        "let d='';process.stdin.on('data',c=>d+=c).on('end',()=>{console.log('<svg data-fake-diagram>'+d+'</svg>')});\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("SPECIR_GRAPH_UI_DIR", str(fake))
    config = write_catalog(tmp_path / "proj")
    out = tmp_path / "site"

    result = CliRunner().invoke(main, ["catalog", "export", "--config", str(config), "--store", str(tmp_path / "proj" / ".sldb"), "--out", str(out)])

    assert result.exit_code == 0, result.output
    bodies = [p.read_text(encoding="utf-8") for p in out.glob("*.html")]
    assert any("data-fake-diagram" in body and "alpha-spec" in body for body in bodies)


def test_catalog_build_no_longer_exists(tmp_path: Path) -> None:
    config = write_catalog(tmp_path / "proj")
    for args in (["build", "--config", str(config), "--out", str(tmp_path / "x.html")],
                 ["catalog", "build", "--config", str(config), "--out", str(tmp_path / "x.html")]):
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 2, (args, result.output)
        assert "No such command" in result.output
    help_out = CliRunner().invoke(main, ["catalog", "--help"]).output
    assert "export" in help_out and "compose" in help_out
