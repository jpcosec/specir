"""Ruteo ortogonal de flujos BPMN (hacia adelante y de retorno)."""
from __future__ import annotations

from specir.visual.renderers.bpmn.constants import COL_GAP, EDGE_LABEL_W, LANE_STEP, LINE_H
from specir.visual.renderers.bpmn.model import _Edge, _LaneGeom, _Node, _RouteParams
from specir.visual.renderers.bpmn.text import _wrap

def _station_y(nodes: dict[str, _Node], e: _Edge, i: int) -> int:
    n = nodes[e.chain[i]]
    if n.kind == "dummy":
        return n.y
    if i == len(e.chain) - 1:
        return n.cy + max(-(n.h // 2) + 6, min(n.h // 2 - 6, e.entry_dy))
    return n.cy

def _route_lane_x(nodes: dict[str, _Node], edges: list[_Edge], col_x: list[int],
                  col_w: list[int], col_gap: list[int]) -> dict[tuple[int, tuple], int]:
    lanes: dict[int, dict[tuple, int]] = {}
    for e in edges:
        if e.back:
            continue
        for i in range(len(e.chain) - 1):
            a = nodes[e.chain[i]]
            ya, yb = _station_y(nodes, e, i), _station_y(nodes, e, i + 1)
            if ya != yb:
                key = ("out", a.id) if a.kind != "dummy" else ("in", e.chain[i + 1], yb)
                lanes.setdefault(a.rank, {}).setdefault(key, ya)
    lane_x: dict[tuple[int, tuple], int] = {}
    for gap, keys in lanes.items():
        left = col_x[gap] + col_w[gap]
        gap_w = col_gap[gap] if gap < len(col_gap) else COL_GAP
        right = left + gap_w
        outs = sorted((k for k in keys if k[0] == "out"), key=lambda k: keys[k])
        ins = sorted((k for k in keys if k[0] == "in"), key=lambda k: keys[k])
        # narrow gaps still split in two lanes (fan-out left, fan-in right), at a smaller step
        half = max(6, gap_w // 2 - 18)
        step = max(4, min(LANE_STEP, half // max(1, max(len(outs), len(ins)))))
        for i, k in enumerate(outs):
            lane_x[(gap, k)] = left + 18 + i * step
        for i, k in enumerate(ins):
            lane_x[(gap, k)] = right - 18 - i * step
    return lane_x

def _route_forward(nodes: dict[str, _Node], edges: list[_Edge], col_x: list[int],
                   col_w: list[int], lane_x: dict[tuple[int, tuple], int]) -> None:
    for e in edges:
        if e.back:
            continue
        src, tgt = nodes[e.src], nodes[e.tgt]
        pts = [(src.x + src.w, src.cy)]
        label_seg = None
        for i in range(len(e.chain) - 1):
            a, b = nodes[e.chain[i]], nodes[e.chain[i + 1]]
            ya, yb = _station_y(nodes, e, i), _station_y(nodes, e, i + 1)
            gap_left = col_x[a.rank] + col_w[a.rank]
            pts.append((gap_left, ya))
            if ya != yb:
                key = ("out", a.id) if a.kind != "dummy" else ("in", b.id, yb)
                lx = lane_x[(a.rank, key)]
                pts += [(lx, ya), (lx, yb)]
                seg = (lx, yb)
            else:
                seg = (gap_left if i else src.x + src.w, yb)
            if b.kind == "dummy":
                pts += [(col_x[b.rank], yb), (col_x[b.rank] + col_w[b.rank], yb)]
                end_x = col_x[b.rank] + col_w[b.rank]
            else:
                pts.append((tgt.x, yb))
                end_x = tgt.x
            if label_seg is None:
                label_seg = (seg[0], end_x, seg[1])
        e.points = _compress(pts)
        if e.name and label_seg:
            x0, x1, y = label_seg
            w = max(40, min(EDGE_LABEL_W, x1 - x0 - 12))
            h = _wrap(e.name, w) * LINE_H
            e.label = (x0 + 6, y - h - 3, w, h)

def _route_back(nodes: dict[str, _Node], edges: list[_Edge],
                lane_geoms: list[_LaneGeom] | None = None) -> None:
    # back edges loop below everything; inside a lane, below that lane's content
    bottom = max(n.y + n.h + n.bottom_h for n in nodes.values() if n.kind != "dummy")
    corridor_slot: dict[int, int] = {}
    for k, e in enumerate(x for x in edges if x.back):
        src, tgt = nodes[e.src], nodes[e.tgt]
        if lane_geoms:
            lane = max(src.lane, tgt.lane)
            slot = corridor_slot.get(lane, 0)
            corridor_slot[lane] = slot + 1
            yl = lane_geoms[lane].content_bottom + 18 + slot * 18
        else:
            yl = bottom + 40 + k * 20
        e.points = _compress([
            (src.x + src.w // 2, src.y + src.h), (src.x + src.w // 2, yl),
            (tgt.x + tgt.w // 2, yl), (tgt.x + tgt.w // 2, tgt.y + tgt.h),
        ])
        if e.name:
            w = EDGE_LABEL_W
            h = _wrap(e.name, w) * LINE_H
            e.label = (min(src.x, tgt.x) + src.w // 2 + 6, yl + 3, w, h)

def _route(params: _RouteParams) -> None:
    nodes, edges, col_x, col_w, col_gap, lane_geoms = (params.nodes, params.edges, params.col_x,
        params.col_w, params.col_gap, params.lane_geoms)
    # hops in each gap that change height get a vertical lane: fan-outs near the source column,
    # fan-ins near the target column
    lane_x = _route_lane_x(nodes, edges, col_x, col_w, col_gap)
    _route_forward(nodes, edges, col_x, col_w, lane_x)
    _route_back(nodes, edges, lane_geoms)

# ── xml ──────────────────────────────────────────────────────────────────


def _compress(pts: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Drops repeated points and the middle point of collinear runs."""
    out: list[tuple[int, int]] = []
    for p in pts:
        p = (int(p[0]), int(p[1]))
        if out and out[-1] == p:
            continue
        if len(out) >= 2:
            (x0, y0), (x1, y1) = out[-2], out[-1]
            if (x0 == x1 == p[0]) or (y0 == y1 == p[1]):
                out[-1] = p
                continue
        out.append(p)
    return out


route = _route
