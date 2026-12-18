"""The dictionary of interface controls, projected from a store (plan node T8).

`build_dictionary(store)` reads the store with `sldb.api` and answers, grouped by view
(the `InterfaceScreenDoc` each control `belongs_to`), every `InterfaceControlDoc` with
its locator (`test_id`, `accessible_name`, `role`: see `specir.extract.control_locator`),
the `InterfaceActionDoc` it `triggers` and the `ApiOperationDoc` each action `invokes`.
A control with no screen is listed under no view (`id: None`), never dropped. The answer
is JSON-shaped plain data, ordered deterministically (views, controls, actions and
operations by export id); `render_dictionary` formats it as md or json. Nothing is
written: the command `specir ux dictionary` and a future MCP tool are two callers of
this one projection.

The `view` filter names a screen by address (`st/InterfaceScreenDoc/posts-screen`, or the old `InterfaceScreenDoc:posts-screen`), bare
name (`posts-screen`), title, route (`/posts`) or component (`PostsPage`); a view that
matches no screen is a `ValueError` naming the available ones.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.api import AddressError, doc_node_id, format_address, normalize_address
import sldb.api as api

from specir.extract.control_locator import describe_locator
from specir.install import package_pythonpath
from specir.ux.graph import canonical

#: The document models the projection reads, besides the relations between them.
_MODELS = ("InterfaceControlDoc", "InterfaceScreenDoc", "InterfaceActionDoc", "ApiOperationDoc")
_SCREEN = "InterfaceScreenDoc"


def _document_end(text: str) -> str:
    """`text` as the canonical address when it names a document in any spelling; a name, title or route stays as written."""
    try:
        address = normalize_address(text)
    except AddressError:
        return text
    return format_address(address) if address.kind == "document" else text


def _export_id(document: Any) -> str:
    return doc_node_id(f"{document.model_name}:{document.name}")


def _screen_matches(screen: dict[str, Any], wanted: str) -> bool:
    """Whether `wanted` names this screen by export id, bare name, title, route or component."""
    candidates = {
        screen["id"],
        normalize_address(screen["id"]).document,
        screen["title"],
        screen["route"],
        screen["component"],
    }
    return wanted in candidates


def _entry(documents: dict[str, Any], export_id: str, fields: tuple[str, ...]) -> dict[str, Any]:
    """`{id, <fields>}` of a related document; a dangling edge keeps the id with null fields."""
    payload = (documents.get(export_id) or {}).payload if export_id in documents else {}
    return {"id": export_id, **{field: payload.get(field) for field in fields}}


class _Graph:
    """The control documents of a store and the relations between them, by export id."""

    def __init__(self, docs: list[Any]) -> None:
        self.by_id = {_export_id(d): d for d in docs if d.model_name in _MODELS}
        self.relations = [
            d.payload for d in docs
            if d.model_name == "RelationDoc" and d.payload.get("relation_type") in ("belongs_to", "triggers", "invokes")
        ]

    def targets(self, source: str, relation: str) -> list[str]:
        return sorted({canonical(p["target_id"]) for p in self.relations if canonical(p.get("source_id") or "") == source and p.get("relation_type") == relation})

    def action(self, action_id: str) -> dict[str, Any]:
        action = _entry(self.by_id, action_id, ("title", "event"))
        action["invokes"] = [_entry(self.by_id, op_id, ("title", "method", "route")) for op_id in self.targets(action_id, "invokes")]
        return action

    def control(self, export_id: str) -> dict[str, Any]:
        payload = self.by_id[export_id].payload
        return {
            "id": export_id,
            "title": payload.get("title"),
            "kind": payload.get("kind"),
            "component": payload.get("component"),
            "locator": {
                "test_id": payload.get("test_id"),
                "accessible_name": payload.get("accessible_name"),
                "role": payload.get("role"),
                "description": describe_locator(payload),
            },
            "origen": payload.get("origen"),
            "verificacion": payload.get("verificacion"),
            "actions": [self.action(a) for a in self.targets(export_id, "triggers")],
        }

    def screens(self) -> dict[str, dict[str, Any]]:
        return {
            export_id: {
                "id": export_id,
                "title": document.payload.get("title"),
                "route": document.payload.get("route"),
                "component": document.payload.get("component"),
                "controls": [],
            }
            for export_id, document in sorted(self.by_id.items())
            if document.model_name == _SCREEN
        }


def _select_views(screens: dict[str, dict[str, Any]], viewless: dict[str, Any], view: str | None) -> list[dict[str, Any]]:
    if view is None:
        views = [s for s in screens.values() if s["controls"]]
        return views + [viewless] if viewless["controls"] else views
    wanted = view.strip()
    wanted = _document_end(wanted)
    matched = [s for s in screens.values() if _screen_matches(s, wanted)]
    if not matched:
        available = ", ".join(sorted(screens)) or "(none)"
        raise ValueError(f"view {view!r} not found; available views: {available}")
    return matched


def build_dictionary(store: str | Path, view: str | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """The controls of `store` grouped by view, each with locator, actions and invokes.

    `{views: [{id, title, route, component, controls: [{id, title, kind, component,
    locator, origen, verificacion, actions: [{id, title, event, invokes: [{id, title,
    method, route}]}]}]}]}`, ordered by export id (the viewless group, `id: None`, last).
    With `view`, only the screen(s) it names; an unmatched `view` raises `ValueError`."""
    graph = _Graph(api.load_runtime_documents(Path(store), pythonpath or package_pythonpath()))
    screens = graph.screens()
    viewless: dict[str, Any] = {"id": None, "title": "(sin vista)", "route": None, "component": None, "controls": []}
    for export_id in sorted(e for e, d in graph.by_id.items() if d.model_name == "InterfaceControlDoc"):
        belongs = [s for s in graph.targets(export_id, "belongs_to") if s in screens]
        (screens[belongs[0]] if belongs else viewless)["controls"].append(graph.control(export_id))
    views = _select_views(screens, viewless, view)
    views.sort(key=lambda s: (s["id"] is None, s["id"] or ""))
    return {"views": views}


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _md_heading(view: dict[str, Any]) -> str:
    heading = view["title"] or view["id"] or "(sin vista)"
    if view["id"] is None:
        return f"## {heading}"
    if view["route"]:
        return f"## {_cell(heading)} — `{_cell(view['route'])}`"
    return f"## {_cell(heading)}"


def _md_action(action: dict[str, Any]) -> str:
    return f"`{action['id']}` ({action['event']})" if action["event"] else f"`{action['id']}`"


def _md_invoke(op: dict[str, Any]) -> str:
    label = " ".join(part for part in (op["method"], op["route"]) if part)
    return f"`{op['id']}` ({label})" if label else f"`{op['id']}`"


def _md_row(control: dict[str, Any]) -> str:
    actions = "; ".join(_md_action(a) for a in control["actions"]) or "—"
    invokes = "; ".join(_md_invoke(op) for a in control["actions"] for op in a["invokes"]) or "—"
    return (
        f"| `{control['id']}` ({_cell(control['title'])}) | {_cell(control['kind'] or '—')} | "
        f"{_cell(control['locator']['description'])} | {actions} | {invokes} |"
    )


def _render_md(data: dict[str, Any]) -> str:
    lines = ["# Diccionario de controles por vista", ""]
    for view in data["views"]:
        lines += [_md_heading(view), "", "| Control | Tipo | Localizador | Acción | Invoca |", "| --- | --- | --- | --- | --- |"]
        lines += [_md_row(control) for control in view["controls"]]
        lines.append("")
    return "\n".join(lines)


def render_dictionary(data: dict[str, Any], format: str = "md") -> str:
    """`data` (from `build_dictionary`) as markdown (`md`, the default) or JSON (`json`)."""
    if format == "json":
        return json.dumps(data, indent=2, ensure_ascii=False)
    if format == "md":
        return _render_md(data)
    raise ValueError(f"unknown format {format!r}: use 'md' or 'json'")
