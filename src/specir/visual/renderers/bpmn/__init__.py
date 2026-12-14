"""Renderer BPMN 2.0 partido por responsabilidad (constantes, texto, modelo, grafo,
grupos/carriles, layout, ruteo, XML semantico y DI). Los nombres historicos de
`specir.visual.renderers.bpmn` se reexportan aqui para no romper los imports."""
# ruff: noqa: F401  (fachada: cada import es un reexport historico)
from __future__ import annotations

from specir.visual.renderers.bpmn.constants import *  # noqa: F401,F403
from specir.visual.renderers.bpmn.constants import BPMN_NS, NAMESPACES, _q
from specir.visual.renderers.bpmn.di import _bounds, _compress, _tone_colors, provenance_comment, with_xml_provenance
from specir.visual.renderers.bpmn.graph import _graph_nodes, _graph_pairs, _make_uid, _short, _step_node, assign_lanes, build_graph
from specir.visual.renderers.bpmn.groups import _GroupedBuilder
from specir.visual.renderers.bpmn.layout import _layout, _layout_columns, _layout_dfs_order, _layout_dummies, _layout_entry_dy, _layout_lane_bands, _layout_layers, _layout_out_in, _layout_place_laned_centers, _layout_place_unlaned, _layout_ranks, _layout_sweep, _layout_straight_flows, _slot_gap, _slot_head, _slot_offsets
from specir.visual.renderers.bpmn.model import _Diagram, _Edge, _LaneBandsParams, _LaneGeom, _LanedCentersParams, _LayersParams, _Node, _Plane, _RouteParams
from specir.visual.renderers.bpmn.renderer import BpmnRenderer
from specir.visual.renderers.bpmn.route import _route, _route_back, _route_forward, _route_lane_x, _station_y
from specir.visual.renderers.bpmn.text import _char_w, _label_block, _ncname, _note_box, _sub_box, _task_box, _text_w, _wrap
from specir.visual.renderers.bpmn_palette import END_TONE, GATEWAY_TONE, START_TONE, TONE_PALETTE

__all__ = ["BpmnRenderer", "with_xml_provenance", "NAMESPACES", "BPMN_NS"]
