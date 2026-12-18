"""Render a spec file to an output file, with its provenance header.

The spec is loaded and validated by sldb (`sldb.api.load_spec`/`validate_spec`, D3) and
drawn from sldb's resolved view: the view is resolved in a scratch store (`SpecSync` +
`resolve_view`, as in `catalog.views._scratch_view`, the repository is not touched) and handed to
the renderer as a dict. A text output carries a header that names its spec and the specIR command
that validates it; a BPMN output is written only as `<stem>.bpmn` (the XML) — the HTML of a diagram
comes from graph_ui's reader mode.

The `json` output is the one exception: it dumps the loaded spec (`_json_payload`), because the
resolved view does not carry every field of the spec (a state spec's `entity`, a spec's
`style.kinds`) and its output must not change. A `reflection` spec dumps its `EnforcementArtifact`
(sldb's), computed from the loaded spec exactly as before."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from collections.abc import Mapping
from pathlib import Path

import yaml

import sldb.api as sldb_api
from sldb.api import resolve_view
from sldb.api import (
    ActivityDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    EnforcementArtifact,
    EnforcementFact,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    SpecSync,
    StateDiagram,
    load_spec,
    validate_spec,
)
from specir.own_notations import default_notation_for_spec
from specir.visual.exceptions import RenderError
from specir.visual.renderers import DEFAULT_RENDERER, EXT_MAP, render

#: renderer -> `diagram_type` que dibuja (los que la vista resuelta cubre); `json` y
#: `reader-html` no van: salen del spec cargado / de su propio camino, para cualquier tipo.
_SUPPORTED = {
    "plantuml": frozenset(("component", "state", "deployment", "sequence", "class", "activity")),
    "mermaid": frozenset(("component", "state", "deployment", "sequence", "class", "activity")),
    "d2": frozenset(("component", "state", "deployment", "sequence", "class", "activity")),
    "vega": frozenset(("component_view_matrix",)),
    "bpmn": frozenset(("activity",)),
    "scxml": frozenset(("state",)),
    "python-statemachine": frozenset(("state",)),
}

#: The command that names the projections it writes (spec2viz wrote `specir`).
COMMAND = "specir"


def _resolved_view(spec_path: Path) -> dict:
    """La vista resuelta de sldb para `spec_path`, sincronizado en un store temporal (el del
    proyecto no se toca); mismo camino que `catalog.views._scratch_view` con la notacion
    de specIR por defecto para su tipo (sldb ya no trae builtin)."""
    root = Path(tempfile.mkdtemp(prefix="specir-render-"))
    try:
        sldb_api.init_store(root)
        report = SpecSync(root / ".sldb", out_dir=root / "sldb" / "specs").sync(spec_path, notation=default_notation_for_spec(spec_path))
        return resolve_view(root / ".sldb", report.spec_id)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _diagram_type(diagram) -> str:
    return str(getattr(diagram.type, "value", diagram.type))


def _style_kinds(diagram) -> dict:
    return dict(diagram.style.kinds) if diagram.style else {}


def _contiguous(indices: list[int]) -> list[tuple[int, int]]:
    if not indices:
        return []
    ordered = sorted(indices)
    result, start, prev = [], ordered[0], ordered[0]
    for i in ordered[1:]:
        if i != prev + 1:
            result.append((start, prev + 1))
            start = i
        prev = i
    result.append((start, prev + 1))
    return result


def _class_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "direction": diagram.data.direction,
        "classes": [
            {
                "id": ident,
                "label": definition.label or ident,
                "kind": definition.kind,
                "attributes": [
                    {"name": a.name, "type": a.type, "visibility": a.visibility, "static": a.static}
                    for a in definition.attributes
                ],
                "methods": [
                    {
                        "name": m.name,
                        "parameters": [{"name": p.name, "type": p.type} for p in m.parameters],
                        "returns": m.returns,
                        "visibility": m.visibility,
                        "abstract": m.abstract,
                        "static": m.static,
                    }
                    for m in definition.methods
                ],
            }
            for ident, definition in diagram.data.classes.items()
        ],
        "relations": [
            {
                "from_": r.from_, "to": r.to, "relation": r.relation, "label": r.label,
                "from_multiplicity": r.from_multiplicity, "to_multiplicity": r.to_multiplicity,
            }
            for r in diagram.data.relations
        ],
        "packages": [
            {"id": pid, "label": p.label or pid, "kind": p.kind, "contains": list(p.contains)}
            for pid, p in diagram.data.packages.items()
        ],
        "style_kinds": _style_kinds(diagram),
    }


def _sequence_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "participants": [{"id": p.id, "kind": p.kind} for p in diagram.data.participants],
        "messages": [
            {
                "index": i, "from_": m.from_, "to": m.to, "message": m.message,
                "kind": m.kind, "condition": m.condition, "group": m.group,
            }
            for i, m in enumerate(diagram.data.messages)
        ],
    }


def _state_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "entity": diagram.data.entity,
        "initial": diagram.data.initial,
        "states": [
            {"id": s.id, "label": s.label, "contains": s.contains, "initial": s.id == diagram.data.initial}
            for s in diagram.data.states
        ],
        "transitions": [
            {
                "from_": t.from_, "to": t.to, "event": t.event, "cond": t.cond,
                "action": t.action, "type": t.type,
            }
            for t in diagram.data.transitions
        ],
    }


def _component_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "nodes": [
            {"id": nid, "label": node.label or nid, "kind": node.kind, "contains": list(node.contains), "href": node.href}
            for nid, node in diagram.data.nodes.items()
        ],
        "edges": [
            {"from_": e.from_, "to": e.to, "relation": e.relation, "label": e.label}
            for e in diagram.data.edges
        ],
        "style_kinds": _style_kinds(diagram),
    }


def _deployment_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "nodes": [
            {"id": nid, "label": n.label or nid, "kind": n.kind, "contains": list(n.contains)}
            for nid, n in diagram.data.nodes.items()
        ],
        "artifacts": [
            {"id": aid, "label": a.label or aid, "kind": a.kind}
            for aid, a in diagram.data.artifacts.items()
        ],
        "connections": [
            {"from_": c.from_, "to": c.to, "protocol": c.protocol, "kind": c.kind, "label": c.label}
            for c in diagram.data.connections
        ],
        "style_kinds": _style_kinds(diagram),
    }


def _activity_json(diagram) -> dict:
    return {
        "title": diagram.title,
        "start": diagram.data.start,
        "steps": [
            {
                "id": sid, "label": s.label, "kind": s.kind, "next": s.next, "branches": dict(s.branches),
                "partition": s.partition, "notes": s.notes, "tone": s.tone, "detail": s.detail, "group": s.group,
            }
            for sid, s in diagram.data.steps.items()
        ],
        "end": diagram.data.end,
        "style_kinds": _style_kinds(diagram),
        "groups": {
            gid: {"id": gid, "label": g.label, "tone": g.tone, "detail": g.detail}
            for gid, g in diagram.data.groups.items()
        },
    }


def _matrix_rows(diagram, stage_index, rows, spans, components, depth=0) -> None:
    for component in components:
        row_index = len(rows)
        rows.append({"id": component.name, "label": component.label or component.name, "row": row_index, "depth": depth})
        for view in diagram.data.views:
            indices = [stage_index[sid] for sid in component.stages.get(view.id, []) if sid in stage_index]
            for start, end in _contiguous(indices):
                spans.append(
                    {"component": component.name, "row": row_index, "start": start, "end": end, "kind": component.kind}
                )
        _matrix_rows(diagram, stage_index, rows, spans, component.children, depth + 1)


def _matrix_json(diagram) -> dict:
    stages = []
    stage_index: dict[str, int] = {}
    for view in diagram.data.views:
        for stage in view.stages:
            stage_index[stage.id] = len(stages)
            stages.append({"id": stage.id, "index": len(stages), "label": stage.label, "view": view.label})
    rows: list[dict] = []
    spans: list[dict] = []
    _matrix_rows(diagram, stage_index, rows, spans, diagram.data.components)
    return {"title": diagram.title, "stages": stages, "rows": rows, "spans": spans}


def _reflection_json(diagram) -> dict:
    facts = [
        EnforcementFact(
            source=edge.from_, target=edge.to, relation=edge.relation,
            context=edge.metadata.model_dump() if edge.metadata else {},
        )
        for edge in diagram.data.edges
    ]
    facts.extend(
        EnforcementFact(
            source=node_id, target=node.kind, relation="is_kind",
            context=node.metadata.model_dump() if node.metadata else {},
        )
        for node_id, node in diagram.data.nodes.items()
    )
    fingerprint = hashlib.sha256(
        json.dumps([fact.model_dump() for fact in facts], sort_keys=True).encode("utf-8")
    ).hexdigest()
    return EnforcementArtifact(fingerprint=fingerprint, facts=facts).model_dump()


#: tipo de diagrama de sldb -> funcion que arma su payload `json` (sin cadena de `isinstance`).
_JSON_PAYLOAD = {
    ClassDiagram: _class_json,
    SequenceDiagram: _sequence_json,
    StateDiagram: _state_json,
    ComponentDiagram: _component_json,
    DeploymentDiagram: _deployment_json,
    ActivityDiagram: _activity_json,
    MatrixDiagram: _matrix_json,
    ReflectionDiagram: _reflection_json,
}


def _json_payload(diagram) -> dict:
    """El dict del renderer `json` de un spec ya cargado y validado: la forma que el exporte
    siempre tuvo (los campos de cada diagrama, y para `reflection` el `EnforcementArtifact`
    de sldb con su fingerprint), construida desde el modelo de sldb sin representación
    intermedia propia."""
    # el MRO conserva la semantica `isinstance` de la cadena original ante subclases.
    for cls in type(diagram).__mro__:
        builder = _JSON_PAYLOAD.get(cls)
        if builder is not None:
            return builder(diagram)
    raise RenderError(f"No JSON payload for diagram type: {diagram.type}")


def render_to_file(
    spec: str | Path | Mapping,
    out: str | Path = ".",
    renderer: str | None = None,
) -> Path:
    """Render `spec` (a file path, or the spec as a mapping) to `out`.

    A mapping is written as `<id>.yml` in a scratch directory of its own (sldb loads specs from
    files), so the output is named `<spec["id"]>` and no consumer writes YAML; its provenance
    header names it as an in-memory spec. A path behaves as it always did."""
    if isinstance(spec, Mapping):
        spec_id = str(spec.get("id") or "")
        if not spec_id:
            raise RenderError("An in-memory spec needs an `id`")
        with tempfile.TemporaryDirectory(prefix="specir-spec-") as tmp:
            source = Path(tmp) / f"{spec_id}.yml"
            source.write_text(yaml.safe_dump(dict(spec), sort_keys=False, allow_unicode=True), encoding="utf-8")
            return _render_path(source, out, renderer, shown=f"spec en memoria {spec_id}")
    return _render_path(Path(spec), out, renderer)


def _render_path(path: Path, out: str | Path, renderer: str | None, shown: str | None = None) -> Path:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    diagram = load_spec(path)
    validate_spec(diagram)
    diagram_type = _diagram_type(diagram)
    renderer_name = renderer or DEFAULT_RENDERER.get(diagram_type)
    if renderer_name is None:
        raise RenderError(f"No default renderer for diagram type: {diagram_type}")
    if renderer_name not in EXT_MAP:
        raise RenderError(f"Unknown renderer: {renderer_name}")
    ext = EXT_MAP[renderer_name]
    output_path = out_dir / (path.stem + ext)

    if renderer_name == "reader-html":
        # El modo lector de graph_ui se dibuja desde la vista resuelta del spec en un store
        # temporal (resolve_view + notation-export.mjs vía node, sin servidor).
        from specir.visual.renderers.reader_html import render_reader_html

        output_path.write_text(render_reader_html(path), encoding="utf-8")
        return output_path

    if renderer_name == "json":
        output_path.write_text(json.dumps(_json_payload(diagram), indent=2))
        return output_path

    if diagram_type not in _SUPPORTED.get(renderer_name, frozenset()):
        raise RenderError(f"{renderer_name} cannot render a {diagram_type!r} diagram")

    view = _resolved_view(path)
    if (view.get("diagram_type") or "") != diagram_type:
        raise RenderError(
            f"resolved view is {(view.get('diagram_type') or '')!r}, expected {diagram_type!r} for {path.name}"
        )
    result = render(view, renderer_name)
    if renderer_name == "bpmn":
        return _write_bpmn(path, output_path, result, shown)
    if isinstance(result, dict):
        output_path.write_text(json.dumps(result, indent=2))
    else:
        result = with_provenance(renderer_name, path, result, shown)
        # El texto se escribe antes de validarlo con el motor real (mmdc): el `.mmd`
        # queda en disco aunque mmdc no esté o no pueda lanzar el navegador.
        output_path.write_text(result, encoding="utf-8")
        if renderer_name == "mermaid":
            from specir.visual.lint_mermaid import MermaidEngineUnavailable, assert_mermaid_ok

            # la vista emite `<br/>` a proposito como separador de rotulos del flowchart
            # (con htmlLabels se dibuja); el catalogo ya la linta con check_html=False.
            try:
                assert_mermaid_ok(result, source=path.name, check_html=False)
            except MermaidEngineUnavailable as exc:
                raise MermaidEngineUnavailable(exc.cause, output_path=output_path) from None

    return output_path


def _write_bpmn(spec_path: Path, output_path: Path, xml: str, shown: str | None = None) -> Path:
    """`<stem>.bpmn` only (the XML, with its provenance header)."""
    from specir.visual.renderers.bpmn import with_xml_provenance

    output_path.write_text(with_xml_provenance(xml, provenance_text(spec_path, shown)), encoding="utf-8")
    return output_path


# sintaxis de comentario de linea de cada salida de texto
_COMMENT_PREFIX = {"mermaid": "%%", "plantuml": "'", "d2": "#", "python-statemachine": "#"}


def with_provenance(renderer_name: str, spec_path: str | Path, text: str, shown: str | None = None) -> str:
    """El texto con su cabecera de trazabilidad. En mermaid, un frontmatter de config (`---`) tiene
    que ser la primera linea, asi que la cabecera va justo despues de el. Una salida no-texto
    (el dict del renderer `json`) no lleva cabecera y se devuelve tal cual."""
    if not isinstance(text, str):
        return text
    header = provenance_header(renderer_name, spec_path, shown)
    if header and text.startswith("---\n"):
        end = text.find("\n---\n", 3)
        if end != -1:
            cut = end + len("\n---\n")
            return text[:cut] + header + text[cut:]
    return header + text


def provenance_header(renderer_name: str, spec_path: str | Path, shown: str | None = None) -> str:
    """La cabecera de trazabilidad de una proyeccion de texto: de que spec sale y como se
    valida, para que nadie la edite a mano. Vacia para las salidas sin sintaxis de comentario."""
    prefix = _COMMENT_PREFIX.get(renderer_name)
    if prefix is None:
        return ""
    return f"{prefix} {provenance_text(spec_path, shown)}\n"


def provenance_text(spec_path: str | Path, shown: str | None = None) -> str:
    """El texto de la cabecera de trazabilidad, sin sintaxis de comentario. `shown` reemplaza a la
    ruta cuando el spec no vive en un archivo (un spec en memoria)."""
    if shown is not None:
        return f"{COMMAND}: generated from {shown}; do not edit, re-render it from its source"
    spec = Path(spec_path)
    try:
        shown = spec.resolve().relative_to(Path.cwd().resolve())
    except ValueError:
        shown = spec
    return f"{COMMAND}: generated from {shown.as_posix()}; do not edit, run `sldb notations validate {shown.as_posix()}` and re-render"


__all__ = ["COMMAND", "provenance_header", "provenance_text", "render_to_file", "with_provenance"]
