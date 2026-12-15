"""Renderer BPMN: orquesta grafo, layout y XML (semantico + DI)."""
from __future__ import annotations

import xml.etree.ElementTree as ET

from typing import Any

from specir.visual.exceptions import RenderError
from specir.visual.renderers.bpmn.di import add_diagrams
from specir.visual.renderers.bpmn.graph import _make_uid, _short, _step_node, assign_lanes, build_graph
from specir.visual.renderers.bpmn.groups import _GroupedBuilder
from specir.visual.renderers.bpmn.layout import _layout as layout
from specir.visual.renderers.bpmn.model import _Diagram
from specir.visual.renderers.bpmn.semantic import build_definitions


class BpmnRenderer:
    """Renders a resolved `activity` view as BPMN 2.0 XML with diagram interchange (DI).

    La vista resuelta de sldb (`dict` de `resolve_view`, `diagram_type` `activity`) se
    traduce a la estructura de pasos/grupos (`view_activity`) y de ahi sigue el layout;
    los grupos llegan como nodos con `tone`/`detail` y la contencion se reconstruye desde
    `data.group` (declarado en `view_activity`)."""

    # aliases privados historicos (tests y codigo previo los usaba via la clase)
    _make_uid = staticmethod(_make_uid)
    _step_node = staticmethod(_step_node)
    _short = staticmethod(_short)
    _assign_lanes = staticmethod(assign_lanes)

    def render(self, ir) -> str:
        if not isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            raise RenderError(f"BpmnRenderer cannot render {type(ir).__name__}")
        if (ir.get("diagram_type") or "") != "activity":
            raise RenderError(f"BpmnRenderer cannot render a {(ir.get('diagram_type') or type(ir).__name__)!r} view")
        from specir.visual.renderers.view_activity import activity_from_view

        ir = activity_from_view(ir)
        diagram = self._build(ir)
        diagram.lane_geoms, diagram.pool = layout(diagram.nodes, diagram.edges, diagram.lanes, pool=True)
        for plane in diagram.planes:
            suffix = plane.bpmn_element[len("SubProcess_"):] if plane.bpmn_element.startswith("SubProcess_") else "sub"
            plane.lane_geoms, _ = layout(plane.nodes, plane.edges, plane.lanes, lane_prefix=f"Lane_{suffix}")
        return self._xml(ir, diagram)

    def _build(self, ir: Any) -> _Diagram:
        if not ir.groups:
            nodes, edges, lanes = build_graph(ir)
            return _Diagram(nodes, edges, lanes=lanes)
        return _GroupedBuilder(ir).build()

    def _xml(self, ir: Any, diagram: _Diagram) -> str:
        defs = build_definitions(ir, diagram)
        add_diagrams(defs, diagram)
        ET.indent(defs, space="  ")
        body = ET.tostring(defs, encoding="unicode")
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + body + "\n"
