"""HTML de un solo archivo del modo lector de graph_ui, sin levantar su servidor.

graph_ui ya exporta ese HTML (1a88667): `GET /api/notation/export?format=html`
resuelve la vista con ``sldb.api.notations.resolve_view`` sobre el store y corre
``notation-export.mjs`` vía node, con el elk vendorizado. Nada de eso necesita el
servidor: la vista se puede resolver en un store temporal que este módulo crea
con ``SpecSync`` y el
script de node lee la vista por stdin y escribe el HTML por stdout. Este
renderer hace exactamente eso, sin servir nada: es el reemplazo del visor BPMN
autocontenido retirado para quien publica ``rendered/*.html``; la vista de un
`SpecDoc` ya sincronizado se dibuja con :func:`render_reader_html_view`.

El script se busca, en orden: en el directorio que se pase (``graph_ui_dir``),
en ``$SPECIR_GRAPH_UI_DIR``/``$GRAPH_UI_DIR``, en el paquete ``mindmap``
instalado de graph_ui (su ``package-dir`` es ``frontends/mindmap``, así que el
script vive en ``mindmap/views/specs/notation/``) y en el checkout hermano
``../UIs/graph_ui`` del workspace. Sin script o sin ``node`` en el PATH, el
error dice dónde poner cada cosa: specIR no reimplementa el exportador.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

from specir.visual.exceptions import RenderError
from specir.own_notations import default_notation_path

_ENV_VARS = ("SPECIR_GRAPH_UI_DIR", "GRAPH_UI_DIR")


def _script_in(base: Path) -> Path | None:
    """El ``notation-export.mjs`` dentro de ``base`` (raíz de graph_ui, su
    ``frontends/mindmap``, el paquete ``mindmap`` o el propio script)."""
    candidates = (
        base / "frontends" / "mindmap" / "views" / "specs" / "notation" / "notation-export.mjs",
        base / "views" / "specs" / "notation" / "notation-export.mjs",
        base / "notation-export.mjs",
    )
    return next((c for c in candidates if c.is_file()), None)


def _sibling_graph_ui() -> Path | None:
    repo_root = Path(__file__).resolve().parents[4]  # src/specir/visual/renderers -> repo
    for candidate in (repo_root.parent / "UIs" / "graph_ui", repo_root.parent / "graph_ui"):
        if _script_in(candidate):
            return candidate
    return None


def find_export_script(graph_ui_dir: str | Path | None = None) -> Path:
    """Dónde está el exportador de graph_ui (ver el docstring del módulo).

    Un ``graph_ui_dir`` explícito (argumento o variable de entorno) que no tenga
    el script es un error, no una pista ignorada: quien lo pasa quiere ese árbol.
    """
    wanted = graph_ui_dir or next((os.environ[v] for v in _ENV_VARS if os.environ.get(v)), None)
    if wanted is not None:
        script = _script_in(Path(wanted))
        if script is None:
            raise RenderError(
                f"graph_ui sin exportador en {wanted}: se busca notation-export.mjs bajo "
                "frontends/mindmap/views/specs/notation/ (commit 1a88667 de graph_ui)."
            )
        return script
    spec = importlib.util.find_spec("mindmap")
    if spec is not None:
        # El paquete mindmap de graph_ui es namespace (sin __init__.py): sus rutas
        # están en submodule_search_locations, no en origin.
        roots = [Path(p) for p in (spec.submodule_search_locations or ())]
        if spec.origin:
            roots.append(Path(spec.origin).resolve().parent)
        for root in roots:
            script = _script_in(root)
            if script is not None:
                return script
    sibling = _sibling_graph_ui()
    if sibling is not None:
        return _script_in(sibling)  # type: ignore[return-value]
    raise RenderError(
        "no se encuentra el exportador del modo lector de graph_ui: instala graph_ui "
        "(paquete mindmap), pasa su directorio con $SPECIR_GRAPH_UI_DIR o deja el checkout "
        "hermano en ../UIs/graph_ui junto a este repo."
    )


def _resolved_view(spec_path: Path) -> tuple[dict, str]:
    """La vista resuelta de ``spec_path`` en un store temporal (``resolve_view``)."""
    import sldb.api as api
    from sldb.api.notations import SpecSync, resolve_view

    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
    notation = default_notation_path(str(spec.get("type") or ""))
    root = Path(tempfile.mkdtemp(prefix="specir-reader-html-"))
    try:
        api.init_store(root)
        report = SpecSync(root / ".sldb", out_dir=root / "sldb" / "specs").sync(spec_path, notation=notation)
        return resolve_view(root / ".sldb", report.spec_id), report.spec_id
    finally:
        shutil.rmtree(root, ignore_errors=True)


def render_reader_html_view(view: dict, spec_id: str = "", graph_ui_dir: str | Path | None = None, skin: str = "light") -> str:
    """El HTML autocontenido del modo lector de graph_ui para una vista ya resuelta
    (`sldb.api.notations.resolve_view`): un solo archivo, sin red (SVG inline, CSS y
    zoom inline; el elk va vendorizado en graph_ui y lo carga node en proceso)."""
    script = find_export_script(graph_ui_dir)
    node = shutil.which("node")
    if not node:
        raise RenderError("node no está en el PATH: el exportador del modo lector (notation-export.mjs) corre vía node.")
    spec_id = spec_id or str(view.get("spec") or "")
    try:
        proc = subprocess.run(
            [node, str(script), "--format", "html", "--skin", skin, "--spec", spec_id],
            input=json.dumps(view, ensure_ascii=False).encode("utf-8"),
            capture_output=True,
            timeout=60,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise RenderError(f"No se pudo exportar {spec_id} al HTML del lector: {exc}") from exc
    if proc.returncode != 0:
        detail = proc.stderr.decode(errors="replace").strip()
        raise RenderError(f"El exportador del lector falló para {spec_id}: {detail or proc.returncode}")
    return proc.stdout.decode("utf-8")


def render_reader_html(spec_path: str | Path, graph_ui_dir: str | Path | None = None, skin: str = "light") -> str:
    """El HTML autocontenido del modo lector de graph_ui para un spec YAML: resuelve
    su vista en un store temporal (`_resolved_view`) y la dibuja con
    :func:`render_reader_html_view`."""
    view, spec_id = _resolved_view(Path(spec_path))
    return render_reader_html_view(view, spec_id, graph_ui_dir, skin)


class ReaderHtmlRenderer:
    """Marcador del selector: el lector de graph_ui se dibuja desde la vista
    resuelta del spec en su store, no desde la IR, así que no tiene ``render(ir)``;
    lo escribe ``render_to_file(..., renderer="reader-html")`` vía
    :func:`render_reader_html`, igual que el HTML del BPMN sale de ``render_file``."""

    def render(self, ir):  # noqa: ANN001 - espejo de los otros renderers
        raise RenderError(
            "reader-html dibuja la vista resuelta del spec (resolve_view + el exportador de graph_ui), "
            "no una IR: usa render_to_file(spec, renderer='reader-html') o `specir diagram render --renderer reader-html`."
        )


__all__ = ["ReaderHtmlRenderer", "find_export_script", "render_reader_html", "render_reader_html_view"]
