"""Projections of the graph to a component spec (IR11).

A diagram of what already exists in the graph is a projection, not a second copy of its entities.
Everything that reads the store is SLDB's public API:

- a projection `ViewDoc` (nodes and relations, no sections) is evaluated by
  `sldb.api.evaluate_projection_view`;
- a composed `ViewDoc` (with sections) is run by `sldb.api.run_view`; its section declarations
  (which relation each row key follows) come from `sldb.api.list_projection_views`.

What specIR adds is only the transformation of those results into a component spec:

- component: the evaluated graph goes through `sldb.api.component_spec_from_graph`
  (D2, the same generator as `sldb notations from-graph`). Node ids are D2's safe
  ids (`document_<Model>_<name>`), labels are the documents' titles and kinds their models.

Nothing here writes to the store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import sldb.api as api
from sldb.api import AddressError, doc_node_id, evaluate_projection_view, format_address, list_projection_views, normalize_address
from sldb.api import GraphFilter, SpecHeader, component_spec_from_graph, projection_node_id

from specir.visual.exceptions import CompileError

Graph = dict[str, Any]


def _store(store: Path | str) -> Path:
    return Path(store)


def _view_payload(store: Path, ref: str) -> dict[str, Any]:
    """The payload of the ViewDoc `ref` (its address in any spelling, or `<name>`)."""
    name = _view_name(ref)
    for view in list_projection_views(store):
        if _view_name(view["ref"]) == name:
            return dict(view["payload"] or {})
    raise CompileError(f"{_view_address(name)} is not in the store {store}")


def _view_name(ref: str) -> str:
    """The name of the ViewDoc `ref` names, in any spelling of its address or bare."""
    try:
        return normalize_address(ref).document or ref
    except AddressError:
        return ref


def _node_id(text: str) -> str:
    """The canonical address of a node a view row names, in any spelling; what is no address stays as written."""
    try:
        return format_address(normalize_address(text))
    except AddressError:
        return text


def _view_address(name: str) -> str:
    return doc_node_id(f"ViewDoc:{name}")


def _composed_graph(store: Path, name: str, sections: list[dict[str, Any]], params: dict[str, str] | None) -> Graph:
    """Nodes and edges of a composed view, from `run_view` and the edges its sections declare."""
    result = api.run_view(store, name, params)
    nodes: dict[str, dict[str, Any]] = {}
    edges: set[tuple[str, str, str]] = set()
    for section in sections:
        rows = _rows(result["sections"].get(section["key"], {}))
        _section_nodes(rows, nodes)
        _section_edges(section, rows, edges)
    kept = sorted((s, t, r) for s, t, r in edges if s in nodes and t in nodes)
    return {"title": result["view"], "nodes": nodes, "edges": kept}


def _section_nodes(rows, nodes) -> None:
    for row in rows:
        nodes[projection_node_id(row["model"], row["name"])] = {
            "model": row["model"], "name": row["name"], "title": (row.get("fields") or {}).get("title") or row["name"],
        }


def _section_edges(section, rows, edges) -> None:
    for declared in section.get("edges") or []:
        key = declared.get("as") or f"{declared['direction']}:{declared['relation']}"
        for row in rows:
            here = projection_node_id(row["model"], row["name"])
            for other in row.get(key) or []:
                there = _node_id(other)
                pair = (here, there) if declared["direction"] == "out" else (there, here)
                edges.add((*pair, declared["relation"]))


def _rows(section: dict[str, Any]) -> list[dict[str, Any]]:
    if "groups" in section:
        return [row for group in section["groups"] for row in group["rows"]]
    return list(section.get("rows") or [])


def view_graph(store: Path | str, ref: str, params: dict[str, str] | None = None) -> Graph:
    """`{title, nodes: {node id: {model, name, title}}, edges: [(source, target, relation)]}` of the
    ViewDoc `ref`, evaluated by SLDB: `run_view` when it has sections, else
    `evaluate_projection_view`. Node ids are SLDB's document node ids (the canonical address `st/<Model>/<name>`)."""
    store = _store(store)
    payload = _view_payload(store, ref)
    if payload.get("sections"):
        graph = _composed_graph(store, payload.get("name") or _view_name(ref), payload["sections"], params)
    else:
        result = evaluate_projection_view(store, _view_address(_view_name(ref)))
        graph = {
            "nodes": {n["id"]: {"model": n["model"], "name": n["name"], "title": n["title"], "payload": n.get("payload") or {}} for n in result["nodes"]},
            "edges": sorted((e["source"], e["target"], e["relation_type"]) for e in result["edges"]),
        }
    graph["title"] = payload.get("title") or payload.get("name") or ref
    return graph


def component_spec_of(graph: Graph, spec_id: str) -> dict[str, Any]:
    """The component spec of an evaluated view, by D2's `component_spec_from_graph`."""
    nodes = dict.fromkeys(graph["nodes"], "document")
    attrs = {nid: {"label": node["title"], "kind": node["model"]} for nid, node in graph["nodes"].items()}
    relations = sorted({r for _, _, r in graph["edges"]})
    return component_spec_from_graph(
        nodes, graph["edges"],
        graph_filter=GraphFilter(relations=relations, exclude_relations=() if not relations else None),
        header=SpecHeader(spec_id=spec_id, title=graph["title"], source=_view_address(spec_id)), attrs=attrs,
    )


__all__ = ["component_spec_of", "view_graph"]
