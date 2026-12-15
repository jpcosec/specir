"""Publish a catalog as a static HTML site: compose it into the store and export the
composition with `sldb.api.export_static_site`.

`specir catalog export --config <vistas.yml> --store <.sldb> --out <dir>` runs
`specir.catalog.compose.compose_catalog` (syncs the specs, writes the
`CatalogCompositionDoc`) and then exports that composition as the cover of a static
site: `index.html` with the categories and one page per `SpecDoc`. The item renderer
draws each `SpecDoc` with graph_ui's reader HTML (the equivalent of
`render_reader_html` over its resolved view: `resolve_view` in the store when the
`SpecDoc` carries a notation, or `render_reader_html` on its `spec_path` — synced in
a scratch store with the default notation for its type — when it does not, as with
specs synced from a catalog without a `notation:`); when graph_ui (or node) is not
available the renderer returns "" and the page keeps the document's own sheet.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import sldb.api as api
from sldb.api.notations import resolve_view

from specir.catalog.compose import MODEL_NAME, ComposeResult, compose_catalog, package_pythonpath
from specir.visual.renderers.reader_html import render_reader_html, render_reader_html_view


@dataclass(frozen=True)
class CatalogExportResult:
    """What an export run did: the composition it wrote and the site it published."""

    compose: ComposeResult
    out: Path
    pages: int
    files: tuple[str, ...]


def _store_path(store: Path) -> Path:
    """The `.sldb` directory from `--store` (the store itself or its project), as in compose."""
    given = Path(store)
    return given if given.name == ".sldb" else given / ".sldb"


def catalog_item_renderer(store: Path, pythonpath: str | None = None):
    """The `item_renderer` of `export_static_site` for a catalog: the reader HTML of
    graph_ui for each `SpecDoc` (its resolved view in `store`), "" for any other
    document and "" when the diagram cannot be drawn (no graph_ui/node, an
    unresolvable view): the exported page then keeps the document's sheet."""

    def render(document: Any) -> str:
        model = document.get("model") if isinstance(document, dict) else getattr(document, "model", None)
        if model != "SpecDoc":
            return ""
        name = str(document.get("name") if isinstance(document, dict) else getattr(document, "name", ""))
        try:
            view = resolve_view(store, name, pythonpath=pythonpath)
            return render_reader_html_view(view, name)
        except Exception:
            pass  # sin notación en el store: el spec se dibuja desde su archivo (ver abajo)
        spec_path = document.get("spec_path") if isinstance(document, dict) else getattr(document, "spec_path", None)
        candidates = [Path(spec_path)] if spec_path else []
        if spec_path and not Path(spec_path).is_absolute():
            candidates += [Path(store).parent / spec_path, Path(store) / spec_path]
        for candidate in candidates:
            if candidate.is_file():
                try:
                    return render_reader_html(candidate)
                except Exception:
                    break
        return ""  # graph_ui/node ausentes o vista no resoluble: ficha sin diagrama

    return render


def export_catalog(config: Path, store: Path, out: Path) -> CatalogExportResult:
    """Compose the catalog into the store and export its composition as a static site in `out`."""
    composed = compose_catalog(Path(config), Path(store))
    store_path = _store_path(Path(store))
    pythonpath = package_pythonpath()
    report = api.export_static_site(
        store_path,
        Path(out),
        cover_document=f"{MODEL_NAME}/{composed.name}",
        pythonpath=pythonpath,
        item_renderer=catalog_item_renderer(store_path, pythonpath),
    )
    return CatalogExportResult(compose=composed, out=Path(out), pages=len(report.pages), files=tuple(report.files))


__all__ = ["CatalogExportResult", "catalog_item_renderer", "export_catalog"]
