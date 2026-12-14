"""Mermaid desde una vista resuelta (`notation_view.resolve_view` / `resolve_documents`).

Es la proyeccion estatica de lo mismo que graph_ui dibuja en vivo: la notacion ya eligio glifo,
forma, keyword, rotulo y compartimentos de cada nodo, el estilo ya esta resuelto con su
precedencia (glifo > style.kinds del spec > paleta) y cada link trae su trazo, terminales, rotulo
y color. Aqui solo se traduce a un `flowchart` de mermaid con layout ELK; nada se recalcula.

Cubre las vistas de layout `graph` (component, deployment, activity, clase, reflection) como
`flowchart`, y despacha por `diagram_type` los dos tipos que en mermaid no son un flowchart:
`state` (layout `graph`) como `stateDiagram-v2` y `sequence` (layout `lanes`) como
`sequenceDiagram`. Las demas no-grafo (`grid`/matriz) lanzan `ValueError` y el catalogo usa su
fuente renderizada. `class` y `activity` salen como flowchart generico desde aqui (lo usa el
catalogo), pero el exporte de texto (`MermaidRenderer` con un dict) despacha a
`view_to_mermaid_class`/`view_to_mermaid_activity`: el `classDiagram` y el flowchart de
actividad con carriles/notas de la IR, ahora desde la vista. `component_view_matrix` sigue
sobre Vega.

Aproximaciones de forma (mermaid no tiene todas las de la notacion): `package` es `notch-rect`
(mermaid no tiene la carpeta con pestana), `note` es `doc`, `node-box`/`artifact`/`class-box` son
rectangulos, `stick-figure` es un estadio. Los iconos (Lucide) son para superficies que los
dibujan; mermaid no los muestra.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Any

from specir.visual.renderers.mermaid import FLOWCHART_CONFIG

# forma de la notacion -> nodo de mermaid; `{l}` es el rotulo ya escapado
_SHAPES = {
    "box": '["{l}"]', "node-box": '["{l}"]', "class-box": '["{l}"]', "boundary-box": '["{l}"]',
    "artifact": '["{l}"]', "row-header": '["{l}"]', "column-header": '["{l}"]',
    "rounded-box": '("{l}")', "rounded-container": '("{l}")',
    "diamond": '{{"{l}"}}',
    "cylinder": '[("{l}")]',
    "stick-figure": '(["{l}"])',
    "queue": '@{{ shape: h-cyl, label: "{l}" }}',
    "cloud": '@{{ shape: cloud, label: "{l}" }}',
    "package": '@{{ shape: notch-rect, label: "{l}" }}',
    "note": '@{{ shape: doc, label: "{l}" }}',
}
# formas sin rotulo (pseudonodos)
_BARE = {"filled-circle": "@{ shape: sm-circ }", "bullseye": "@{ shape: fr-circ }"}
_DIRECTIONS = {"TB": "TD", "TD": "TD", "BT": "BT", "LR": "LR", "RL": "RL"}
_UNSAFE_ID = re.compile(r"[^A-Za-z0-9_]")
_SEQ_ARROW = {"sync": "->>", "async": "-->>", "return": "-->>"}
_SEQ_RELATION_ARROW = {"sends_async": "-->>", "returns": "-->>"}


def _esc(text: Any) -> str:
    """Rotulo de mermaid con htmlLabels: HTML escapado, comillas como entidad de mermaid."""
    return html.escape(str(text), quote=False).replace('"', "#quot;")


def _item(value: Any) -> str:
    """Un elemento de compartimento: atributo `name: type`, metodo `name(params): returns` o texto."""
    if isinstance(value, dict):
        name = value.get("name", "")
        if "parameters" in value or "returns" in value:
            params = ", ".join(f"{p.get('name', '')}: {p.get('type', '')}" if isinstance(p, dict) else str(p) for p in value.get("parameters") or [])
            returns = value.get("returns")
            return f"{name}({params})" + (f": {returns}" if returns else "")
        return f"{name}: {value['type']}" if value.get("type") else str(name)
    return str(value)


def _label(node: dict[str, Any]) -> str:
    """keyword, rotulo y compartimentos del nodo, ya resueltos por la notacion."""
    lines = [_esc(node["keyword"])] if node.get("keyword") else []
    label = _esc(node.get("label", ""))
    if node.get("label_style") == "italic":
        label = f"<i>{label}</i>"
    elif node.get("label_style") == "bold":
        label = f"<b>{label}</b>"
    lines.append(label)
    for compartment in node.get("compartments") or []:
        items = [_esc(_item(v)) for v in compartment.get("items") or []]
        if items:
            lines.append("<hr/>" + "<br/>".join(items))
    return "<br/>".join(item for item in lines if item) or " "


def _esc_message(text: Any) -> str:
    """Texto sin comillas de mermaid (mensaje de secuencia, rotulo de transicion): entidades."""
    s = "" if text is None else str(text)
    return s.replace(";", "#59;").replace("&", "#amp;").replace("<", "#lt;").replace(">", "#gt;")


def _esc_label(text: Any) -> str:
    """Rotulo entrecomillado de mermaid: comillas y angulos como entidades."""
    s = "" if text is None else str(text)
    return s.replace("&", "#amp;").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")


def _node_id(node: dict[str, Any]) -> str:
    return node.get("element") or str(node.get("doc", "")).split(":", 1)[-1].rsplit(".", 1)[-1]


def _safe_ids(nodes: list[dict[str, Any]]) -> dict[str, str]:
    """Ids que el lexer de mermaid acepta (`[-]` abre una flecha en state/sequence): se
    sustituyen los caracteres no seguros y se desambiguan con sufijo numerico; el rotulo
    conserva el texto original. Mismo criterio que el renderer de IR (`_state_ids`)."""
    taken = {n for n in (_node_id(node) for node in nodes) if not _UNSAFE_ID.search(n)}
    mapping: dict[str, str] = {}
    for node in nodes:
        original = _node_id(node)
        if original in mapping.values():
            continue
        if not _UNSAFE_ID.search(original) and original not in mapping.values():
            mapping[node["doc"]] = original
            continue
        base = _UNSAFE_ID.sub("_", original) or "node"
        candidate, num = base, 2
        while candidate in taken or candidate in mapping.values():
            candidate, num = f"{base}_{num}", num + 1
        taken.add(candidate)
        mapping[node["doc"]] = candidate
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
    edges = [link for link in view.get("links") or [] if link.get("draw") != "nest" and link.get("source") in ids and link.get("target") in ids]
    return nodes, ids, by_doc, parent, children, edges


def _is_initial(node: dict[str, Any]) -> bool:
    return bool((node.get("data") or {}).get("initial")) or any(m.get("id") == "initial" for m in node.get("markers") or [])


def _sequence_participants(nodes, ids) -> list[str]:
    lines = []
    for node in nodes:
        kw = "actor" if node.get("kind") == "actor" or node.get("shape") in ("stick-figure",) else "participant"
        label = node.get("label") or node.get("title") or _node_id(node)
        alias = f" as {_esc_message(label)}" if label != ids[node["doc"]] else ""
        lines.append(f"    {kw} {ids[node['doc']]}{alias}")
    return lines


def _sequence_group_lines(link, data, current, ids, lines) -> str:
    group = data.get("group")
    if group == current:
        return current
    if current is not None:
        lines.append("    end")
    if group is not None:
        lines.append("    rect rgba(127, 127, 127, 0.1)")
        lines.append(f"    Note over {ids[link['source']]},{ids[link['target']]}: {_esc_message(group)}")
    return group


def _sequence_message_line(link, data, ids) -> str:
    arrow = _SEQ_ARROW.get(str(data.get("kind") or "")) or _SEQ_RELATION_ARROW.get(link.get("relation") or "", "->>")
    text = data.get("message") or link.get("label") or ""
    if link.get("condition"):
        text = f"{text} [{link['condition']}]" if text else f"[{link['condition']}]"
    return f"    {ids[link['source']]}{arrow}{ids[link['target']]}: {_esc_message(text)}"


def _view_sequence(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, _parent, _children, edges = _index(view)
    lines = ["sequenceDiagram", *_sequence_participants(nodes, ids)]
    current = None
    for link in edges:
        data = link.get("data") or {}
        current = _sequence_group_lines(link, data, current, ids, lines)
        lines.append(_sequence_message_line(link, data, ids))
    if current is not None:
        lines.append("    end")
    return "\n".join(lines)


def _emit_view_state(doc: str, indent: str, by_doc, children, ids, lines) -> None:
    node = by_doc[doc]
    label = _esc_label(node.get("label") or node.get("title") or _node_id(node))
    if doc not in children:
        lines.append(f'{indent}state "{label}" as {ids[doc]}')
        return
    lines.append(f'{indent}state "{label}" as {ids[doc]} {{')
    for child in children[doc]:
        _emit_view_state(child, indent + "    ", by_doc, children, ids, lines)
    for child in children[doc]:
        if _is_initial(by_doc[child]):
            lines.append(f"{indent}    [*] --> {ids[child]}")
    lines.append(f"{indent}}}")


def _view_state_transitions(edges, ids) -> list[str]:
    lines = []
    for link in edges:
        data = link.get("data") or {}
        text = link.get("label") or data.get("event") or ""
        cond = data.get("cond")
        if cond and f"[{cond}]" not in text:
            text = f"{text} [{cond}]" if text else f"[{cond}]"
        if data.get("action") and data["action"] not in text:
            text = f"{text} / {data['action']}".strip(" /")
        suffix = f" : {_esc_message(text)}" if text else ""
        lines.append(f"    {ids[link['source']]} --> {ids[link['target']]}{suffix}")
    return lines


def _view_state(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges = _index(view)
    lines = ["stateDiagram-v2"]
    for node in nodes:
        if node["doc"] not in parent:
            _emit_view_state(node["doc"], "    ", by_doc, children, ids, lines)
    for node in nodes:
        if node["doc"] not in parent and _is_initial(node):
            lines.append(f"    [*] --> {ids[node['doc']]}")
            break
    lines.extend(_view_state_transitions(edges, ids))
    return "\n".join(lines)


def _flow_nest(view: dict, ids: dict):
    nest = [link for link in view.get("links") or [] if link.get("draw") == "nest" and link["source"] in ids and link["target"] in ids]
    parent = {}
    for link in nest:
        parent.setdefault(link["target"], link["source"])
    children: dict[str, list[str]] = {}
    for child, owner in parent.items():
        children.setdefault(owner, []).append(child)
    return parent, children


@dataclass(frozen=True)
class _FlowEmitParams:
    """El contexto que la emisión del flowchart pasa de un nodo a sus hijos."""

    by_doc: dict
    children: dict
    ids: dict
    lines: list


def _flow_emit(doc: str, indent: str, params: _FlowEmitParams) -> None:
    by_doc, children, ids, lines = params.by_doc, params.children, params.ids, params.lines
    node = by_doc[doc]
    if doc in children:
        lines.append(f'{indent}subgraph {ids[doc]} ["{_label({**node, "compartments": []})}"]')
        for child in children[doc]:
            _flow_emit(child, indent + "    ", params)
        lines.append(f"{indent}end")
        return
    shape = node.get("shape", "")
    if shape in _BARE:
        lines.append(f"{indent}{ids[doc]}{_BARE[shape]}")
    else:
        lines.append(f"{indent}{ids[doc]}{_SHAPES.get(shape, _SHAPES['box']).format(l=_label(node))}")


def _flow_marker_lines(nodes: list, ids: dict) -> list[str]:
    # marcas (el pseudoestado inicial de un statechart): un punto que apunta a su elemento
    lines = []
    for node in nodes:
        for index, marker in enumerate(node.get("markers") or []):
            mid = f"{ids[node['doc']]}m{index}"
            lines.append(f"    {mid}{_BARE.get(marker.get('shape', ''), '@{ shape: sm-circ }')}")
            lines.append(f"    {mid} --> {ids[node['doc']]}")
    return lines


def _flow_edge_lines(view: dict, ids: dict, theme: str, edge_index: int):
    lines: list[str] = []
    link_styles: list[str] = []
    for link in view.get("links") or []:
        if link.get("draw") == "nest" or link["source"] not in ids or link["target"] not in ids:
            continue
        dashed = link.get("line") in ("dashed", "dotted")
        headless = link.get("target_end", "open-arrow") == "none"
        arrow = ("-.-" if headless else "-.->") if dashed else ("---" if headless else "-->")
        text = " ".join(t for t in (link.get("source_label"), link.get("label"), link.get("target_label")) if t)
        label = f'|"{_esc(text)}"|' if text else ""
        lines.append(f"    {ids[link['source']]} {arrow}{label} {ids[link['target']]}")
        if link.get("color"):
            link_styles.append(f"    linkStyle {edge_index} stroke:{link['color'][theme]}")
        edge_index += 1
    return lines, link_styles


def _flow_style_lines(nodes: list, ids: dict, theme: str, ink: str) -> list[str]:
    lines = []
    for node in nodes:
        style = node.get("style") or {}
        parts = [f"{prop}:{style[prop][theme]}" for prop in ("fill", "stroke") if prop in style]
        if parts:
            lines.append(f"    style {ids[node['doc']]} {','.join(parts)},color:{ink}")
    return lines


def view_to_mermaid(view: dict[str, Any], theme: str = "dark", ink: str | None = None) -> str:
    """Mermaid desde una vista resuelta de sldb.

    `component`/`deployment` (y el resto de layout `graph`) salen como `flowchart` ELK;
    `state` como `stateDiagram-v2` y `sequence` como `sequenceDiagram` (ver el docstring del
    modulo). `theme` elige el lado de cada color `{light, dark}` del flowchart; `ink` es el
    color del texto sobre un relleno (por defecto el de la paleta default para ese tema).
    """
    diagram_type = view.get("diagram_type") or ""
    if diagram_type == "sequence":
        return _view_sequence(view)
    layout = view.get("layout") or {}
    if layout.get("kind", "graph") != "graph":
        raise ValueError(f"layout {layout.get('kind')!r} is not a graph; view_to_mermaid draws graph layouts and sequence only")
    if diagram_type == "state":
        return _view_state(view)
    if ink is None:
        from specir.visual.notation_style import default_ink

        ink = default_ink()[theme]

    nodes = list(view.get("nodes") or [])
    ids = {node["doc"]: f"n{i}" for i, node in enumerate(nodes)}
    by_doc = {node["doc"]: node for node in nodes}
    parent, children = _flow_nest(view, ids)
    lines = [*FLOWCHART_CONFIG.split("\n"), f"flowchart {_DIRECTIONS.get(str(layout.get('direction') or 'TB'), 'TD')}"]
    for node in nodes:
        if node["doc"] not in parent:
            _flow_emit(node["doc"], "    ", _FlowEmitParams(by_doc, children, ids, lines))
    lines.extend(_flow_marker_lines(nodes, ids))
    edge_index = sum(len(n.get("markers") or []) for n in nodes)
    edge_lines, link_styles = _flow_edge_lines(view, ids, theme, edge_index)
    lines.extend(edge_lines)
    lines.extend(link_styles)
    lines.extend(_flow_style_lines(nodes, ids, theme, ink))
    return "\n".join(lines)


_CLASS_RELATION = {
    "inheritance": "--|>", "realization": "..|>", "composition": "*--",
    "aggregation": "o--", "association": "-->", "dependency": "..>",
}


def _class_type(value: str) -> str:
    return str(value or "").replace("<", "~").replace(">", "~")


def _mermaid_class_lines(node, indent: str) -> list[str]:
    from specir.visual.renderers.view_class import VISIBILITY, member_params

    out = [f'{indent}class {node.id}["{_esc(node.label)}"]', f"{indent}class {node.id} {{"]
    if node.kind != "class":
        annotation = "enumeration" if node.kind == "enum" else node.kind
        out.append(f"{indent}    <<{annotation}>>")
    for attribute in node.attributes:
        modifier = "$" if attribute.get("static") else ""
        vis = VISIBILITY.get(str(attribute.get("visibility") or "public"), "+")
        out.append(f"{indent}    {vis}{_class_type(attribute.get('type', ''))} {attribute.get('name', '')}{modifier}")
    for method in node.methods:
        modifier = "$" if method.get("static") else "*" if method.get("abstract") else ""
        vis = VISIBILITY.get(str(method.get("visibility") or "public"), "+")
        out.append(f"{indent}    {vis}{method.get('name', '')}({member_params(method)}){modifier} {_class_type(method.get('returns', ''))}")
    out.append(f"{indent}}}")
    return out


def _ns_name(label: str) -> str:
    return re.sub(r"[^0-9A-Za-z_]+", "_", label).strip("_") or "package"


def _class_owner(packages, node_id: str):
    return next((p.id for p in packages if node_id in p.contains), None)


def _mermaid_class_relations(data) -> list[str]:
    lines = []
    for edge in data.relations:
        source, target = edge.from_, edge.to
        if edge.from_multiplicity:
            source += f' "{edge.from_multiplicity}"'
        if edge.to_multiplicity:
            target = f'"{edge.to_multiplicity}" ' + target
        line = f"    {source} {_CLASS_RELATION.get(edge.relation, '-->')} {target}"
        if edge.label:
            line += f" : {_esc(edge.label)}"
        lines.append(line)
    return lines


def _mermaid_class_package_styles(data) -> list[str]:
    from specir.visual.renderers.view_class import package_ancestors

    groups: dict[tuple[str, str], list[str]] = {}
    for node in data.classes:
        owner = _class_owner(data.packages, node.id)
        if owner is None:
            continue
        for pkg in reversed(package_ancestors(data.packages, owner)):
            if pkg.fill or pkg.stroke:
                groups.setdefault((pkg.fill, pkg.stroke), []).append(node.id)
                break
    lines = []
    for index, ((fill, stroke), ids) in enumerate(groups.items()):
        parts = [f"fill:{fill}"] if fill else []
        parts += [f"stroke:{stroke}"] if stroke else []
        lines.append(f"    classDef pkg{index} {','.join(parts)}")
        lines.append(f'    cssClass "{",".join(ids)}" pkg{index}')
    return lines


def view_to_mermaid_class(view: dict[str, Any]) -> str:
    """`classDiagram` desde una vista de clase (exporte de texto; ver el docstring del modulo).

    Misma salida que `render_mermaid_class` sobre la IR salvo la direccion, que sale del
    layout de la vista (declarado en `view_class`).
    """
    from specir.visual.renderers.view_class import class_from_view, package_ancestors

    data = class_from_view(view)
    lines = ["classDiagram", f"    direction {data.direction}"]
    by_package: dict[str | None, list] = {}
    for node in data.classes:
        by_package.setdefault(_class_owner(data.packages, node.id), []).append(node)
    for node in by_package.get(None, []):
        lines.extend(_mermaid_class_lines(node, "    "))
    for package in data.packages:
        if package.id not in by_package:
            continue
        name = ".".join(_ns_name(p.label) for p in package_ancestors(data.packages, package.id))
        lines.append(f"    namespace {name} {{")
        for node in by_package[package.id]:
            lines.extend(_mermaid_class_lines(node, "        "))
        lines.append("    }")
    lines.extend(_mermaid_class_relations(data))
    lines.extend(_mermaid_class_package_styles(data))
    return "\n".join(lines)


def _view_act_node_lines(step, indent: str) -> list[str]:
    if step.kind in ("start", "end"):
        out = [f'{indent}{step.id}(["{_esc(step.label)}"])']
    elif step.kind in ("decision", "merge"):
        out = [f'{indent}{step.id}{{"{_esc(step.label) or " "}"}}']
    else:
        out = [f'{indent}{step.id}["{_esc(step.label)}"]']
    if step.notes:
        out.append(f'{indent}{step.id}__note["{_esc(step.notes)}"]:::note')
    return out


def _view_act_dest(by_id: dict, data, target: str) -> str:
    return target if target in by_id else ("__end" if target == data.end else target)


def _view_act_edge_lines(data, by_id: dict, end_step, own_end: bool) -> list[str]:
    lines = []
    for step in data.steps:
        if step.kind == "decision":
            for branch, target in step.branches.items():
                lines.append(f'    {step.id} -->|"{_esc(branch)}"| {_view_act_dest(by_id, data, target)}')
        elif step.next:
            lines.append(f"    {step.id} --> {_view_act_dest(by_id, data, step.next)}")
    if end_step is not None and not own_end:
        lines.append(f"    {end_step.id} --> __end")
    for step in data.steps:
        if step.notes:
            lines.append(f"    {step.id} -.- {step.id}__note")
    if any(step.notes for step in data.steps):
        lines.append("    classDef note fill:#fff8c5,stroke:#9a6700,color:#1f2328")
    return lines


def view_to_mermaid_activity(view: dict[str, Any]) -> str:
    """Flowchart de actividad desde la vista (exporte de texto; ver el docstring del modulo).

    Misma salida que el `_activity` de la IR: carriles como subgraphs por `partition`,
    notas como nodos, ramas con su rotulo y `__start`/`__end` sinteticos salvo paso
    propio `kind: start`/`kind: end`.
    """
    from specir.visual.renderers.view_activity import activity_from_view

    data = activity_from_view(view)
    by_id = {s.id: s for s in data.steps}
    start_step = by_id.get(data.start) if data.start else None
    end_step = by_id.get(data.end) if data.end else None
    own_start = start_step is not None and start_step.kind == "start"
    own_end = end_step is not None and end_step.kind == "end"
    lines = [*FLOWCHART_CONFIG.split("\n"), "flowchart TD"]
    lines.extend(_view_activity_node_lines(data, own_start, own_end))
    lines.extend(_view_act_edge_lines(data, by_id, end_step, own_end))
    return "\n".join(lines)


def _view_activity_node_lines(data, own_start: bool, own_end: bool) -> list[str]:
    lines: list[str] = []
    if data.start and not own_start:
        lines.append("    __start([Start])")
    lanes: dict[str, list] = {}
    for step in data.steps:
        if step.partition:
            lanes.setdefault(step.partition, []).append(step)
    for step in data.steps:
        if not step.partition:
            lines.extend(_view_act_node_lines(step, "    "))
    for index, (lane, steps) in enumerate(lanes.items()):
        lines.append(f'    subgraph __lane{index} ["{_esc(lane)}"]')
        for step in steps:
            lines.extend(_view_act_node_lines(step, "        "))
        lines.append("    end")
    if data.end and not own_end:
        lines.append("    __end([End])")
    if data.start and not own_start:
        lines.append(f"    __start --> {data.start}")
    return lines


__all__ = ["view_to_mermaid", "view_to_mermaid_activity", "view_to_mermaid_class"]
