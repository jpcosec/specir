"""The self-contained HTML catalog of a registry (migrated from spec2viz's `deskops.render_deskops`
and `build_deskops`): the template (a local override next to the config, or the packaged
`templates/default.html` of IR12) filled with the navigation, the filter bar, the sections and the
page metadata, and the atoms of each view right before `</body>`.

With an `AnnotationsTarget` the page also reads and saves its annotations with `sldb serve`
(`annotations.py`); without one it is what spec2viz built."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

from specir.visual.catalog.annotations import AnnotationsTarget, annotations_script
from specir.visual.catalog.atoms import atoms_script, catalog_atoms
from specir.visual.catalog.loader import CatalogConfig, load_catalog
from specir.visual.catalog.sections import render_catalog_metadata, render_filter_bar, render_nav, render_sections


def catalog_template(catalog: CatalogConfig, base_dir: Path) -> str:
    """The local template the config names, if it exists; otherwise the packaged one."""
    local = base_dir / catalog.template if catalog.template else None
    if local and local.exists():
        print(f"specir: using local catalog template override: {local}", file=sys.stderr)
        return local.read_text(encoding="utf-8")
    return resources.files("specir.visual").joinpath("templates", "default.html").read_text(encoding="utf-8")


def _fill(template: str, catalog: CatalogConfig, base_dir: Path) -> str:
    nav, filters, sections = render_nav(catalog.items), render_filter_bar(catalog.items), render_sections(catalog.items, base_dir)
    values = {
        "{{NAV}}": nav, "{{FILTERS}}": filters, "{{SECTIONS}}": sections, "{{PROJECT_NAME}}": catalog.project_name,
        "{{BRAND_NAME}}": catalog.brand_name, "{{BRAND_SUBTITLE}}": catalog.brand_subtitle, "{{CATALOG_TITLE}}": catalog.title,
        "{{CATALOG_METADATA}}": render_catalog_metadata(catalog, catalog.items),
    }
    page = template
    for marker, value in values.items():
        page = page.replace(marker, value)
    if "{{FILTERS}}" not in template and "{{SECTIONS}}" in template:
        page = page.replace(sections, filters + sections, 1)
    return page


@dataclass(frozen=True)
class CatalogParams:
    """Los parámetros de la página del catálogo que viajan juntos de la CLI a `render_catalog`."""

    config_path: Path
    base_dir: Path | None = None
    atoms_dir: Path | None = None
    atoms_tags: list[str] | None = None
    strict_atoms: bool = False
    annotations: AnnotationsTarget | None = None


@dataclass(frozen=True)
class CatalogBuildParams:
    """`CatalogParams` más el archivo HTML de salida de `build_catalog`."""

    params: CatalogParams
    out_path: Path


def _catalog_params(params: CatalogParams | Path, args: tuple[Any, ...], kwargs: dict[str, Any]) -> CatalogParams:
    # Compatibilidad: la firma anterior recibía los campos sueltos (posicionales o por nombre).
    if isinstance(params, CatalogParams):
        if args or kwargs:
            raise TypeError("render_catalog: con CatalogParams no van argumentos sueltos")
        return params
    fields = ("base_dir", "atoms_dir", "atoms_tags", "strict_atoms", "annotations")
    values: dict[str, Any] = dict(zip(fields, args, strict=False))
    values.update(kwargs)
    return CatalogParams(params, **values)


def render_catalog(params: CatalogParams | Path, *args: Any, **kwargs: Any) -> str:
    """The catalog's HTML. `strict_atoms` turns an unknown `atoms:`/`refs:` id into sldb's
    `UnknownAtomError`; otherwise it is a warning on stderr and in the page. Acepta un
    `CatalogParams` o, por compatibilidad, la ruta y los campos sueltos como antes."""
    params = _catalog_params(params, args, kwargs)
    catalog = load_catalog(params.config_path)
    base_dir = params.base_dir if params.base_dir is not None else params.config_path.parent
    page = _fill(catalog_template(catalog, base_dir), catalog, base_dir)
    atoms = catalog_atoms(catalog.items, params.atoms_dir, params.atoms_tags, params.strict_atoms)
    page = page.replace("{{ATOMS_DB}}", "{}")
    tail = atoms_script(atoms, render_catalog_metadata(catalog, catalog.items))
    if params.annotations is not None:
        tail = annotations_script(params.annotations, catalog.title, catalog.project_name) + tail
    return page.replace("</body>", tail)


def build_catalog(params: CatalogBuildParams | Path, *args: Any, **kwargs: Any) -> Path:
    """Writes the catalog's HTML to `out_path`. Acepta un `CatalogBuildParams` o, por
    compatibilidad, la ruta de config, la de salida y los campos sueltos como antes."""
    if isinstance(params, CatalogBuildParams):
        if args or kwargs:
            raise TypeError("build_catalog: con CatalogBuildParams no van argumentos sueltos")
        build = params
    else:
        out_path, rest = args[0], args[1:]
        build = CatalogBuildParams(_catalog_params(params, rest, kwargs), out_path)
    build.out_path.write_text(render_catalog(build.params), encoding="utf-8")
    return build.out_path


__all__ = ["CatalogBuildParams", "CatalogParams", "build_catalog", "catalog_template", "render_catalog"]
