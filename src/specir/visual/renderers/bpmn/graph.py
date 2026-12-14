"""Grafo de actividad sin agrupar y helpers compartidos de nodos."""
from __future__ import annotations

from specir.visual.exceptions import RenderError
from specir.visual.ir import ActivityIR
from specir.visual.renderers.bpmn.constants import (
    EVENT, EVENT_DEFINITIONS, EVENT_LABEL_W, GATEWAY, GATEWAY_KINDS, GATEWAY_LABEL_W, LINE_H, SHORT_LABEL, TASK_TAGS,
)
from specir.visual.renderers.bpmn.model import _Edge, _Node
from specir.visual.renderers.bpmn.text import _label_block, _ncname, _note_box, _task_box, _wrap

def assign_lanes(nodes: dict[str, _Node], edges: list[_Edge],
                  lane_of: dict[str, int | None], forced_none: frozenset[str] = frozenset()) -> bool:
    """Give every node a lane: its own partition, else the lane of the step before it (generated
    events, steps without partition), else the lane of the step after it. Returns False without
    assigning when a node is forced to have no lane (a subProcess spanning several partitions:
    it cannot sit in a single top-level lane, so the top plane gets no laneSet at all)."""
    if forced_none:
        return False
    lane: dict[str, int | None] = {nid: lane_of.get(nid) for nid in nodes}
    changed = True
    while changed:
        changed = False
        for e in edges:
            if lane[e.tgt] is None and lane[e.src] is not None:
                lane[e.tgt] = lane[e.src]
                changed = True
        if changed:
            continue
        for e in edges:
            if lane[e.src] is None and lane[e.tgt] is not None:
                lane[e.src] = lane[e.tgt]
                changed = True
                break
    for nid, node in nodes.items():
        node.lane = lane[nid] if lane[nid] is not None else 0
    return True


def _step_node(uid, step, events: bool = True) -> _Node:
    label = step.label or step.id
    if step.kind in GATEWAY_KINDS:
        node = _Node(uid(f"Gateway_{_ncname(step.id)}"), "gateway", label, step.id,
                     detail=step.detail, tone=step.tone, w=GATEWAY, h=GATEWAY,
                     label_w=GATEWAY_LABEL_W,
                     label_h=_wrap(label, GATEWAY_LABEL_W) * LINE_H)
    elif events and step.kind in ("start", "end"):
        prefix = "StartEvent" if step.kind == "start" else "EndEvent"
        lw, lh = _label_block(label, EVENT_LABEL_W)
        node = _Node(uid(f"{prefix}_{_ncname(step.id)}"), step.kind, label, step.id,
                     detail=step.detail, tone=step.tone, w=EVENT, h=EVENT,
                     label_w=lw, label_h=lh)
    elif events and step.kind in EVENT_DEFINITIONS:
        lw, lh = _label_block(label, EVENT_LABEL_W)
        node = _Node(uid(f"Event_{_ncname(step.id)}"), "event", label, step.id,
                     detail=step.detail, tone=step.tone, w=EVENT, h=EVENT,
                     tag="intermediateCatchEvent", event_def=EVENT_DEFINITIONS[step.kind],
                     label_w=lw, label_h=lh)
    else:
        w, h = _task_box(label)
        node = _Node(uid(f"Task_{_ncname(step.id)}"), "task", label, step.id,
                     detail=step.detail, tone=step.tone, w=w, h=h, tag=TASK_TAGS.get(step.kind, "task"))
    if step.notes:
        node.note = step.notes
        node.note_w, node.note_h = _note_box(step.notes)
    return node


def _short(text: str) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= SHORT_LABEL else text[:SHORT_LABEL - 1].rstrip() + "…"


def _make_uid(used: set[str]):
    def uid(base: str) -> str:
        cand, i = base, 2
        while cand in used:
            cand, i = f"{base}_{i}", i + 1
        used.add(cand)
        return cand

    return uid


def _graph_nodes(ir: ActivityIR, uid, own_start: bool, own_end: bool):
    nodes: dict[str, _Node] = {}
    start = None
    if ir.start and not own_start:
        start = _Node(uid(f"StartEvent_{_ncname(ir.start)}"), "start", w=EVENT, h=EVENT)
        nodes[start.id] = start
    by_step: dict[str, str] = {}
    for step in ir.steps:
        node = _step_node(uid, step)
        nodes[node.id] = node
        by_step[step.id] = node.id
    end = None
    end_id = None
    if own_end:
        end_id = by_step[ir.end]
    elif ir.end:
        end = _Node(uid(f"EndEvent_{_ncname(ir.end)}"), "end", w=EVENT, h=EVENT)
        nodes[end.id] = end
        end_id = end.id
    return nodes, by_step, start, end, end_id


def _graph_pairs(ir: ActivityIR, by_step: dict[str, str], start, end_id) -> list[tuple[str, str, str]]:
    def target(ref: str) -> str:
        if ref in by_step:
            return by_step[ref]
        if ir.end and ref == ir.end:
            return end_id
        raise RenderError(f"Activity reference '{ref}' is neither a step nor the end")

    pairs: list[tuple[str, str, str]] = []
    if ir.start:
        if ir.start not in by_step:
            raise RenderError(f"Start step '{ir.start}' not found")
        if start is not None:
            pairs.append((start.id, by_step[ir.start], ""))
    for step in ir.steps:
        if step.kind == "end":
            continue
        pairs.extend(_step_pairs(step, by_step[step.id], target, end_id))
    return pairs


def _step_pairs(step, src: str, target, end_id) -> list[tuple[str, str, str]]:
    outs = [(label, target(t)) for label, t in step.branches.items()]
    if step.next:
        outs.append(("", target(step.next)))
    if not outs and end_id is not None:  # terminal step: flows to the end event, if there is one
        outs.append(("", end_id))
    return [(src, tgt, label) for label, tgt in outs]


def _own_events(ir: ActivityIR, steps_by_id: dict) -> tuple[bool, bool]:
    # un paso `kind: start`/`kind: end` nombrado por start/end es el propio evento
    # (con su rotulo); si no, se genera el evento inicial/final, como en spec2viz
    own_start = ir.start is not None and steps_by_id.get(ir.start) is not None and steps_by_id[ir.start].kind == "start"
    own_end = ir.end is not None and steps_by_id.get(ir.end) is not None and steps_by_id[ir.end].kind == "end"
    return own_start, own_end


def _flow_edges(uid, pairs, by_step, start, end) -> list[_Edge]:
    key = {}
    if start is not None:
        key[start.id] = "start"
    if end is not None:
        key[end.id] = "end"
    key.update({nid: _ncname(sid) for sid, nid in by_step.items()})
    edges: list[_Edge] = []
    for src, tgt, label in pairs:
        base = f"Flow_{key[src]}__{key[tgt]}"
        edges.append(_Edge(uid(base), src, tgt, label))
    return edges


def _lane_names(ir: ActivityIR) -> list[str]:
    return list(dict.fromkeys(step.partition for step in ir.steps if step.partition))


def build_graph(ir: ActivityIR) -> tuple[dict[str, _Node], list[_Edge], list[str]]:
    uid = _make_uid(set())
    steps_by_id = {step.id: step for step in ir.steps}
    own_start, own_end = _own_events(ir, steps_by_id)
    nodes, by_step, start, end, end_id = _graph_nodes(ir, uid, own_start, own_end)
    pairs = _graph_pairs(ir, by_step, start, end_id)
    edges = _flow_edges(uid, pairs, by_step, start, end)
    lanes = _lane_names(ir)
    if lanes:
        index = {name: i for i, name in enumerate(lanes)}
        lane_of = {by_step[s.id]: (index[s.partition] if s.partition else None) for s in ir.steps}
        assign_lanes(nodes, edges, lane_of)
    return nodes, edges, lanes

# ── layout ───────────────────────────────────────────────────────────────

