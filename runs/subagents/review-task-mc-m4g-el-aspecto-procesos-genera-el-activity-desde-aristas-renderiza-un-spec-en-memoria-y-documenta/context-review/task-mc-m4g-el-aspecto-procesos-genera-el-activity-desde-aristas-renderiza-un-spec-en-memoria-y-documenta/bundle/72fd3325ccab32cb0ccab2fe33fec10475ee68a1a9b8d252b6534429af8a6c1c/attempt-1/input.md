FILE:desk/tasks/task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta.md
---
sldb:
  by: agent
  at: '2026-12-18T11:36:46Z'
  authority: generated
  via: create_document
id: task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- /home/jp/proyectos/SLDB_1/deskops/deskops/operations/flujo.py
- src/specir/visual/renderers/bpmn/graph.py
depends_on: []
pills: []
files:
- src/specir/visual/activity_from_edges.py
- src/specir/visual/render_file.py
- src/specir/visual/__init__.py
- tests/visual/test_activity_from_edges.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4g el aspecto procesos genera el activity desde aristas, renderiza un spec en memoria y documenta los ids BPMN

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos). Su Scope dice que el aspecto procesos incluye los tres pedidos de deskops del 2026-12-16: (1) generar un spec activity desde aristas del grafo, con una rama por arista, la etiqueta "relation_type [condición]" y las aristas terminales como pasos finales; (2) que render_to_file acepte el spec como dict, sin YAML temporal; (3) un id de elemento BPMN estable y documentado por paso. Hoy deskops hace (1) a mano en deskops/operations/flujo.py (_spec y _label) y (2) con un tempfile, y lo borra cuando specIR lo ofrezca. (3) casi existe: graph.py arma Task_<paso>, Gateway_<paso>, Event_<paso>, StartEvent_ y EndEvent_ con _ncname(step.id), y uid() solo agrega _2 en un choque. Falta documentarlo y probarlo. Esto es código de specIR, no la ontología del plugin, así que no choca con M4f.

## Goal

_Describe the concrete result this task must produce._

specIR ofrece activity_from_edges, que roba y generaliza el _spec de deskops; render_to_file acepta un dict además de una ruta; y el id BPMN por paso queda documentado y probado.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/visual/activity_from_edges.py (nuevo), src/specir/visual/__init__.py (exportarlo), src/specir/visual/render_file.py, docs/ (una sección sobre ids BPMN en el doc de BPMN que ya exista; si no hay, en docs/modelo/procesos.md) y tests/visual/test_activity_from_edges.py (nuevo). Fuera: tocar deskops (se le avisa por su inbox al cerrar para que borre su copia), la ontología del plugin y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. src/specir/visual/activity_from_edges.py, con activity_from_edges(edges, *, spec_id, title, step_label=None, terminal_step=None, partition=None, end="fin") -> dict.
   - edges: lista de dicts con source_id, target_id, relation_type, condition (opcional) y attributes (opcional, con terminal: bool).
   - Un paso por nodo (nombre = lo que va después del último "/" del id, como name_of de deskops). Su label es step_label(nombre) si se da; si no, el nombre.
   - Una rama por arista no terminal: clave "relation_type [condición]" (la condición solo si existe y mide 40 caracteres o menos; con attributes.manual se agrega " (manual)"), valor el paso destino.
   - Una arista terminal (attributes.terminal true) va al paso final que devuelve terminal_step(arista) -> (id, label). Por defecto es ("fin-" + relation_type, relation_type). Cada paso final tiene next: end.
   - Con partition, cada paso lleva esa partition.
   - start: el primer paso que no es destino de ninguna arista; si todos lo son, el primero en orden.
   - Devuelve {"id": spec_id, "title": title, "type": "activity", "version": "0.1", "data": {"start", "end", "steps"}}.
   - Docstring de módulo: de dónde se robó (deskops/operations/flujo.py, _spec y _label, 2026-12-16).
2. render_file.py: render_to_file(spec, out=".", renderer=None), donde spec es str | Path | Mapping. Con un Mapping, el nombre de salida es spec["id"]. Usar el cargador que ya existe para dicts si hay uno (buscar en load_spec y en schema.py). Si solo existe el de archivo, escribir el YAML en un directorio temporal dentro de la función (es el mismo comportamiento, pero en specIR y no en cada consumidor) y decirlo en el reporte. Las rutas siguen funcionando igual.
3. Documentar los ids BPMN: Task_<paso>, Gateway_<paso>, Event_<paso>, StartEvent_<start> y EndEvent_<end>, con <paso> pasado por _ncname (los caracteres fuera de [A-Za-z0-9_.-] se vuelven _, y un _ inicial si el primero no es letra ni _). Solo un choque agrega _2, _3.
4. tests/visual/test_activity_from_edges.py:
   - Tres aristas tipo deskops (dos normales, una con condición, una terminal): el spec tiene un paso por nodo, una rama por arista con la etiqueta exacta, y el paso final con next fin.
   - render_to_file(dict, tmp, renderer="bpmn") produce un .bpmn llamado <id>.bpmn, y contiene Task_<paso> para cada paso.
   - Ids estables: renderizar dos veces el mismo dict da los mismos ids, y un paso "a b" da Task_a_b.
   - render_to_file con una ruta sigue pasando (tests/visual/test_bpmn.py sin cambios).

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_activity_from_edges.py tests/visual/test_bpmn.py tests/visual/test_render_from_view.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación; activity_from_edges y render_to_file con dict están exportados en specir.visual; el doc dice cómo se forma el id BPMN de cada paso.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:src/specir/visual/render_file.py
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
from pathlib import Path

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
    path: str | Path,
    out: str | Path = ".",
    renderer: str | None = None,
) -> Path:
    path = Path(path)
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
        return _write_bpmn(path, output_path, result)
    if isinstance(result, dict):
        output_path.write_text(json.dumps(result, indent=2))
    else:
        result = with_provenance(renderer_name, path, result)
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


def _write_bpmn(spec_path: Path, output_path: Path, xml: str) -> Path:
    """`<stem>.bpmn` only (the XML, with its provenance header)."""
    from specir.visual.renderers.bpmn import with_xml_provenance

    output_path.write_text(with_xml_provenance(xml, provenance_text(spec_path)), encoding="utf-8")
    return output_path


# sintaxis de comentario de linea de cada salida de texto
_COMMENT_PREFIX = {"mermaid": "%%", "plantuml": "'", "d2": "#", "python-statemachine": "#"}


def with_provenance(renderer_name: str, spec_path: str | Path, text: str) -> str:
    """El texto con su cabecera de trazabilidad. En mermaid, un frontmatter de config (`---`) tiene
    que ser la primera linea, asi que la cabecera va justo despues de el. Una salida no-texto
    (el dict del renderer `json`) no lleva cabecera y se devuelve tal cual."""
    if not isinstance(text, str):
        return text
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

FILE:src/specir/visual/__init__.py
"""specIR's visual layer: the projections of the graph to a component spec (IR11); its
renderers, mermaid linter, JSON Schema export, packaged resources and the render, lint and
schema commands are in `specir.visual.renderers`, `lint_mermaid`, `schema`, `templates/`,
`render_file` and `commands` (IR12); the catalog as data (its composition in a store and as a
static site) is in `specir.catalog`. IR13d extends this module with the public API of the layer.

Los exportes leen la vista resuelta de sldb (`sldb.api.resolve_view`); no hay
representacion intermedia propia ni compiladores: `render_file` resuelve la vista en un store
temporal y los renderers despachan por `diagram_type` (el `json` sale del spec cargado, porque
la vista no trae todos sus campos).

The spec models of the eight diagram types are sldb's (D3) and are only re-exported here for the
visual layer's callers; nothing of them is defined in specIR. `load_spec` and `validate_spec` are
used from `sldb.api` directly, without a wrapper. So are syncing a spec to the store
(`SpecSync`, `sync_spec`; `sldb notations sync --spec`, D1) and generating a component spec from a
graph, a snapshot or the Python AST (`component_spec_from_graph`, `component_spec_from_python`,
`write_component_spec`; `sldb notations from-graph`, D2): specIR defines none of them (IR13a). So are
the matching of atoms with diagram elements and the coverage per view (`sldb.api`, D4) and
the catalog's path rule, validation and sync (`sldb.api`, `sldb notations sync --catalog`,
D1).

The public API of the layer (IR13d) covers what the `spec2viz` package exported: `render` (with
`RENDERER_MAP`, `EXT_MAP` and `DEFAULT_RENDERER`), `render_to_file` and its provenance header
(`with_provenance`, `provenance_header`, `provenance_text`), `json_schema` and `write_json_schema`,
plus the mermaid linter (`lint_mermaid`, `assert_mermaid_ok`). spec2viz's `load` and `validate` are
sldb's `load_spec` and `validate_spec` (`sldb.api`), used directly and not re-exported
here. The `specir` command is `specir.cli`."""

from sldb.api import (
    ActivityDiagram,
    BaseDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    EnforcementArtifact,
    EnforcementFact,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
)
from specir.visual.exceptions import CompileError, RenderError, Spec2VizError
from specir.visual.lint_mermaid import MermaidEngineUnavailable, MermaidLintError, assert_mermaid_ok, lint_mermaid
from specir.visual.normalize import differences, equivalent, normalize
from specir.visual.projections import component_spec_of, view_graph
from specir.visual.render_file import provenance_header, provenance_text, render_to_file, with_provenance
from specir.visual.renderers import DEFAULT_RENDERER, EXT_MAP, RENDERER_MAP, render
from specir.visual.schema import json_schema, write_json_schema

#: The eight diagram spec models of sldb.
SPEC_MODELS = (
    ClassDiagram, SequenceDiagram, StateDiagram, ComponentDiagram,
    ActivityDiagram, DeploymentDiagram, MatrixDiagram, ReflectionDiagram,
)

__all__ = [
    "CompileError", "RenderError", "Spec2VizError",
    "differences", "equivalent", "normalize",
    "component_spec_of", "view_graph",
    "SPEC_MODELS", "ActivityDiagram", "BaseDiagram", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram",
    "EnforcementArtifact", "EnforcementFact", "MatrixDiagram", "ReflectionDiagram", "SequenceDiagram",
    "StateDiagram",
    # IR13d: the rest of what the spec2viz package exported, and the linter.
    "DEFAULT_RENDERER", "EXT_MAP", "RENDERER_MAP", "render",
    "provenance_header", "provenance_text", "render_to_file", "with_provenance",
    "json_schema", "write_json_schema",
    "MermaidEngineUnavailable", "MermaidLintError", "assert_mermaid_ok", "lint_mermaid",
]

FILE:instruccion
Cold-bundle de la tarea task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
