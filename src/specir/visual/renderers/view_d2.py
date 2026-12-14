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
- `state`: estados por ruta, las transiciones con el `label` compuesto (evento, `[cond]` y
  `/ accion` si la vista no los trae ya en el rotulo) y el inicial como un circulo que apunta
  a su estado, dentro del composito si el inicial es subestado. Sin estado de origen anonimo:
  eso (`ANY_STATE`) solo existe en la proyeccion grafo->IR, no en la vista de un SpecDoc.
- `deployment`: nodos y artefactos (`collection`) por su ruta y las conexiones con su
  `label` renderizado (protocolo y estereotipo incluidos); `deploy`/`manifest` punteadas.
- `sequence`: participantes y mensajes en orden (`a -> b: mensaje [condicion]`). D2 no tiene
  grupos de secuencia: el `data.group` no se emite (en la IR tampoco se emite).

- `class` (nuevo: la IR de D2 no tenia exporte de clase): paquetes por ruta, miembros
  como hijos del nodo de la clase (`+nombre: tipo` / `+metodo(params): retorno`, con
  los defaults de la vista) y relaciones con su rotulo.
- `activity`: misma salida que el `_activity` de la IR (carriles como contenedores,
  formas por `kind`, notas, `__start`/`__end` sinteticos salvo paso propio).

Pendiente declarado:

- `component_view_matrix` y `bpmn`: no tienen exporte D2 (la IR tampoco). Sus exportes
  desde la vista son Vega (`view_vega`) y BPMN (`renderers/bpmn.py`), respectivamente.
"""

from __future__ import annotations

import json
import re
from typing import Any

_SUPPORTED = ("component", "state", "deployment", "sequence", "class", "activity")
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


def _unique_ids(nodes) -> dict[str, str]:
    ids: dict[str, str] = {}
    taken: set[str] = set()
    for node in nodes:
        base = _id(node)
        candidate, num = base, 2
        while candidate in taken:
            candidate, num = f"{base}_{num}", num + 1
        taken.add(candidate)
        ids[node["doc"]] = candidate
    return ids


def _index(view: dict[str, Any]):
    nodes = list(view.get("nodes") or [])
    by_doc = {node["doc"]: node for node in nodes if node.get("doc")}
    ids = _unique_ids(nodes)
    parent: dict[str, str] = {}
    children: dict[str, list[str]] = {}
    for link in view.get("links") or []:
        if link.get("draw") == "nest" and link.get("source") in ids and link.get("target") in ids:
            parent.setdefault(link["target"], link["source"])
            children.setdefault(link["source"], []).append(link["target"])
    edges = [link for link in view.get("links") or [] if link.get("draw") != "nest" and link.get("source") in ids and link.get("target") in ids]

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


def _state_initial_lines(nodes, parent, ids, path) -> list[str]:
    lines = []
    for node in nodes:
        data = node.get("data") or {}
        initial = data.get("initial") or any(m.get("id") == "initial" for m in node.get("markers") or [])
        if not initial:
            continue
        prefix = f"{path(parent[node['doc']])}." if node["doc"] in parent else ""
        pseudo = f"{prefix}__initial_{ids[node['doc']]}"
        lines.append(f"{pseudo}: \"\"")
        lines.append(f"{pseudo}.shape: circle")
        lines.append(f"{pseudo} -> {path(node['doc'])}")
    return lines


def _state_transition_lines(edges, path) -> list[str]:
    lines = []
    for link in edges:
        data = link.get("data") or {}
        text = link.get("label") or data.get("event") or ""
        cond = data.get("cond")
        if cond and f"[{cond}]" not in text:
            text = f"{text} [{cond}]" if text else f"[{cond}]"
        if data.get("action") and data["action"] not in text:
            text = f"{text} / {data['action']}".strip(" /")
        src, dst = path(link["source"]), path(link["target"])
        lines.append(f"{src} -> {dst}: {_q(text)}" if text else f"{src} -> {dst}")
    return lines


def _state(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges, path = _index(view)
    lines = ["direction: right"]
    for node in nodes:
        lines.append(f"{path(node['doc'])}: {_q(_label(node))}")
    lines.extend(_state_initial_lines(nodes, parent, ids, path))
    lines.extend(_state_transition_lines(edges, path))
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


def _d2_seg(raw: str, taken: set[str]) -> str:
    base = _UNSAFE.sub("_", str(raw)) or "node"
    candidate, num = base, 2
    while candidate in taken:
        candidate, num = f"{base}_{num}", num + 1
    taken.add(candidate)
    return candidate


def _d2_member_lines(node, prefix: str, lines: list[str], taken: set[str]) -> None:
    from specir.visual.renderers.view_class import VISIBILITY, member_params

    for attribute in node.attributes:
        vis = VISIBILITY.get(str(attribute.get("visibility") or "public"), "+")
        text = f"{vis}{attribute.get('name', '')}: {attribute.get('type', '')}"
        lines.append(f"{prefix}.{_d2_seg(str(attribute.get('name', 'attr')), taken)}: {_q(text)}")
    for method in node.methods:
        vis = VISIBILITY.get(str(method.get("visibility") or "public"), "+")
        text = f"{vis}{method.get('name', '')}({member_params(method)}): {method.get('returns', '')}"
        lines.append(f"{prefix}.{_d2_seg(str(method.get('name', 'method')), taken)}: {_q(text)}")


def _d2_emit_package(package, prefix, lines, paths, packages, classes, taken) -> None:
    ref = f"{prefix}{_d2_seg(package.id, taken)}"
    paths[package.id] = ref
    lines.append(f"{ref}: {_q(package.label)}")
    for child_id in package.contains:
        if child_id in packages:
            _d2_emit_package(packages[child_id], f"{ref}.", lines, paths, packages, classes, taken)
        elif child_id in classes:
            node = classes[child_id]
            cref = f"{ref}.{_d2_seg(node.id, taken)}"
            paths[node.id] = cref
            lines.append(f"{cref}: {_q(node.label)}")
            _d2_member_lines(node, cref, lines, taken)


def _class(view: dict[str, Any]) -> str:
    from specir.visual.renderers.view_class import class_from_view

    data = class_from_view(view)
    lines = ["direction: right"]
    taken: set[str] = set()
    paths: dict[str, str] = {}
    packages = {p.id: p for p in data.packages}
    classes = {c.id: c for c in data.classes}
    nested = {ref for p in data.packages for ref in p.contains if ref in packages}
    for package in data.packages:
        if package.id not in nested:
            _d2_emit_package(package, "", lines, paths, packages, classes, taken)
    for node in data.classes:
        if node.id not in data.contained:
            ref = _d2_seg(node.id, taken)
            paths[node.id] = ref
            lines.append(f"{ref}: {_q(node.label)}")
            _d2_member_lines(node, ref, lines, taken)
    for pkg in data.packages:  # paquetes huerfanos de un ciclo de contains
        if pkg.id not in paths:
            _d2_emit_package(pkg, "", lines, paths, packages, classes, taken)
    for edge in data.relations:
        src = paths.get(edge.from_, _d2_seg(edge.from_, taken))
        dst = paths.get(edge.to, _d2_seg(edge.to, taken))
        lines.append(f"{src} -> {dst}: {_q(edge.label or edge.relation)}")
    return "\n".join(lines)


def _activity_ends(data):
    by_id = {s.id: s for s in data.steps}
    start_step = by_id.get(data.start) if data.start else None
    end_step = by_id.get(data.end) if data.end else None
    own_start = start_step is not None and start_step.kind == "start"
    own_end = end_step is not None and end_step.kind == "end"
    return by_id, start_step, end_step, own_start, own_end


def _activity_paths(data):
    lanes = list(dict.fromkeys(s.partition for s in data.steps if s.partition))
    lane_key = {lane: f"__lane{i}" for i, lane in enumerate(lanes)}
    path = {s.id: f"{lane_key[s.partition]}.{s.id}" if s.partition else s.id for s in data.steps}
    return lanes, lane_key, path


def _activity_node_lines(step, ref: str) -> list[str]:
    out = [f"{ref}: {_q(step.label)}"]
    if step.kind in ("decision", "merge"):
        out.append(f"{ref}.shape: diamond")
    elif step.kind in ("start", "end"):
        out.append(f"{ref}.shape: circle")
    if step.notes:
        out.append(f"{ref}__note: {_q(step.notes)}")
        out.append(f"{ref}__note.shape: page")
    return out


def _activity_dest(path: dict, data, target: str) -> str:
    return path[target] if target in path else ("__end" if target == data.end else target)


def _activity_edge_lines(data, path: dict) -> list[str]:
    lines = []
    for step in data.steps:
        ref = path[step.id]
        if step.kind == "decision":
            for branch, target in step.branches.items():
                lines.append(f"{ref} -> {_activity_dest(path, data, target)}: {_q(branch)}")
        elif step.next:
            lines.append(f"{ref} -> {_activity_dest(path, data, step.next)}")
        if step.notes:
            lines.append(f"{ref} -- {ref}__note: {{style.stroke-dash: 3}}")
    return lines


def _activity(view: dict[str, Any]) -> str:
    from specir.visual.renderers.view_activity import activity_from_view

    data = activity_from_view(view)
    _by_id, _start_step, end_step, own_start, own_end = _activity_ends(data)
    lines = ["direction: down"]
    if data.start and not own_start:
        lines.append("__start: Start")
    lanes, lane_key, path = _activity_paths(data)
    for lane in lanes:
        lines.append(f'{lane_key[lane]}: {_q(lane)}')
    for step in data.steps:
        lines.extend(_activity_node_lines(step, path[step.id]))
    if data.end and not own_end:
        lines.append("__end: End")
    if data.start and not own_start:
        lines.append(f"__start -> {path.get(data.start, data.start)}")
    lines.extend(_activity_edge_lines(data, path))
    if end_step is not None and not own_end:
        lines.append(f"{path[end_step.id]} -> __end")
    return "\n".join(lines)


def view_to_d2(view: dict[str, Any]) -> str:
    """D2 desde una vista resuelta de sldb (`resolve_view`).

    Cubre `component`, `state`, `deployment`, `sequence`, `class` y `activity` (ver el
    docstring del modulo); cualquier otro `diagram_type` lanza `ValueError`.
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
    if kind == "class":
        return _class(view)
    if kind == "activity":
        return _activity(view)
    raise ValueError(
        f"diagram_type {kind!r} has no D2-from-view exporter yet "
        f"(supported: {', '.join(_SUPPORTED)}); component_view_matrix and bpmn have no D2 exporter"
    )


__all__ = ["view_to_d2"]
