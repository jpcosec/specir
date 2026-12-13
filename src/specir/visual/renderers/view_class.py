"""De la vista resuelta de clase a la estructura que recorren los exportes de texto.

Los exportes PlantUML y Mermaid de clase (y el D2 nuevo) comparten paquetes anidados,
compartimentos con miembros y relaciones: aqui se traduce la vista de `resolve_view`
a esa estructura (`SimpleNamespace`, sin pasar por `specir.visual.ir`), una sola vez.

Lo que trae la vista (sldb 02adbe749): cada clase con sus compartimentos
`data.attributes`/`data.methods` ya con los defaults del miembro (`visibility`,
`static`, `abstract`); el `kind` del nodo y, cuando viene vacio, el glifo elegido
(`uml-class.class`/`interface`/`protocol`/`abstract`/`enum`/`record`); los paquetes
como nodos contenedores con su `style` ya resuelto (fill/stroke de `style.kinds`,
tema claro incluido); y las relaciones con `relation`, `label` y las multiplicidades
en `data.from_multiplicity`/`data.to_multiplicity` (y en `source_label`/`target_label`).

Pendiente declarado para sldb: la `direction` viene del layout de la notacion
(`uml-class` declara `TB`), no del spec: un spec con `data.direction: LR` resolvia
`LR` en la IR y `TB` en la vista. Los exportes de clase desde la vista usan la del
layout; pedir a sldb que la vista traiga la direccion del spec.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

VISIBILITY = {"public": "+", "private": "-", "protected": "#", "package": "~"}


def _element(node: dict[str, Any]) -> str:
    return node.get("element") or str(node.get("doc", "")).split(":", 1)[-1].rsplit(".", 1)[-1]


def _class_kind(node: dict[str, Any]) -> str:
    if node.get("kind"):
        return str(node["kind"])
    glyph = str(node.get("glyph") or "").rsplit(".", 1)[-1]
    return glyph or "class"


def _items(node: dict[str, Any], path: str) -> list[dict[str, Any]]:
    for compartment in node.get("compartments") or []:
        if compartment.get("path") == path:
            return [item for item in compartment.get("items") or [] if isinstance(item, dict)]
    data = (node.get("data") or {}).get(path.rsplit(".", 1)[-1]) or []
    return [item for item in data if isinstance(item, dict)]


def _light(node: dict[str, Any], prop: str) -> str:
    value = (node.get("style") or {}).get(prop)
    if isinstance(value, dict):
        return str(value.get("light") or "")
    return str(value or "")


def _element_of_doc(by_doc: dict, doc: str) -> str:
    node = by_doc.get(doc)
    return _element(node) if node is not None else str(doc).rsplit(".", 1)[-1]


def _children_relations(view: dict, element_of_doc):
    children: dict[str, list[str]] = {}
    relations: list[SimpleNamespace] = []
    for link in view.get("links") or []:
        if link.get("draw") == "nest":
            children.setdefault(element_of_doc(link.get("source", "")), []).append(element_of_doc(link.get("target", "")))
            continue
        data = link.get("data") or {}
        relations.append(SimpleNamespace(
            from_=element_of_doc(link.get("source", "")), to=element_of_doc(link.get("target", "")),
            relation=link.get("relation") or "",
            label=link.get("label") or data.get("label") or None,
            from_multiplicity=data.get("from_multiplicity") or link.get("source_label") or None,
            to_multiplicity=data.get("to_multiplicity") or link.get("target_label") or None,
        ))
    return children, relations


def _classes(nodes: list) -> list:
    return [
        SimpleNamespace(
            id=_element(n), label=n.get("label") or n.get("title") or _element(n), kind=_class_kind(n),
            attributes=_items(n, "data.attributes"), methods=_items(n, "data.methods"),
        )
        for n in nodes if n.get("collection") == "classes"
    ]


def _packages(nodes: list, children: dict) -> list:
    return [
        SimpleNamespace(
            id=_element(n), label=n.get("label") or n.get("title") or _element(n),
            kind=n.get("kind") or "package", contains=children.get(_element(n), []),
            fill=_light(n, "fill"), stroke=_light(n, "stroke"),
        )
        for n in nodes if n.get("collection") == "packages"
    ]


def class_from_view(view: dict[str, Any]) -> SimpleNamespace:
    """`classes`/`packages`/`relations`/`direction` de una vista de clase.

    Cada clase: `id`, `label`, `kind`, `attributes` y `methods` (dicts del
    compartimento, con defaults). Cada paquete: `id`, `label`, `kind`, `contains`
    (ids en el orden de los links `nest`) y `style` (fill/stroke claros). Cada
    relacion: `from_`/`to` (ids), `relation`, `label`, `from_multiplicity`,
    `to_multiplicity`. `direction` es la del layout de la vista.
    """
    nodes = list(view.get("nodes") or [])
    by_doc = {n["doc"]: n for n in nodes if n.get("doc")}

    def element_of_doc(doc: str) -> str:
        return _element_of_doc(by_doc, doc)

    children, relations = _children_relations(view, element_of_doc)
    classes = _classes(nodes)
    packages = _packages(nodes, children)
    contained = {child for pkg in packages for child in pkg.contains}
    class_ids = {c.id for c in classes}
    direction = str((view.get("layout") or {}).get("direction") or "TB")
    return SimpleNamespace(
        title=view.get("title") or "", direction=direction, classes=classes, packages=packages,
        relations=relations, contained=contained, class_ids=class_ids,
    )


def package_ancestors(packages: list, package_id: str) -> list:
    """Los paquetes desde la raiz hasta `package_id` (incluido), como objetos."""
    by_id = {p.id: p for p in packages}
    parent = {child: p.id for p in packages for child in p.contains}
    path = [package_id]
    while path[0] in parent:
        path.insert(0, parent[path[0]])
    return [by_id[pid] for pid in path if pid in by_id]


def member_params(method: dict[str, Any]) -> str:
    return ", ".join(
        f"{p.get('name', '')}: {p.get('type', '')}" if isinstance(p, dict) else str(p)
        for p in method.get("parameters") or []
    )


__all__ = ["VISIBILITY", "class_from_view", "member_params", "package_ancestors"]
