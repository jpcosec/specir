"""Render a spec file to an output file, with its provenance header (migrated from
`spec2viz.render_to_file` and its helpers).

The spec is loaded and validated by sldb (`sldb.api.notations.load_spec`/`validate_spec`, D3),
compiled by specIR's compilers (IR11) and drawn by specIR's renderers. A text output carries a header
that names its spec and the specIR command that validates it; a BPMN output is written twice, as
`<stem>.bpmn` (the XML) and `<stem>.bpmn.html` (the offline bpmn-js viewer).

For `component`, `state`, `deployment` and `sequence` with a text renderer (`plantuml`, `mermaid`,
`d2`) the renderer reads sldb's resolved view instead of the IR: the view is resolved in a scratch
store (`SpecSync` + `resolve_view`, as in `catalog.views._scratch_view`, the repository is not
touched) and handed to the renderer as a dict. `class`, `activity`, `component_view_matrix` and
`bpmn` stay on the IR (the view does not carry what they need yet, declared in
`renderers/view_plantuml.py` / `view_d2.py`). If the scratch view cannot be resolved for a covered
type, the IR renderer is used as a fallback so a renderable spec never stops rendering."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

import sldb.api as sldb_api
from sldb.api.notations import SpecSync, load_spec, resolve_view, validate_spec

from specir.visual.compilers import compile_ir
from specir.visual.ir import ComponentIR, DeploymentIR, SequenceIR, StateIR
from specir.visual.renderers import DEFAULT_RENDERER, EXT_MAP, render
from specir.visual.spec_models import BaseDiagram

#: Diagram types whose resolved view the text renderers read (see the module docstring).
_VIEW_DIAGRAM_TYPES = {ComponentIR: "component", StateIR: "state", DeploymentIR: "deployment", SequenceIR: "sequence"}
_VIEW_RENDERERS = frozenset(("plantuml", "mermaid", "d2"))

#: The command that names the projections it writes (spec2viz wrote `spec2viz`).
COMMAND = "specir"


def _resolved_view(spec_path: Path) -> dict:
    """La vista resuelta de sldb para `spec_path`, sincronizado en un store temporal (el del
    proyecto no se toca); mismo camino que `catalog.views._scratch_view` sin notacion elegida
    (la builtin del tipo)."""
    root = Path(tempfile.mkdtemp(prefix="specir-render-"))
    try:
        sldb_api.init_store(root)
        report = SpecSync(root / ".sldb", out_dir=root / "sldb" / "specs").sync(spec_path)
        return resolve_view(root / ".sldb", report.spec_id)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _render_text(path: Path, ir, renderer_name: str):
    """El texto del renderer para `ir`: desde la vista resuelta si el tipo y el renderer estan
    cubiertos (ver el docstring del modulo), con fallback a la IR si la vista no se resuelve.
    Devuelve `(texto, from_view)`."""
    if renderer_name in _VIEW_RENDERERS and type(ir) in _VIEW_DIAGRAM_TYPES:
        try:
            view = _resolved_view(path)
            if (view.get("diagram_type") or "") == _VIEW_DIAGRAM_TYPES[type(ir)]:
                return render(view, renderer_name), True
        except Exception:
            pass  # declarado: sin vista resoluble se dibuja desde la IR, como hasta ahora
    return render(ir, renderer_name), False


def render_to_file(
    path: str | Path,
    out: str | Path = ".",
    renderer: str | None = None,
) -> Path:
    path = Path(path)
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    diagram = load_spec(path)
    validate_spec(diagram)
    ir = compile_ir(diagram)
    renderer_name = renderer or DEFAULT_RENDERER[type(ir)]
    ext = EXT_MAP[renderer_name]
    output_path = out_dir / (path.stem + ext)

    if renderer_name == "reader-html":
        # El modo lector de graph_ui se dibuja desde la vista resuelta del spec en un store
        # temporal (resolve_view + notation-export.mjs vía node, sin servidor), no desde la IR.
        from specir.visual.renderers.reader_html import render_reader_html

        output_path.write_text(render_reader_html(path), encoding="utf-8")
        return output_path

    result, from_view = _render_text(path, ir, renderer_name)
    if renderer_name == "bpmn":
        return _write_bpmn(path, output_path, result, diagram)
    if isinstance(result, dict):
        output_path.write_text(json.dumps(result, indent=2))
    else:
        result = with_provenance(renderer_name, path, result)
        if renderer_name == "mermaid":
            from specir.visual.lint_mermaid import assert_mermaid_ok

            # la vista emite `<br/>` a proposito como separador de rotulos del flowchart
            # (con htmlLabels se dibuja); el catalogo ya la linta con check_html=False.
            assert_mermaid_ok(result, source=path.name, check_html=not from_view)
        output_path.write_text(result)

    return output_path


def _write_bpmn(spec_path: Path, output_path: Path, xml: str, diagram: BaseDiagram) -> Path:
    """`<stem>.bpmn` (the XML) and `<stem>.bpmn.html` (the offline bpmn-js viewer)."""
    from specir.visual.renderers.bpmn import render_bpmn_html, with_xml_provenance

    output_path.write_text(with_xml_provenance(xml, provenance_text(spec_path)), encoding="utf-8")
    # description, preguntas_abiertas and legend are typed fields of the metadata model
    metadata = diagram.metadata.model_dump() if diagram.metadata else None
    page = render_bpmn_html(xml, diagram.title, metadata)
    output_path.with_name(output_path.name + ".html").write_text(page, encoding="utf-8")
    return output_path


# sintaxis de comentario de linea de cada salida de texto
_COMMENT_PREFIX = {"mermaid": "%%", "plantuml": "'", "d2": "#"}


def with_provenance(renderer_name: str, spec_path: str | Path, text: str) -> str:
    """El texto con su cabecera de trazabilidad. En mermaid, un frontmatter de config (`---`) tiene
    que ser la primera linea, asi que la cabecera va justo despues de el."""
    header = provenance_header(renderer_name, spec_path)
    if header and text.startswith("---\n"):
        end = text.find("\n---\n", 3)
        if end != -1:
            cut = end + len("\n---\n")
            return text[:cut] + header + text[cut:]
    return header + text


def provenance_header(renderer_name: str, spec_path: str | Path) -> str:
    """La cabecera de trazabilidad de una proyeccion de texto: de que spec sale y como se
    valida, para que nadie la edite a mano. Vacia para las salidas sin sintaxis de comentario."""
    prefix = _COMMENT_PREFIX.get(renderer_name)
    if prefix is None:
        return ""
    return f"{prefix} {provenance_text(spec_path)}\n"


def provenance_text(spec_path: str | Path) -> str:
    """El texto de la cabecera de trazabilidad, sin sintaxis de comentario."""
    spec = Path(spec_path)
    try:
        shown = spec.resolve().relative_to(Path.cwd().resolve())
    except ValueError:
        shown = spec
    return f"{COMMAND}: generated from {shown.as_posix()}; do not edit, run `sldb notations validate {shown.as_posix()}` and re-render"


__all__ = ["COMMAND", "provenance_header", "provenance_text", "render_to_file", "with_provenance"]
