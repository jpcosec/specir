"""XML semantico BPMN: definiciones, proceso, nodos, flujos y anotaciones."""
from __future__ import annotations

import xml.etree.ElementTree as ET

from specir.visual.ir import ActivityIR
from specir.visual.renderers.bpmn.constants import _q
from specir.visual.renderers.bpmn.model import _Diagram, _Edge, _LaneGeom, _Node

_TAGS = {
    "start": "startEvent", "end": "endEvent", "task": "task", "event": "intermediateCatchEvent",
    "gateway": "exclusiveGateway", "subprocess": "subProcess",
}


def annotation_ids(n: _Node) -> tuple[str, str]:
    # from the node id (uid-made unique), not the raw step id: TextAnnotation_<step>
    base = n.id.split("_", 1)[1] if "_" in n.id else n.id
    return f"TextAnnotation_{base}", f"Association_{base}"


def _indexes(nodes: dict[str, _Node], edges: list[_Edge]):
    incoming: dict[str, list[str]] = {n: [] for n in nodes}
    outgoing: dict[str, list[str]] = {n: [] for n in nodes}
    for e in edges:
        outgoing[e.src].append(e.id)
        incoming[e.tgt].append(e.id)
    return incoming, outgoing


def emit_lane_set(parent: ET.Element, geoms: list[_LaneGeom]) -> None:
    if not geoms:
        return
    lane_set = ET.SubElement(parent, _q("bpmn", "laneSet"), {"id": f"{geoms[0].id.rsplit('_', 1)[0]}Set"})
    for geom in geoms:
        lane_el = ET.SubElement(lane_set, _q("bpmn", "lane"), {"id": geom.id, "name": geom.name})
        for nid in geom.nodes:
            ET.SubElement(lane_el, _q("bpmn", "flowNodeRef")).text = nid


def emit_annotations(parent: ET.Element, nodes: dict[str, _Node]) -> None:
    for n in nodes.values():
        if not n.note:
            continue
        ann_id, assoc_id = annotation_ids(n)
        ann = ET.SubElement(parent, _q("bpmn", "textAnnotation"), {"id": ann_id})
        ET.SubElement(ann, _q("bpmn", "text")).text = n.note
        ET.SubElement(parent, _q("bpmn", "association"),
                      {"id": assoc_id, "sourceRef": n.id, "targetRef": ann_id})


def emit_flows(parent: ET.Element, edges: list[_Edge]) -> None:
    for e in edges:
        attrs = {"id": e.id, "sourceRef": e.src, "targetRef": e.tgt}
        if e.name:
            attrs["name"] = e.name
        ET.SubElement(parent, _q("bpmn", "sequenceFlow"), attrs)


def _emit_element_head(parent: ET.Element, n: _Node, incoming, outgoing) -> ET.Element:
    attrs = {"id": n.id}
    if n.name:
        attrs["name"] = n.name
    el = ET.SubElement(parent, _q("bpmn", n.tag or _TAGS[n.kind]), attrs)
    if n.event_def:
        ET.SubElement(el, _q("bpmn", n.event_def))
    if n.doc:
        ET.SubElement(el, _q("bpmn", "documentation")).text = n.doc
    if n.detail:
        ET.SubElement(el, _q("bpmn", "documentation")).text = n.detail
    for f in incoming[n.id]:
        ET.SubElement(el, _q("bpmn", "incoming")).text = f
    for f in outgoing[n.id]:
        ET.SubElement(el, _q("bpmn", "outgoing")).text = f
    return el


def emit_element(parent: ET.Element, n: _Node, incoming, outgoing, planes_by_element) -> None:
    el = _emit_element_head(parent, n, incoming, outgoing)
    if n.kind != "subprocess":
        return
    plane = planes_by_element[n.id]
    emit_lane_set(el, plane.lane_geoms)
    inner_in, inner_out = _indexes(plane.nodes, plane.edges)
    for child in plane.nodes.values():
        emit_element(el, child, inner_in, inner_out, planes_by_element)
    emit_flows(el, plane.edges)
    emit_annotations(el, plane.nodes)


def build_definitions(ir: ActivityIR, diagram: _Diagram) -> ET.Element:
    from specir.visual.renderers.bpmn.constants import NAMESPACES

    for prefix, uri in NAMESPACES.items():
        ET.register_namespace(prefix, uri)
    defs = ET.Element(_q("bpmn", "definitions"), {
        "id": "Definitions_1", "targetNamespace": "http://specir/bpmn", "exporter": "specir",
    })
    laned_top = bool(diagram.lanes)
    if laned_top:
        collab = ET.SubElement(defs, _q("bpmn", "collaboration"), {"id": "Collaboration_1"})
        participant = {"id": "Participant_1", "processRef": "Process_1"}
        if ir.title:
            participant["name"] = ir.title
        ET.SubElement(collab, _q("bpmn", "participant"), participant)
    proc = ET.SubElement(defs, _q("bpmn", "process"),
                         {"id": "Process_1", "name": ir.title, "isExecutable": "false"})
    planes_by_element = {plane.bpmn_element: plane for plane in diagram.planes}
    emit_lane_set(proc, diagram.lane_geoms)
    top_in, top_out = _indexes(diagram.nodes, diagram.edges)
    for n in diagram.nodes.values():
        emit_element(proc, n, top_in, top_out, planes_by_element)
    emit_flows(proc, diagram.edges)
    emit_annotations(proc, diagram.nodes)
    return defs
