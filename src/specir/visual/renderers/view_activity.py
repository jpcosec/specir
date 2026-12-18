"""De la vista resuelta de actividad a la estructura de pasos que recorren los exportes.

Los exportes de texto de actividad (PlantUML con su paseo `start`/`if-else`/`stop`, el
flowchart de mermaid con carriles, D2 y BPMN con su layout) comparten un recorrido propio
sobre pasos, ramas, particiones, notas y grupos: aqui se traduce la vista de
`resolve_view` a esa estructura (`SimpleNamespace`, sin representacion intermedia propia),
una sola vez, para que los cuatro exportes lean lo mismo.

Lo que trae la vista (sldb 02adbe749): cada paso con su `kind`/`label` y en `data` el
`next`, las `branches`, la `partition`, las `notes`, el `tone`/`detail` y el `group`;
los grupos como nodos (`collection="groups"`) con `tone`/`detail` en `data`; y los
pseudonodos inicial/final que sldb sintetiza (`data.initial`/`data.final`).

La contencion grupo->paso llega como link `contains` con `draw: nest` (la notacion
`activity` declara ese link): aqui el `group` de cada paso se lee de ese link, con
`data.group` como respaldo para vistas sin el link (resueltas antes de declararlo).
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from specir.visual.renderers.view_common import doc_name

_INITIAL = "__initial"
_FINAL = "__final"


def _element(node: dict[str, Any]) -> str:
    return node.get("element") or doc_name(node.get("doc")).rsplit(".", 1)[-1]


def _step_kind(node: dict[str, Any]) -> str:
    kind = node.get("kind") or ""
    if kind:
        return kind
    function = node.get("function") or ""
    return function if function in ("decision", "merge", "start", "end") else "action"


def _element_of_doc(by_doc: dict, doc: str) -> str:
    node = by_doc.get(doc)
    return _element(node) if node is not None else str(doc).rsplit(".", 1)[-1]


def _nest_group(links: list, element_of_doc) -> dict[str, str]:
    return {
        element_of_doc(link.get("target", "")): element_of_doc(link.get("source", ""))
        for link in links
        if link.get("relation") == "contains" and link.get("draw") == "nest"
    }


def _next_id(node: dict, data: dict, links: list, element_of_doc) -> Any:
    next_id = data.get("next")
    if not next_id:
        for link in links:
            if link.get("relation") == "next" and element_of_doc(link.get("source", "")) == _element(node):
                next_id = element_of_doc(link.get("target", ""))
                break
    return next_id


def _branches(node: dict, data: dict, links: list, element_of_doc) -> dict:
    branches = dict(data.get("branches") or {})
    if not branches:
        for link in links:
            if link.get("relation") != "branch" or element_of_doc(link.get("source", "")) != _element(node):
                continue
            label = (link.get("data") or {}).get("branch") or (link.get("label") or "").strip("[]")
            branches[label] = element_of_doc(link.get("target", ""))
    return branches


def _step(node: dict, links: list, element_of_doc, nest_group: dict) -> SimpleNamespace:
    data = node.get("data") or {}
    step_kind = _step_kind(node)
    # el merge no lleva rotulo: su glifo declara label "" y el titulo es el id
    label = "" if step_kind == "merge" else (node.get("label") or node.get("title") or _element(node))
    return SimpleNamespace(
        id=_element(node), label=label,
        kind=step_kind, next=_next_id(node, data, links, element_of_doc),
        branches=_branches(node, data, links, element_of_doc),
        partition=data.get("partition"), notes=data.get("notes"),
        tone=data.get("tone"), detail=data.get("detail"),
        group=nest_group.get(_element(node), data.get("group")),
    )


def _start_id(nodes: list, links: list, steps: list, element_of_doc) -> Any:
    initial = next((n for n in nodes if (n.get("data") or {}).get("initial")), None)
    start = None
    if initial is not None:
        start = next(
            (element_of_doc(link["target"]) for link in links if link.get("source") == initial.get("doc")),
            None,
        )
    if start is None:
        start = next((s.id for s in steps if s.kind == "start"), None)
    return start


def _end_id(nodes: list, links: list, element_of_doc) -> Any:
    final = next((n for n in nodes if _element(n) == _FINAL), None)
    if final is not None:
        end = next(
            (element_of_doc(link["source"]) for link in links if link.get("target") == final.get("doc")),
            None,
        )
        if end is not None:
            return end
    synthetic = next(
        (n for n in nodes if (n.get("data") or {}).get("final") and _element(n) != _FINAL),
        None,
    )
    return _element(synthetic) if synthetic is not None else None


def activity_from_view(view: dict[str, Any]) -> SimpleNamespace:
    """La estructura `title`/`start`/`end`/`steps`/`groups` de una vista de actividad.

    `start`/`end` son los ids que nombra el spec: el destino del pseudonodo inicial
    (o el paso `kind: start` si no hay pseudonodo) y el origen del pseudonodo final
    (o el elemento del final sintetico cuando el spec no nombra un paso final). Los
    pseudonodos sinteticos no son pasos; un paso real `kind: start`/`kind: end` si.
    """
    nodes = list(view.get("nodes") or [])
    by_doc = {n["doc"]: n for n in nodes if n.get("doc")}
    links = list(view.get("links") or [])

    def element_of_doc(doc: str) -> str:
        return _element_of_doc(by_doc, doc)

    # contencion grupo->paso desde los links `nest` (contains): paso -> grupo
    nest_group = _nest_group(links, element_of_doc)

    steps: list[SimpleNamespace] = []
    groups: dict[str, SimpleNamespace] = {}
    for node in nodes:
        data = node.get("data") or {}
        if node.get("collection") == "groups":
            groups[_element(node)] = SimpleNamespace(
                id=_element(node), label=node.get("label") or node.get("title") or _element(node),
                tone=data.get("tone"), detail=data.get("detail"),
            )
            continue
        if data.get("initial") or data.get("final"):
            continue  # pseudonodos sinteticos de sldb (`__initial`, `__final`, el final nombrado)
        steps.append(_step(node, links, element_of_doc, nest_group))

    return SimpleNamespace(
        title=view.get("title") or "",
        start=_start_id(nodes, links, steps, element_of_doc),
        end=_end_id(nodes, links, element_of_doc),
        steps=steps, groups=groups,
    )


__all__ = ["activity_from_view"]
