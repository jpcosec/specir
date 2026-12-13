"""Vega desde una vista resuelta de matriz (`component_view_matrix`).

El exporte de la matriz no es un grafo: es una tabla de etapas por componentes. La vista
de sldb (02adbe749) trae las etapas como nodos (`collection="stages"`, con su `view`,
`view_label` y `order`) y los componentes como filas (`collection="components"`, con
`depth` y `spans` por vista), asi que aqui solo se traduce a los `data`/`marks` de Vega;
misma salida que `VegaRenderer` sobre la IR.

Conversiones de la vista a la tabla: el `order` de cada etapa es 1-based y el span trae
`start_order`/`end_order` inclusivos, mientras Vega trabaja con indices 0-based y fin
exclusivo (`start = start_order - 1`, `end = end_order`); el `depth` de la vista es
1-based (la raiz es 1) y en la tabla es 0-based. El id de cada etapa se lee de los links
`occupies` (`data.stage`); si una etapa no ocupa ningun componente, se deriva del
elemento quitando el prefijo `<view>__`.
"""

from __future__ import annotations

from typing import Any

from specir.visual.renderers.vega import _KIND_COLORS, _DEFAULT_COLOR, _marks

# los marks son los mismos que el renderer de IR (`vega._marks`); aqui solo cambian los datos.


def _element(node: dict[str, Any]) -> str:
    return node.get("element") or str(node.get("doc", "")).split(":", 1)[-1].rsplit(".", 1)[-1]


def _stage_ids(view: dict, by_doc: dict) -> dict[str, str]:
    stage_id: dict[str, str] = {}
    for link in view.get("links") or []:
        if link.get("relation") == "occupies":
            target = by_doc.get(link.get("target", ""))
            stage = (link.get("data") or {}).get("stage")
            if target is not None and stage:
                stage_id[_element(target)] = str(stage)
    return stage_id


def _stages(nodes: list, stage_id: dict) -> list:
    stages = []
    stage_nodes = [n for n in nodes if n.get("collection") == "stages"]
    for index, node in enumerate(stage_nodes):
        element = _element(node)
        data = node.get("data") or {}
        sid = stage_id.get(element)
        if sid is None:
            sid = element.split("__", 1)[-1] if "__" in element else element
        stages.append({
            "id": sid, "index": index,
            "label": node.get("label") or node.get("title") or sid,
            "view": data.get("view_label"),
        })
    return stages


def _rows_spans(nodes: list):
    rows = []
    spans = []
    for node in nodes:
        if node.get("collection") != "components":
            continue
        element = _element(node)
        data = node.get("data") or {}
        row = len(rows)
        depth = int(data.get("depth") or 1) - 1
        rows.append({
            "id": element, "label": node.get("label") or node.get("title") or element,
            "row": row, "depth": depth,
        })
        for span in data.get("spans") or []:
            spans.append({
                "component": element, "row": row,
                "start": int(span.get("start_order") or 1) - 1,
                "end": int(span.get("end_order") or span.get("start_order") or 1),
                "kind": node.get("kind") or "", "depth": depth,
            })
    return rows, spans


def view_to_vega(view: dict[str, Any]) -> dict:
    """El spec Vega de una vista `component_view_matrix` resuelta por sldb."""
    nodes = list(view.get("nodes") or [])
    by_doc = {n["doc"]: n for n in nodes if n.get("doc")}
    stages = _stages(nodes, _stage_ids(view, by_doc))
    rows, spans = _rows_spans(nodes)
    kinds = list(dict.fromkeys(s["kind"] for s in spans))
    n = len(rows)
    return {
        "$schema": "https://vega.github.io/schema/vega/v5.json",
        "description": view.get("title") or "",
        "width": 220 + len(stages) * 140 + 20,
        "height": max(120, 70 + n * 34 + 20),
        "padding": 5,
        "signals": [
            {"name": "left",       "value": 220},
            {"name": "top",        "value": 70},
            {"name": "cellWidth",  "value": 140},
            {"name": "rowHeight",  "value": 34},
            {"name": "barPadding", "value": 6},
        ],
        "data": [
            {"name": "stages",         "values": stages},
            {"name": "views", "source": "stages", "transform": [
                {"type": "aggregate", "groupby": ["view"], "fields": ["index", "index"], "ops": ["min", "max"], "as": ["minIdx", "maxIdx"]},
            ]},
            {"name": "viewBoundaries", "source": "views", "transform": [
                {"type": "formula", "expr": "[datum.minIdx, datum.maxIdx + 1]", "as": "indices"},
                {"type": "flatten", "fields": ["indices"]},
                {"type": "aggregate", "groupby": ["indices"]},
            ]},
            {"name": "stageBoundaries", "values": [{"index": i} for i in range(len(stages) + 1)]},
            {"name": "rows",           "values": rows},
            {"name": "spans",          "values": spans},
        ],
        "scales": [{"name": "kindColor", "type": "ordinal", "domain": kinds,
                    "range": [_KIND_COLORS.get(k, _DEFAULT_COLOR) for k in kinds]}],
        "marks": _marks(n),
    }


__all__ = ["view_to_vega"]
