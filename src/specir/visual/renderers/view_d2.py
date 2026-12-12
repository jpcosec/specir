"""D2 desde una vista resuelta (`sldb.api.notations.resolve_view` / `resolve_documents`).

Segundo exporte de texto migrado a la vista resuelta de sldb (tras `view_plantuml` y el
`view_mermaid`): la notacion ya eligio rotulo, keyword y anidamiento de cada nodo y cada link
trae su relacion y su rotulo renderizado, asi que aqui solo se traduce a sintaxis D2; nada se
recalcula y no se usa `specir.visual.ir`.

Cubre los mismos cuatro tipos que la vista trae enteros:

- `component`: nodos por su ruta de contenedores (`padre.hijo`) con su rotulo y las aristas
  con el `label` ya renderizado por la notacion. Cada miembro se emite una sola vez, dentro
  de su contenedor (las aristas usan esa ruta), y el `fill`/`stroke` resueltos de la vista
  (de `style.kinds` del spec) se vuelcan como `style.fill`/`style.stroke` de D2.
- `state`: estados por ruta, las transiciones con el `label` compuesto (evento, `[guard]` y
  `/ accion` si la vista no los trae ya en el rotulo) y el inicial como un circulo que apunta
  a su estado, dentro del composito si el inicial es subestado. Sin estado de origen anonimo:
  eso (`ANY_STATE`) solo existe en la proyeccion grafo->IR, no en la vista de un SpecDoc.
- `deployment`: nodos y artefactos (`collection`) por su ruta y las conexiones con su
  `label` renderizado (protocolo y estereotipo incluidos); `deploy`/`manifest` punteadas.
- `sequence`: participantes y mensajes en orden (`a -> b: mensaje [condicion]`). D2 no tiene
  grupos de secuencia: el `data.group` no se emite (en la IR tampoco se emite).

Pendientes declarados (la vista no los trae enteros; quedan sobre la IR):

- `class` y `activity`: los compartimentos llegan sin `visibility`/`static`/`abstract` y el
  recorrido `start`/`if-else`/`stop` con carriles es un paseo propio, como en PlantUML.
- `component_view_matrix` (Vega/matriz) y `bpmn`: la matriz deriva de varios `view` por etapa
  y BPMN usa ademas `groups` con `tone`/`detail`, que la vista no trae como nodos.
"""

from __future__ import annotations

import json
import re
from typing import Any

_SUPPORTED = ("component", "state", "deployment", "sequence")
_UNSAFE = re.compile(r"[^A-Za-z0-9_-]")


def _id(node: dict[str, Any]) -> str:
    raw = node.get("element") or str(node.get("doc", "")).split(":", 1)[-1].rsplit(".", 1)[-1]
    return _UNSAFE.sub("_", raw) or "node"


def _label(node: dict[str, Any]) -> str:
    label = node.get("label") or node.get("title") or _id(node)
    keyword = node.get("keyword")
    return f"{keyword} {label}" if keyword else str(label)


def _q(text: Any) -> str:
    """Rotulo D2 entrecomillado (JSON string: comillas y escapes validos en D2)."""
    return json.dumps(str(text or ""), ensure_ascii=False)


def _index(view: dict[str, Any]):
    nodes = list(view.get("nodes") or [])
    by_doc = {node["doc"]: node for node in nodes if node.get("doc")}
    ids: dict[str, str] = {}
    taken: set[str] = set()
    for node in nodes:
        base = _id(node)
        candidate, num = base, 2
        while candidate in taken:
            candidate, num = f"{base}_{num}", num + 1
        taken.add(candidate)
        ids[node["doc"]] = candidate
    parent: dict[str, str] = {}
    children: dict[str, list[str]] = {}
    for link in view.get("links") or []:
        if link.get("draw") == "nest" and link.get("source") in ids and link.get("target") in ids:
            parent.setdefault(link["target"], link["source"])
            children.setdefault(link["source"], []).append(link["target"])
    edges = [l for l in view.get("links") or [] if l.get("draw") != "nest" and l.get("source") in ids and l.get("target") in ids]

    def path(doc: str) -> str:
        parts = []
        current: str | None = doc
        seen = set()
        while current is not None and current not in seen:
            seen.add(current)
            parts.append(ids[current])
            current = parent.get(current)
        return ".".join(reversed(parts))

    return nodes, ids, by_doc, parent, children, edges, path


def _light(node: dict[str, Any], prop: str) -> str:
    value = (node.get("style") or {}).get(prop)
    if isinstance(value, dict):
        return str(value.get("light") or "")
    return str(value or "")


def _graph(view: dict[str, Any], *, dashed_relations: tuple[str, ...] = ()) -> str:
    nodes, _ids, _by_doc, _parent, _children, edges, path = _index(view)
    lines = ["direction: right"]
    for node in nodes:
        lines.append(f"{path(node['doc'])}: {_q(_label(node))}")
    # colores ya resueltos por la vista (tema claro), tras declarar los nodos
    for node in nodes:
        for prop in ("fill", "stroke"):
            color = _light(node, prop)
            if color:
                lines.append(f"{path(node['doc'])}.style.{prop}: {_q(color)}")
    for link in edges:
        text = link.get("label") or link.get("relation") or ""
        dashed = " {style.stroke-dash: 3}" if link.get("line") in ("dashed", "dotted") or link.get("relation") in dashed_relations else ""
        src, dst = path(link["source"]), path(link["target"])
        if text:
            lines.append(f"{src} -> {dst}: {_q(text)}{dashed}")
        elif dashed:
            lines.append(f"{src} -> {dst}:{dashed}")
        else:
            lines.append(f"{src} -> {dst}")
    return "\n".join(lines)


def _state(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges, path = _index(view)
    lines = ["direction: right"]
    for node in nodes:
        lines.append(f"{path(node['doc'])}: {_q(_label(node))}")
    for node in nodes:
        data = node.get("data") or {}
        initial = data.get("initial") or any(m.get("id") == "initial" for m in node.get("markers") or [])
        if not initial:
            continue
        # el pseudo-inicial vive junto al estado (dentro del composito si es subestado)
        prefix = f"{path(parent[node['doc']])}." if node["doc"] in parent else ""
        pseudo = f"{prefix}__initial_{ids[node['doc']]}"
        lines.append(f"{pseudo}: \"\"")
        lines.append(f"{pseudo}.shape: circle")
        lines.append(f"{pseudo} -> {path(node['doc'])}")
    for link in edges:
        data = link.get("data") or {}
        text = link.get("label") or data.get("on") or ""
        if data.get("guard") and f"[{data['guard']}]" not in text:
            text = f"{text} [{data['guard']}]"
        if data.get("action") and data["action"] not in text:
            text = f"{text} / {data['action']}".strip(" /")
        src, dst = path(link["source"]), path(link["target"])
        lines.append(f"{src} -> {dst}: {_q(text)}" if text else f"{src} -> {dst}")
    return "\n".join(lines)


def _sequence(view: dict[str, Any]) -> str:
    nodes, _ids, _by_doc, _parent, _children, edges, _path = _index(view)
    lines = ["direction: right"]
    for node in nodes:
        lines.append(f"{_ids[node['doc']]}: {_q(_label(node))}")
    for link in edges:
        data = link.get("data") or {}
        text = data.get("message") or link.get("label") or ""
        if link.get("condition"):
            text = f"{text} [{link['condition']}]" if text else f"[{link['condition']}]"
        src, dst = _ids[link["source"]], _ids[link["target"]]
        lines.append(f"{src} -> {dst}: {_q(text)}" if text else f"{src} -> {dst}")
    return "\n".join(lines)


def view_to_d2(view: dict[str, Any]) -> str:
    """D2 desde una vista resuelta de sldb (`resolve_view`).

    Cubre `component`, `state`, `deployment` y `sequence` (ver el docstring del modulo);
    cualquier otro `diagram_type` lanza `ValueError` y queda declarado pendiente.
    """
    kind = view.get("diagram_type") or ""
    if kind == "component":
        return _graph(view)
    if kind == "deployment":
        return _graph(view, dashed_relations=("deploy", "manifest"))
    if kind == "state":
        return _state(view)
    if kind == "sequence":
        return _sequence(view)
    raise ValueError(
        f"diagram_type {kind!r} has no D2-from-view exporter yet "
        f"(supported: {', '.join(_SUPPORTED)}); class, activity, component_view_matrix "
        "and bpmn stay on the IR renderers until sldb's view carries what they need"
    )


__all__ = ["view_to_d2"]
