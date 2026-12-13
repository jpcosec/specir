"""Diagram Interchange BPMN: planos, formas, aristas y rotulos sobre el XML semantico."""
from __future__ import annotations

import xml.etree.ElementTree as ET

from specir.visual.renderers.bpmn.constants import _q
from specir.visual.renderers.bpmn.model import _Diagram, _Edge, _LaneGeom, _Node
from specir.visual.renderers.bpmn.route import _compress  # noqa: F401  (reexportado)
from specir.visual.renderers.bpmn.semantic import annotation_ids
from specir.visual.renderers.bpmn_palette import END_TONE, GATEWAY_TONE, START_TONE, TONE_PALETTE


def _tone_colors(node: _Node) -> tuple[str | None, str | None]:
    """The BPMN in Color (background, border) of a node; plain tasks without tone stay default."""
    if node.kind == "start":
        return START_TONE
    if node.kind == "end":
        return END_TONE
    if node.kind == "gateway":
        return TONE_PALETTE.get(node.tone or "", GATEWAY_TONE)
    if node.kind in ("task", "subprocess") and node.tone in TONE_PALETTE:
        return TONE_PALETTE[node.tone]
    return None, None


def _bounds(parent: ET.Element, x: int, y: int, w: int, h: int) -> None:
    ET.SubElement(parent, _q("dc", "Bounds"),
                  {"x": str(int(x)), "y": str(int(y)), "width": str(int(w)), "height": str(int(h))})




def _emit_frame_shapes(plane_el, geoms, pool_rect) -> None:
    if pool_rect is not None:
        shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"),
                              {"id": "Participant_1_di", "bpmnElement": "Participant_1", "isHorizontal": "true"})
        _bounds(shape, *pool_rect)
    for geom in geoms or []:
        shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"),
                              {"id": f"{geom.id}_di", "bpmnElement": geom.id, "isHorizontal": "true"})
        _bounds(shape, geom.x, geom.y, geom.w, geom.h)


def _emit_node_shape(plane_el, n: _Node) -> None:
    attrs = {"id": f"{n.id}_di", "bpmnElement": n.id}
    if n.kind == "gateway":
        attrs["isMarkerVisible"] = "true"
    if n.kind == "subprocess":
        attrs["isExpanded"] = "false"
    colors = _tone_colors(n)
    if colors[0]:
        attrs[_q("color", "background-color")] = colors[0]
    if colors[1]:
        attrs[_q("color", "border-color")] = colors[1]
    shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"), attrs)
    _bounds(shape, n.x, n.y, n.w, n.h)
    box = n.label_box()
    if box:
        label = ET.SubElement(shape, _q("bpmndi", "BPMNLabel"))
        _bounds(label, *box)


def _emit_edge_shape(plane_el, e: _Edge, gateway_border) -> None:
    attrs = {"id": f"{e.id}_di", "bpmnElement": e.id}
    border = gateway_border.get(e.src)
    if border:
        attrs[_q("color", "border-color")] = border
    edge = ET.SubElement(plane_el, _q("bpmndi", "BPMNEdge"), attrs)
    for x, y in e.points:
        ET.SubElement(edge, _q("di", "waypoint"), {"x": str(x), "y": str(y)})
    if e.label:
        label = ET.SubElement(edge, _q("bpmndi", "BPMNLabel"))
        _bounds(label, *e.label)


def _emit_note_shape(plane_el, n: _Node) -> None:
    box = n.note_box()
    if not box:
        return
    ann_id, assoc_id = annotation_ids(n)
    shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"),
                          {"id": f"{ann_id}_di", "bpmnElement": ann_id})
    _bounds(shape, *box)
    edge = ET.SubElement(plane_el, _q("bpmndi", "BPMNEdge"),
                         {"id": f"{assoc_id}_di", "bpmnElement": assoc_id})
    bx, by, bw, bh = box
    top = n.y - (n.label_h + 6 if (n.label_h and n.kind == "gateway") else 0)
    for x, y in ((n.cx, by + bh), (n.cx, top)):
        ET.SubElement(edge, _q("di", "waypoint"), {"x": str(x), "y": str(y)})


def emit_shapes(plane_el: ET.Element, nodes: dict[str, _Node], edges: list[_Edge],
                geoms: list[_LaneGeom] | None = None,
                pool_rect: tuple[int, int, int, int] | None = None) -> None:
    _emit_frame_shapes(plane_el, geoms, pool_rect)
    gateway_border = {n.id: _tone_colors(n)[1] for n in nodes.values() if n.kind == "gateway"}
    for n in nodes.values():
        _emit_node_shape(plane_el, n)
    for e in edges:
        _emit_edge_shape(plane_el, e, gateway_border)
    for n in nodes.values():
        _emit_note_shape(plane_el, n)


def add_diagrams(defs: ET.Element, diagram: _Diagram) -> None:
    laned_top = bool(diagram.lanes)
    top_diagram = ET.SubElement(defs, _q("bpmndi", "BPMNDiagram"), {"id": "BPMNDiagram_1"})
    top_plane = ET.SubElement(top_diagram, _q("bpmndi", "BPMNPlane"),
                              {"id": "BPMNPlane_1",
                               "bpmnElement": "Collaboration_1" if laned_top else "Process_1"})
    emit_shapes(top_plane, diagram.nodes, diagram.edges, diagram.lane_geoms,
                diagram.pool if laned_top else None)
    for plane in diagram.planes:
        suffix = plane.id[len("BPMNPlane_"):]
        sub_diagram = ET.SubElement(defs, _q("bpmndi", "BPMNDiagram"), {"id": f"BPMNDiagram_{suffix}"})
        sub_plane = ET.SubElement(sub_diagram, _q("bpmndi", "BPMNPlane"),
                                  {"id": plane.id, "bpmnElement": plane.bpmn_element})
        emit_shapes(sub_plane, plane.nodes, plane.edges, plane.lane_geoms)


def provenance_comment(text: str) -> str:
    """`text` as an XML comment (`--` is not allowed inside one)."""
    return "<!-- " + text.replace("--", "- -") + " -->\n"


def with_xml_provenance(xml: str, header: str) -> str:
    """The XML with a provenance comment right after its declaration."""
    decl, sep, rest = xml.partition("\n")
    if not decl.startswith("<?xml"):
        return provenance_comment(header) + xml
    return decl + sep + provenance_comment(header) + rest
