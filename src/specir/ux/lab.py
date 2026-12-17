"""The screen lab's data: the tree screen > view > state, with a card for each element, and the
library pieces with how much each is reused. A lab renders it; specIR draws nothing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from specir.ux.graph import Graph
from specir.ux.matrix import matrix_of

_CARD = ("title", "description", "route", "component", "question", "decides", "exists_if", "origen", "verificacion")


def _card(graph: Graph, export_id: str) -> dict[str, Any]:
    payload = graph.payload(export_id)
    return {"id": export_id, "key": graph.key(export_id), **{f: payload.get(f) for f in _CARD}}


def _transitions(graph: Graph, state: str) -> list[dict[str, Any]]:
    found = []
    for action in graph.out(state, "triggers"):
        payload = graph.payload(action)
        for target in graph.out(action, "navigates_to"):
            found.append({"event": payload.get("event"), "guard": payload.get("guard"), "to": graph.key(target)})
    return sorted(found, key=lambda t: (t["event"] or "", t["guard"] or "", t["to"]))


def states_of(graph: Graph, view: str) -> list[dict[str, Any]]:
    """The states of the view's machines and its own; its own replaces a machine's of the same kind."""
    shared = [s for m in graph.out(view, "uses_machine") for s in graph.into(m, "belongs_to", "InterfaceStateDoc")]
    own = graph.into(view, "belongs_to", "InterfaceStateDoc")
    replaced = {graph.payload(s).get("kind") for s in own} - {None, "own", "open"}
    states = [s for s in shared if graph.payload(s).get("kind") not in replaced] + own
    return [{"id": s, "key": graph.key(s), "title": graph.payload(s).get("title"), "kind": graph.payload(s).get("kind"),
             "shared": s not in own, "transitions": _transitions(graph, s)} for s in states]


def _instances(graph: Graph, view: str) -> list[dict[str, Any]]:
    found = []
    for instance in graph.into(view, "belongs_to", "InterfaceInstanceDoc"):
        payload = graph.payload(instance)
        component = graph.first(instance, "instance_of")
        found.append({"id": instance, "title": payload.get("title"), "component": graph.name(component) if component else None,
                      "variant": payload.get("variant"), "slot": payload.get("slot"), "order": payload.get("order"),
                      "fields": payload.get("fields") or [], "states": [graph.key(s) for s in graph.out(instance, "appears_in")]})
    return sorted(found, key=lambda i: (i["order"] or 0, i["id"]))


def _view(graph: Graph, container: str, rows: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    payload = graph.payload(container)
    main = payload.get("main_action")
    return {
        **_card(graph, container),
        "address": graph.address(container),
        "main_action": graph.key(main) if main in graph.docs else None,
        "entities": [graph.payload(e).get("title") for e in graph.out(container, "concerns")],
        "terms": payload.get("terms") or [],
        "states": states_of(graph, container),
        "instances": _instances(graph, container),
        "operations": [{"id": op, "operation": graph.payload(op).get("operation"), "service": graph.payload(op).get("service"),
                        "version": graph.payload(op).get("version")} for op in graph.operations(container)],
        "actions": rows.get(graph.address(container), []),
        "views": [_view(graph, v, rows) for v in graph.views(container)],
    }


def _components(graph: Graph) -> list[dict[str, Any]]:
    """Each library piece with its reuse: instances, views and screens that place it."""
    found = []
    for component in graph.of("InterfaceComponentDoc"):
        payload = graph.payload(component)
        instances = graph.into(component, "instance_of")
        views = sorted({v for i in instances for v in graph.out(i, "belongs_to")})
        screens = sorted({graph.path(v)[0] or v for v in views})
        found.append({"id": component, "name": graph.name(component), "title": payload.get("title"), "package": payload.get("package"),
                      "subpath": payload.get("subpath"), "variants": payload.get("variants") or [],
                      "availability": payload.get("availability") or "exists",
                      "reuse": {"instances": len(instances), "views": len(views), "screens": len(screens)},
                      "used_in": [graph.address(v) for v in views]})
    return found


def build_lab(store: str | Path, pythonpath: str | None = None) -> dict[str, Any]:
    graph = Graph.load(store, pythonpath)
    rows: dict[str, list[dict[str, Any]]] = {}
    for row in matrix_of(graph)["filas"]:
        rows.setdefault(row["celda"], []).append({k: row[k] for k in ("hoja", "accion", "estado_destino", "nivel", "operacion", "destino", "acceso")})
    return {"screens": [{"kind": graph.payload(s).get("kind") or "screen", **_view(graph, s, rows)} for s in graph.screens()],
            "components": _components(graph)}
