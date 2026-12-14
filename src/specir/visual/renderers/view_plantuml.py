"""PlantUML desde una vista resuelta (`sldb.api.notations.resolve_view` / `resolve_documents`).

Es el primer exporte de texto migrado a la vista resuelta de sldb (el precedente es
`view_mermaid`): la notacion ya eligio rotulo, keyword, estilo y anidamiento de cada nodo y
cada link trae su relacion y su rotulo renderizado, asi que aqui solo se traduce a sintaxis
PlantUML; nada se recalcula y no se usa `specir.visual.ir`.

Cubre los tipos que la vista trae enteros, medido sobre las vistas que sldb resuelve de los
specs de fixture:

- `component`: `element`/`label`/`kind`/`style` (tema claro) de cada nodo, el anidamiento por
  los links `draw=nest` y las aristas con `relation` y `label` renderizado. El `fill` resuelto
  se vuelca como fondo (`#…`) y el `stroke` como borde (`##…`) de cada elemento. Los ids con
  caracteres que PlantUML no acepta en un alias (`-`, `.`, …) se sanitizan (`ZONA-afuera` ->
  `ZONA_afuera`, desambiguando colisiones): el texto original queda en el rotulo entrecomillado.
- `state`: `element`/`label`, el inicial por `data.initial` (o el marker `initial`), el
  anidamiento por `nest` y las transiciones con `data.event/cond/action` y el `label` ya
  compuesto por la notacion. Sin estado de origen anonimo: eso (`ANY_STATE`) solo existe en
  la proyeccion grafo->IR, no en la vista de un SpecDoc.
- `deployment`: nodos y artefactos (`collection`), el anidamiento por `nest` y las conexiones
  con `relation` (`connects`/`deploy`/`manifest`) y el `label` renderizado (protocolo y
  estereotipo incluidos).
- `sequence`: participantes por `kind` (o por `shape` si el kind viene vacio) y mensajes en
  orden, con la flecha segun `relation`/`data.kind`, `data.message`, `link.condition` y
  `data.group`. Su layout es `lanes`, pero un `sequenceDiagram` no es un grafo: no aplica.

- `class` (sldb 02adbe749): los compartimentos ya traen `visibility`/`static`/`abstract`
  con los defaults del modelo, los paquetes llegan como nodos con su fill resuelto y las
  relaciones con multiplicidades. Cambio de salida declarado: la direccion sale del layout
  de la notacion (la vista no trae el `data.direction` del spec; ver `view_class`).
- `activity`: el paseo `start`/`if-else`/`stop` con carriles se reconstruye de la vista
  (`view_activity`: `data.next/branches/partition/notes`, pseudonodos inicial/final);
  misma salida que el recorrido de la IR, salvo una correccion: las ramas se toman por
  orden de `branches` (la IR buscaba las claves `yes`/`no` y perdia las ramas con otro
  rotulo, p. ej. `si`/`no`). Los `groups` no se dibujan en PlantUML, igual que en la IR.

Pendiente declarado:

- `component_view_matrix`: no tiene exporte PlantUML (el de la IR tampoco); su exporte es
  Vega (`view_vega`).
"""

from __future__ import annotations

import re
from typing import Any

_SUPPORTED = ("component", "state", "deployment", "sequence", "class", "activity")
_COMPONENT_KW = {"boundary": "rectangle", "database": "database"}
_DEPLOYMENT_KW = {"database": "database"}
_PARTICIPANT_KW = {"actor": "actor", "boundary": "boundary", "database": "database"}
_SHAPE_PARTICIPANT_KW = {"stick-figure": "actor", "boundary-lifeline": "boundary"}
_SEQ_ARROW = {"sync": "->", "async": "->>", "return": "<--"}
_SEQ_RELATION_ARROW = {"sends_async": "->>", "returns": "<--"}
_UNSAFE_ID = re.compile(r"[^A-Za-z0-9_]")


def _esc(text: Any) -> str:
    """Rotulo entrecomillado de PlantUML: sin comillas dobles literales."""
    return str(text or "").replace('"', "'")


def _id(node: dict[str, Any]) -> str:
    return node.get("element") or str(node.get("doc", "")).split(":", 1)[-1].rsplit(".", 1)[-1]


def _label(node: dict[str, Any]) -> str:
    return node.get("label") or node.get("title") or _id(node)


def _safe_ids(nodes: list[dict[str, Any]]) -> dict[str, str]:
    """Alias PlantUML validos: sin `-`/`.`/…, desambiguados con sufijo numerico (el rotulo
    conserva el id original). Mismo criterio que las ids seguras de mermaid/D2."""
    mapping: dict[str, str] = {}
    taken: set[str] = set()
    for node in nodes:
        doc = node.get("doc")
        if not doc or doc in mapping:
            continue
        base = _UNSAFE_ID.sub("_", _id(node)) or "node"
        candidate, num = base, 2
        while candidate in taken:
            candidate, num = f"{base}_{num}", num + 1
        taken.add(candidate)
        mapping[doc] = candidate
    return mapping


def _index(view: dict[str, Any]):
    nodes = list(view.get("nodes") or [])
    ids = _safe_ids(nodes)
    by_doc = {node["doc"]: node for node in nodes if node.get("doc")}
    parent: dict[str, str] = {}
    children: dict[str, list[str]] = {}
    for link in view.get("links") or []:
        if link.get("draw") == "nest" and link.get("source") in ids and link.get("target") in ids:
            parent.setdefault(link["target"], link["source"])
            children.setdefault(link["source"], []).append(link["target"])
    edges = [
        link for link in view.get("links") or []
        if link.get("draw") != "nest" and link.get("source") in ids and link.get("target") in ids
    ]
    return nodes, ids, by_doc, parent, children, edges


def _light(node: dict[str, Any], prop: str) -> str:
    value = (node.get("style") or {}).get(prop)
    if isinstance(value, dict):
        return str(value.get("light") or "")
    return str(value or "")


def _color_suffix(node: dict[str, Any]) -> str:
    """`fill` (tema claro) como fondo PlantUML (`#color`) y `stroke` como borde (`##color`).

    El token de color va sin el `#` inicial si lo trae: `#aabbcc` de fondo y `##112233` de
    borde (volcar el fill con su `#` a continuacion del marcador daba `##aabbcc`, es decir
    borde en vez de fondo y el elemento salia con el fondo por defecto)."""
    parts = []
    fill = _light(node, "fill")
    if fill:
        parts.append(f"#{fill.lstrip('#')}")
    stroke = _light(node, "stroke")
    if stroke:
        parts.append(f"##{stroke.lstrip('#')}")
    return " " + " ".join(parts) if parts else ""


def _stereotype(node: dict[str, Any]) -> str:
    return f" <<{node['kind']}>>" if node.get("kind") else ""


def _component(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges = _index(view)
    lines = ["@startuml"]

    def emit(doc: str, indent: str) -> None:
        node = by_doc[doc]
        if doc in children:
            lines.append(f'{indent}package "{_esc(_label(node))}" as {ids[doc]}{_stereotype(node)}{_color_suffix(node)} {{')
            for child in children[doc]:
                emit(child, indent + "  ")
            lines.append(f"{indent}}}")
            return
        kw = _COMPONENT_KW.get(node.get("kind") or "", "component")
        lines.append(f'{indent}{kw} "{_esc(_label(node))}" as {ids[doc]}{_stereotype(node)}{_color_suffix(node)}')

    for node in nodes:
        if node["doc"] not in parent:
            emit(node["doc"], "")
    lines.append("")
    for link in edges:
        arrow = "..>" if link.get("line") in ("dashed", "dotted") else "---" if link.get("target_end") == "none" else "-->"
        text = link.get("label") or link.get("relation") or ""
        lines.append(f"{ids[link['source']]} {arrow} {ids[link['target']]}" + (f" : {_esc(text)}" if text else ""))
    lines.append("@enduml")
    return "\n".join(lines)


def _is_initial_node(node) -> bool:
    data = node.get("data") or {}
    return bool(data.get("initial") or any(m.get("id") == "initial" for m in node.get("markers") or []))


def _emit_view_state(doc: str, indent: str, by_doc, children, ids, lines) -> None:
    node = by_doc[doc]
    if doc not in children:
        if node.get("label") and node["label"] != _id(node):
            lines.append(f'{indent}state "{_esc(node["label"])}" as {ids[doc]}')
        return
    lines.append(f'{indent}state "{_esc(_label(node))}" as {ids[doc]} {{')
    for child in children[doc]:
        _emit_view_state(child, indent + "  ", by_doc, children, ids, lines)
    # inicial interna del compuesto, dentro del bloque
    for child in children[doc]:
        if _is_initial_node(by_doc[child]):
            lines.append(f"{indent}  [*] --> {ids[child]}")
    lines.append(f"{indent}}}")


def _view_state_transitions(edges, ids) -> list[str]:
    lines = []
    for link in edges:
        data = link.get("data") or {}
        text = link.get("label") or data.get("event") or ""
        cond = data.get("cond")
        if cond and f"[{cond}]" not in text:
            text = f"{text} [{cond}]".strip()
        if data.get("action") and data["action"] not in text:
            text = f"{text} / {data['action']}".strip(" /")
        lines.append(f"{ids[link['source']]} --> {ids[link['target']]} : {_esc(text)}")
    return lines


def _state(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges = _index(view)
    lines = ["@startuml"]
    for node in nodes:
        if node["doc"] not in parent:
            _emit_view_state(node["doc"], "", by_doc, children, ids, lines)
    for node in nodes:
        if node["doc"] in parent:  # la inicial de un hijo ya salio dentro de su compuesto
            continue
        if _is_initial_node(node):
            lines.append(f"[*] --> {ids[node['doc']]}")
            break
    lines.append("")
    lines.extend(_view_state_transitions(edges, ids))
    lines.append("@enduml")
    return "\n".join(lines)


def _deployment(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges = _index(view)
    lines = ["@startuml"]

    def emit(doc: str, indent: str) -> None:
        node = by_doc[doc]
        if node.get("collection") == "artifacts" and doc not in children:
            lines.append(f'{indent}artifact "{_esc(_label(node))}" as {ids[doc]}')
            return
        kw = _DEPLOYMENT_KW.get(node.get("kind") or "", "node")
        if doc in children:
            lines.append(f'{indent}{kw} "{_esc(_label(node))}" as {ids[doc]} {{')
            for child in children[doc]:
                emit(child, indent + "  ")
            lines.append(f"{indent}}}")
        else:
            lines.append(f'{indent}{kw} "{_esc(_label(node))}" as {ids[doc]}')

    for node in nodes:
        if node["doc"] not in parent:
            emit(node["doc"], "")
    lines.append("")
    for link in edges:
        arrow = "..>" if link.get("relation") in ("deploy", "manifest") else "-->"
        text = link.get("label") or ""
        lines.append(f"{ids[link['source']]} {arrow} {ids[link['target']]}" + (f" : {_esc(text)}" if text else ""))
    lines.append("@enduml")
    return "\n".join(lines)


def _seq_participant_lines(nodes, ids) -> list[str]:
    lines = []
    for node in nodes:
        kw = _PARTICIPANT_KW.get(node.get("kind") or "") or _SHAPE_PARTICIPANT_KW.get(node.get("shape") or "", "participant")
        lines.append(f"{kw} {ids[node['doc']]}")
    return lines


def _seq_group_transition(link, data, current, lines) -> str:
    group = data.get("group")
    if group == current:
        return current
    if current is not None:
        lines.append("end")
    if group is not None:
        lines.append(f"group {group}")
    return group


def _seq_message_line(link, data, ids) -> str:
    arrow = _SEQ_ARROW.get(str(data.get("kind") or "")) or _SEQ_RELATION_ARROW.get(link.get("relation") or "", "->")
    text = data.get("message") or link.get("label") or ""
    line = f"{ids[link['source']]} {arrow} {ids[link['target']]}: {text}"
    if link.get("condition"):
        line += f"  [{link['condition']}]"
    return line


def _sequence(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, _parent, _children, edges = _index(view)
    lines = ["@startuml", *_seq_participant_lines(nodes, ids), ""]
    current = None
    for link in edges:
        data = link.get("data") or {}
        current = _seq_group_transition(link, data, current, lines)
        lines.append(_seq_message_line(link, data, ids))
    if current is not None:
        lines.append("end")
    lines.append("@enduml")
    return "\n".join(lines)


def _plantuml_class_lines(node, indent: str, alias) -> list[str]:
    from specir.visual.renderers.view_class import VISIBILITY, member_params

    keyword = {"interface": "interface", "protocol": "interface", "abstract": "abstract class", "enum": "enum"}.get(node.kind, "class")
    stereotype = f" <<{node.kind}>>" if node.kind in {"record", "protocol"} else ""
    out = [f'{indent}{keyword} "{_esc(node.label)}" as {alias(node.id)}{stereotype} {{']
    for attribute in node.attributes:
        modifier = "{static} " if attribute.get("static") else ""
        vis = VISIBILITY.get(str(attribute.get("visibility") or "public"), "+")
        out.append(f"{indent}    {modifier}{vis}{attribute.get('name', '')}: {attribute.get('type', '')}")
    for method in node.methods:
        modifier = "{static} " if method.get("static") else "{abstract} " if method.get("abstract") else ""
        vis = VISIBILITY.get(str(method.get("visibility") or "public"), "+")
        out.append(f"{indent}    {modifier}{vis}{method.get('name', '')}({member_params(method)}): {method.get('returns', '')}")
    out.append(f"{indent}}}")
    return out


def _emit_plantuml_package(package, indent, lines, packages, by_id, alias) -> None:
    color = f" #{package.fill.lstrip('#')}" if package.fill else ""
    lines.append(f'{indent}package "{_esc(package.label)}" as {alias(package.id)}{color} {{')
    for ref in package.contains:
        if ref in packages:
            _emit_plantuml_package(packages[ref], indent + "    ", lines, packages, by_id, alias)
        elif ref in by_id:
            lines.extend(_plantuml_class_lines(by_id[ref], indent + "    ", alias))
    lines.append(f"{indent}}}")


def _plantuml_class_relations(data, alias) -> list[str]:
    lines = []
    for edge in data.relations:
        source = alias(edge.from_)
        target = alias(edge.to)
        if edge.from_multiplicity:
            source += f' "{edge.from_multiplicity}"'
        if edge.to_multiplicity:
            target = f'"{edge.to_multiplicity}" ' + target
        arrow = {"inheritance": "--|>", "realization": "..|>", "composition": "*--", "aggregation": "o--", "association": "-->", "dependency": "..>"}.get(edge.relation, "-->")
        line = f"{source} {arrow} {target}"
        if edge.label:
            line += f" : {_esc(edge.label)}"
        lines.append(line)
    return lines


def _class(view: dict[str, Any]) -> str:
    from specir.visual.renderers.view_class import class_from_view

    data = class_from_view(view)
    safe = _safe_ids(list(view.get("nodes") or []))
    doc_of = {(_id(n)): n.get("doc") for n in view.get("nodes") or []}

    def alias(raw: str) -> str:
        return safe.get(doc_of.get(raw, ""), _UNSAFE_ID.sub("_", raw) or "node")

    lines = ["@startuml", "skinparam classAttributeIconSize 0"]
    if data.direction == "LR":
        lines.append("left to right direction")
    by_id = {c.id: c for c in data.classes}
    packages = {p.id: p for p in data.packages}
    nested = {ref for p in data.packages for ref in p.contains if ref in packages}

    for package in data.packages:
        if package.id not in nested:
            _emit_plantuml_package(package, "", lines, packages, by_id, alias)
    for node in data.classes:
        if node.id not in data.contained:
            lines.extend(_plantuml_class_lines(node, "", alias))
    lines.extend(_plantuml_class_relations(data, alias))
    lines.append("@enduml")
    return "\n".join(lines)


def _emit_activity(current, end, visited, step_map, lane, lines) -> None:
    while current and current != end and current not in visited:
        visited.add(current)
        step = step_map.get(current)
        if step is None:
            break
        if step.partition and step.partition != lane[0]:
            lines.append(f"|{step.partition}|")
            lane[0] = step.partition
        if step.kind == "merge":
            current = step.next
            continue
        if step.kind == "start":
            if step.notes:
                lines.append(f"note right: {step.notes}")
            current = step.next
            continue
        if step.kind == "decision":
            _emit_activity_decision(step, end, visited, step_map, lane, lines)
            return
        lines.append(f":{step.label};")
        if step.notes:
            lines.append(f"note right: {step.notes}")
        current = step.next


def _emit_activity_decision(step, end, visited, step_map, lane, lines) -> None:
    lines.append(f"if ({step.label}?) then (yes)")
    targets = list((step.branches or {}).values())
    _emit_activity(targets[0] if targets else None, end, set(visited), step_map, lane, lines)
    lines.append("else (no)")
    _emit_activity(targets[1] if len(targets) > 1 else None, end, set(visited), step_map, lane, lines)
    lines.append("endif")


def _activity(view: dict[str, Any]) -> str:
    from specir.visual.renderers.view_activity import activity_from_view

    data = activity_from_view(view)
    lines = ["@startuml"]
    step_map = {s.id: s for s in data.steps}
    first = step_map.get(data.start) if data.start else None
    lane = [first.partition if first is not None and any(s.partition for s in data.steps) else None]
    if lane[0]:
        lines.append(f"|{lane[0]}|")
    entry = data.start or (data.steps[0].id if data.steps else None)
    if data.start:
        lines.append("start")

    _emit_activity(entry, data.end, set(), step_map, lane, lines)
    if data.end:
        lines.append("stop")
    lines.append("@enduml")
    return "\n".join(lines)


_RENDERERS = {"component": _component, "state": _state, "deployment": _deployment, "sequence": _sequence, "class": _class, "activity": _activity}


def view_to_plantuml(view: dict[str, Any]) -> str:
    """PlantUML desde una vista resuelta de sldb (`resolve_view`).

    Cubre `component`, `state`, `deployment`, `sequence`, `class` y `activity` (ver el
    docstring del modulo); cualquier otro `diagram_type` lanza `ValueError`.
    """
    kind = view.get("diagram_type") or ""
    render = _RENDERERS.get(kind)
    if render is None:
        raise ValueError(
            f"diagram_type {kind!r} has no PlantUML-from-view exporter yet "
            f"(supported: {', '.join(_SUPPORTED)}); component_view_matrix has no PlantUML exporter"
        )
    return render(view)


__all__ = ["view_to_plantuml"]
