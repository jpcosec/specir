"""SCXML 1.0 desde la vista resuelta de un statechart (o desde `StateIR`, como fallback).

Cada estado es un `<state>`/`<parallel>`/`<history>`/`<final>` del namespace
`http://www.w3.org/2005/07/scxml#`, con su `initial` si es compuesto, `onentry`/`onexit`
y `donedata` en los finales. Las transiciones se colocan dentro de su estado de origen y
llevan los atributos del estandar (`event`, `cond`, `type` solo si es `internal`,
`target`); la `action` de la transicion y las de `onentry`/`onexit` (cadenas opacas en el
spec) salen como `<log expr="..."/>`, el contenido ejecutable que el esquema acepta para
una accion declarada. Una transicion con origen `*` (ANY_STATE de la proyeccion IR) va
directa bajo `<scxml>`. Las transiciones cuyo origen es el pseudostado `history` no se
emiten: en SCXML el unico `<transition>` de un `history` es su transicion por defecto.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from typing import Any

from specir.visual.ir import ANY_STATE
from specir.visual.renderers.state_export_model import StateExport, to_state_export

SCXML_NS = "http://www.w3.org/2005/07/scxml"


def _q(tag: str) -> str:
    return f"{{{SCXML_NS}}}{tag}"


def _log_actions(parent: ET.Element, actions: list[str]) -> None:
    for action in actions:
        log = ET.SubElement(parent, _q("log"))
        log.set("expr", action)


def _donedata(parent: ET.Element, donedata: Any) -> None:
    if donedata is None:
        return
    done = ET.SubElement(parent, _q("donedata"))
    params = donedata.items() if isinstance(donedata, dict) else [("result", donedata)]
    for name, value in params:
        param = ET.SubElement(done, _q("param"))
        param.set("name", str(name))
        param.set("expr", json.dumps(value, ensure_ascii=False, default=str))


def _transition_el(export: StateExport, t) -> ET.Element:
    el = ET.Element(_q("transition"))
    if t.event:
        el.set("event", str(t.event))
    if t.cond:
        el.set("cond", str(t.cond))
    if t.type == "internal":
        el.set("type", "internal")
    el.set("target", export.scxml_id(t.target))
    if t.action:
        _log_actions(el, [str(t.action)])
    return el


def _history_target(export: StateExport, node) -> str | None:
    parent = export.nodes.get(node.parent or "")
    # la transicion por defecto restaura la configuracion inicial del compuesto que contiene al history
    target = parent.initial_child if parent else None
    if target not in export.nodes and parent is not None:
        target = next((c for c in parent.children if export.nodes[c].is_initial), None)
    if target not in export.nodes and parent is not None:
        target = next((c for c in parent.children if export.nodes[c].kind != "history"), None)
    return target


def _history_el(export: StateExport, node, el: ET.Element) -> ET.Element:
    el.set("type", node.history_type if node.history_type in ("shallow", "deep") else "deep")
    default = ET.SubElement(el, _q("transition"))
    target = _history_target(export, node)
    if target in export.nodes:
        default.set("target", export.scxml_id(target))
    return el


def _initial_child(export: StateExport, node) -> str | None:
    initial = node.initial_child
    if initial not in export.nodes:
        initial = next((c for c in node.children if export.nodes[c].is_initial), None) or (
            node.children[0] if node.children else None)
    return initial


def _state_el(export: StateExport, node, by_source: dict) -> ET.Element:
    tag = {"parallel": "parallel", "history": "history", "final": "final"}.get(node.kind, "state")
    el = ET.Element(_q(tag))
    el.set("id", export.scxml_id(node.id))
    if tag == "history":
        return _history_el(export, node, el)
    if tag in ("state",) and node.children and node.kind != "parallel":
        initial = _initial_child(export, node)
        if initial:
            el.set("initial", export.scxml_id(initial))
    if node.onentry:
        _log_actions(ET.SubElement(el, _q("onentry")), node.onentry)
    if node.onexit:
        _log_actions(ET.SubElement(el, _q("onexit")), node.onexit)
    for child_id in node.children:
        el.append(_state_el(export, export.nodes[child_id], by_source))
    for t in by_source.get(node.id, []):
        el.append(_transition_el(export, t))
    if tag == "final":
        _donedata(el, node.donedata)
    return el



def scxml_from_export(export: StateExport) -> str:
    ET.register_namespace("", SCXML_NS)
    root = ET.Element(_q("scxml"))
    root.set("version", "1.0")
    root.set("name", export.title)
    if export.initial in export.nodes:
        root.set("initial", export.scxml_id(export.initial))
    by_source = export.by_source()
    for root_id in export.roots:
        root.append(_state_el(export, export.nodes[root_id], by_source))
    for t in export.transitions:
        if t.source == ANY_STATE or t.source not in export.nodes:
            root.append(_transition_el(export, t))
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


class ScxmlRenderer:
    """`--renderer scxml`: SCXML 1.0 ejecutable de un spec `state` (solo `state`)."""

    def render(self, source) -> str:
        return scxml_from_export(to_state_export(source, "ScxmlRenderer"))


__all__ = ["SCXML_NS", "ScxmlRenderer", "scxml_from_export"]
