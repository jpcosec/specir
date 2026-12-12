"""Mermaid desde una vista resuelta (`notation_view.resolve_view` / `resolve_documents`).

Es la proyeccion estatica de lo mismo que graph_ui dibuja en vivo: la notacion ya eligio glifo,
forma, keyword, rotulo y compartimentos de cada nodo, el estilo ya esta resuelto con su
precedencia (glifo > style.kinds del spec > paleta) y cada link trae su trazo, terminales, rotulo
y color. Aqui solo se traduce a un `flowchart` de mermaid con layout ELK; nada se recalcula.

Cubre las vistas de layout `graph` (component, deployment, activity, clase, reflection) como
`flowchart`, y despacha por `diagram_type` los dos tipos que en mermaid no son un flowchart:
`state` (layout `graph`) como `stateDiagram-v2` y `sequence` (layout `lanes`) como
`sequenceDiagram`. Las demas no-grafo (`grid`/matriz) lanzan `ValueError` y el catalogo usa su
fuente renderizada. `class`, `activity`/`bpmn` y `component_view_matrix` siguen declarados
sobre la IR en `render_to_file` (aunque en el catalogo la vista `graph` de clase/actividad ya
sale como flowchart desde aqui).

Aproximaciones de forma (mermaid no tiene todas las de la notacion): `package` es `notch-rect`
(mermaid no tiene la carpeta con pestana), `note` es `doc`, `node-box`/`artifact`/`class-box` son
rectangulos, `stick-figure` es un estadio. Los iconos (Lucide) son para superficies que los
dibujan; mermaid no los muestra.
"""

from __future__ import annotations

import html
import re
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
    return "<br/>".join(l for l in lines if l) or " "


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
    edges = [l for l in view.get("links") or [] if l.get("draw") != "nest" and l.get("source") in ids and l.get("target") in ids]
    return nodes, ids, by_doc, parent, children, edges


def _is_initial(node: dict[str, Any]) -> bool:
    return bool((node.get("data") or {}).get("initial")) or any(m.get("id") == "initial" for m in node.get("markers") or [])


def _view_sequence(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, _parent, _children, edges = _index(view)
    lines = ["sequenceDiagram"]
    for node in nodes:
        kw = "actor" if node.get("kind") == "actor" or node.get("shape") in ("stick-figure",) else "participant"
        label = node.get("label") or node.get("title") or _node_id(node)
        alias = f" as {_esc_message(label)}" if label != ids[node["doc"]] else ""
        lines.append(f"    {kw} {ids[node['doc']]}{alias}")
    current = None
    for link in edges:
        data = link.get("data") or {}
        group = data.get("group")
        if group != current:
            if current is not None:
                lines.append("    end")
            if group is not None:
                lines.append("    rect rgba(127, 127, 127, 0.1)")
                lines.append(f"    Note over {ids[link['source']]},{ids[link['target']]}: {_esc_message(group)}")
            current = group
        arrow = _SEQ_ARROW.get(str(data.get("kind") or "")) or _SEQ_RELATION_ARROW.get(link.get("relation") or "", "->>")
        text = data.get("message") or link.get("label") or ""
        if link.get("condition"):
            text = f"{text} [{link['condition']}]" if text else f"[{link['condition']}]"
        lines.append(f"    {ids[link['source']]}{arrow}{ids[link['target']]}: {_esc_message(text)}")
    if current is not None:
        lines.append("    end")
    return "\n".join(lines)


def _view_state(view: dict[str, Any]) -> str:
    nodes, ids, by_doc, parent, children, edges = _index(view)
    lines = ["stateDiagram-v2"]

    def emit(doc: str, indent: str) -> None:
        node = by_doc[doc]
        label = _esc_label(node.get("label") or node.get("title") or _node_id(node))
        if doc in children:
            lines.append(f'{indent}state "{label}" as {ids[doc]} {{')
            for child in children[doc]:
                emit(child, indent + "    ")
            for child in children[doc]:
                if _is_initial(by_doc[child]):
                    lines.append(f"{indent}    [*] --> {ids[child]}")
            lines.append(f"{indent}}}")
        else:
            lines.append(f'{indent}state "{label}" as {ids[doc]}')

    for node in nodes:
        if node["doc"] not in parent:
            emit(node["doc"], "    ")
    for node in nodes:
        if node["doc"] not in parent and _is_initial(node):
            lines.append(f"    [*] --> {ids[node['doc']]}")
            break
    for link in edges:
        data = link.get("data") or {}
        text = link.get("label") or data.get("on") or ""
        if data.get("guard") and f"[{data['guard']}]" not in text:
            text = f"{text} [{data['guard']}]"
        if data.get("action") and data["action"] not in text:
            text = f"{text} / {data['action']}".strip(" /")
        suffix = f" : {_esc_message(text)}" if text else ""
        lines.append(f"    {ids[link['source']]} --> {ids[link['target']]}{suffix}")
    return "\n".join(lines)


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
    nest = [l for l in view.get("links") or [] if l.get("draw") == "nest" and l["source"] in ids and l["target"] in ids]
    parent = {}
    for link in nest:
        parent.setdefault(link["target"], link["source"])
    children: dict[str, list[str]] = {}
    for child, owner in parent.items():
        children.setdefault(owner, []).append(child)

    lines = [*FLOWCHART_CONFIG.split("\n"), f"flowchart {_DIRECTIONS.get(str(layout.get('direction') or 'TB'), 'TD')}"]

    def emit(doc: str, indent: str) -> None:
        node = by_doc[doc]
        if doc in children:
            lines.append(f'{indent}subgraph {ids[doc]} ["{_label({**node, "compartments": []})}"]')
            for child in children[doc]:
                emit(child, indent + "    ")
            lines.append(f"{indent}end")
            return
        shape = node.get("shape", "")
        if shape in _BARE:
            lines.append(f"{indent}{ids[doc]}{_BARE[shape]}")
        else:
            lines.append(f"{indent}{ids[doc]}{_SHAPES.get(shape, _SHAPES['box']).format(l=_label(node))}")

    for node in nodes:
        if node["doc"] not in parent:
            emit(node["doc"], "    ")

    # marcas (el pseudoestado inicial de un statechart): un punto que apunta a su elemento
    for node in nodes:
        for index, marker in enumerate(node.get("markers") or []):
            mid = f"{ids[node['doc']]}m{index}"
            lines.append(f"    {mid}{_BARE.get(marker.get('shape', ''), '@{ shape: sm-circ }')}")
            lines.append(f"    {mid} --> {ids[node['doc']]}")

    link_styles: list[str] = []
    edge_index = sum(len(n.get("markers") or []) for n in nodes)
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
    lines.extend(link_styles)

    for node in nodes:
        style = node.get("style") or {}
        parts = [f"{prop}:{style[prop][theme]}" for prop in ("fill", "stroke") if prop in style]
        if parts:
            lines.append(f"    style {ids[node['doc']]} {','.join(parts)},color:{ink}")
    return "\n".join(lines)


__all__ = ["view_to_mermaid"]
