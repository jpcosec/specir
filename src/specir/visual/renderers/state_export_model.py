"""Modelo normalizado para exportar un statechart ejecutable (SCXML / python-statemachine).

Lo comparten `scxml.py` y `python_statemachine.py`: se construye desde la vista resuelta de
sldb (`resolve_view`, con los nombres SCXML `event`/`cond`/`type` y los campos del modelo
`state`: `parallel`, `initial` por compuesto, `final`+`donedata`, `history`,
`onentry`/`onexit`) o, como fallback, desde la IR (`StateIR`, que solo trae `contains`,
`initial` booleano y `event`/`cond`/`type`/`action` en las transiciones).
"""

from __future__ import annotations

import keyword
import re
from dataclasses import dataclass, field
from typing import Any

from specir.visual.exceptions import RenderError
from specir.visual.ir import ANY_STATE, StateIR

_UNSAFE_SCXML = re.compile(r"[^A-Za-z0-9_.-]")
_UNSAFE_PY = re.compile(r"[^A-Za-z0-9_]")
_PY_RESERVED = frozenset({
    "configuration", "current_state", "states", "state", "events", "send",
    "validate_trap_states",
})


@dataclass
class ExportNode:
    id: str
    label: str = ""
    parent: str | None = None
    children: list[str] = field(default_factory=list)
    kind: str = "state"  # state | parallel | history | final
    initial_child: str | None = None
    is_initial: bool = False  # inicial de su padre (o del documento si es raiz)
    onentry: list[str] = field(default_factory=list)
    onexit: list[str] = field(default_factory=list)
    donedata: Any = None
    history_type: str | None = None


@dataclass
class ExportTransition:
    source: str
    target: str
    event: str | None = None
    cond: str | None = None
    action: str | None = None
    type: str = "external"
    trigger_type: str | None = None
    decider: str | None = None


@dataclass
class StateExport:
    title: str
    initial: str | None
    nodes: dict[str, ExportNode] = field(default_factory=dict)
    roots: list[str] = field(default_factory=list)
    transitions: list[ExportTransition] = field(default_factory=list)
    # ids ya seguros para cada destino, en el orden de primera aparicion
    scxml_ids: dict[str, str] = field(default_factory=dict)
    py_ids: dict[str, str] = field(default_factory=dict)

    def node(self, node_id: str) -> ExportNode:
        return self.nodes[node_id]

    def scxml_id(self, node_id: str) -> str:
        return self.scxml_ids.get(node_id) or _scxml_id(node_id)

    def py_id(self, node_id: str) -> str:
        return self.py_ids.get(node_id) or py_identifier(node_id)

    def py_path(self, node_id: str) -> str:
        """Ruta punteada de ids python desde la raiz (`work.r1.a`); `""` si el id no es un nodo."""
        parts: list[str] = []
        current = node_id
        seen: set[str] = set()
        while current in self.nodes and current not in seen:
            seen.add(current)
            parts.append(self.py_id(current))
            current = self.nodes[current].parent or ""
        return ".".join(reversed(parts))

    def leaves(self) -> list[ExportNode]:
        """Hojas ejecutables: sin hijos y sin historizar (un `history` no se entra como estado)."""
        return [n for n in self.nodes.values() if not n.children and n.kind != "history"]

    def by_source(self) -> dict[str, list[ExportTransition]]:
        grouped: dict[str, list[ExportTransition]] = {}
        for t in self.transitions:
            grouped.setdefault(t.source, []).append(t)
        return grouped


def _scxml_id(raw: str) -> str:
    """Un NCName: caracteres seguros y primer caracter de nombre."""
    out = _UNSAFE_SCXML.sub("_", str(raw or "")) or "state"
    if not (out[0].isalpha() or out[0] == "_"):
        out = "_" + out
    return out


def py_identifier(raw: str) -> str:
    """Un identificador python valido (con prefijo si hace falta o si es keyword)."""
    out = _UNSAFE_PY.sub("_", str(raw or "")) or "state"
    if out[0].isdigit() or keyword.iskeyword(out) or out in _PY_RESERVED:
        out = "_" + out
    return out


def _dedup(mapping: dict[str, str], raw: str, make) -> str:
    base, candidate, num = make(raw), None, 2
    candidate = base
    taken = set(mapping.values())
    while candidate in taken:
        candidate = f"{base}_{num}"
        num += 1
    mapping[raw] = candidate
    return candidate


def _finish(export: StateExport) -> StateExport:
    for node_id in export.nodes:
        _dedup(export.scxml_ids, node_id, _scxml_id)
    for node_id in export.nodes:
        _dedup(export.py_ids, node_id, py_identifier)
    if export.initial is None and export.roots:
        init = next((n for n in export.roots if export.nodes[n].is_initial), None)
        export.initial = init or export.roots[0]
    return export


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]
    return [str(value)]


def _view_node_id(node: dict[str, Any]) -> str:
    return str(node.get("element") or str(node.get("doc") or "").split(":", 1)[-1].rsplit(".", 1)[-1])


def _view_export_node(raw: dict[str, Any], node_id: str) -> ExportNode:
    data = raw.get("data") or {}
    node = ExportNode(
        id=node_id,
        label=str(raw.get("label") or raw.get("title") or node_id),
        onentry=_as_list(data.get("onentry")),
        onexit=_as_list(data.get("onexit")),
        donedata=data.get("donedata"),
    )
    initial = data.get("initial")
    if isinstance(initial, str) and initial:
        node.initial_child = initial
    elif initial is True:
        node.is_initial = True
    if data.get("history"):
        node.kind = "history"
        node.history_type = str(data["history"])
    elif data.get("parallel"):
        node.kind = "parallel"
    elif data.get("final"):
        node.kind = "final"
    return node


def _view_nodes(view: dict[str, Any]) -> tuple[dict[str, ExportNode], dict[str, str]]:
    nodes: dict[str, ExportNode] = {}
    by_doc: dict[str, str] = {}
    for raw in list(view.get("nodes") or []):
        node_id = _view_node_id(raw)
        if not node_id or node_id in nodes:
            continue
        nodes[node_id] = _view_export_node(raw, node_id)
        if raw.get("doc"):
            by_doc[str(raw["doc"])] = node_id
    return nodes, by_doc


def _apply_view_links(view: dict[str, Any], nodes: dict[str, ExportNode], by_doc: dict[str, str], export: StateExport) -> None:
    for link in view.get("links") or []:
        source = by_doc.get(str(link.get("source") or ""))
        target = by_doc.get(str(link.get("target") or ""))
        if source is None or target is None:
            continue
        if link.get("draw") == "nest" or link.get("relation") == "contains":
            parent, child = nodes[source], nodes[target]
            if target not in parent.children:
                parent.children.append(target)
            child.parent = source
        else:
            data = link.get("data") or {}
            # la vista resuelta trae los nombres SCXML; `on`/`guard` quedan como alias de entrada
            export.transitions.append(ExportTransition(
                source=source,
                target=target,
                event=data.get("event") or data.get("on"),
                cond=data.get("cond") or data.get("guard"),
                action=data.get("action"),
                type=str(data.get("type") or "external"),
                trigger_type=data.get("trigger_type"),
                decider=data.get("decider"),
            ))


def state_export_from_view(view: dict[str, Any]) -> StateExport:
    nodes, by_doc = _view_nodes(view)
    export = StateExport(title=str(view.get("title") or "state"), initial=None)
    _apply_view_links(view, nodes, by_doc, export)
    export.nodes = nodes
    export.roots = [n.id for n in nodes.values() if n.parent is None]
    export.initial = next((n.id for n in nodes.values() if n.is_initial and n.parent is None), None)
    return _finish(export)


def _link_ir_children(export: StateExport, ir: StateIR) -> None:
    for s in ir.states:
        export.nodes[s.id] = ExportNode(id=s.id, label=s.label or s.id, is_initial=bool(s.initial))
    for s in ir.states:
        node = export.nodes[s.id]
        for child_id in s.contains or []:
            if child_id in export.nodes and child_id not in node.children:
                node.children.append(child_id)
                export.nodes[child_id].parent = s.id
    for node in export.nodes.values():
        node.initial_child = next((c for c in node.children if export.nodes[c].is_initial), None)


def state_export_from_ir(ir: StateIR) -> StateExport:
    export = StateExport(title=ir.title or ir.entity or "state", initial=ir.initial or None)
    _link_ir_children(export, ir)
    export.roots = [n.id for n in export.nodes.values() if n.parent is None]
    export.transitions = [
        ExportTransition(source=t.from_, target=t.to, event=t.event, cond=t.cond,
                         action=t.action, type=t.type or "external")
        for t in ir.transitions
    ]
    return _finish(export)


def to_state_export(source: Any, renderer: str) -> StateExport:
    """La vista resuelta o la IR de un statechart, normalizados; otro tipo es `RenderError`."""
    if isinstance(source, dict):
        if (source.get("diagram_type") or "") != "state":
            raise RenderError(f"{renderer} only renders a `state` view, got {(source.get('diagram_type') or '')!r}")
        return state_export_from_view(source)
    if isinstance(source, StateIR):
        return state_export_from_ir(source)
    raise RenderError(f"{renderer} expects a StateIR or a resolved `state` view, got {type(source).__name__}")


__all__ = [
    "ANY_STATE", "ExportNode", "ExportTransition", "StateExport",
    "py_identifier", "state_export_from_ir", "state_export_from_view", "to_state_export",
]
