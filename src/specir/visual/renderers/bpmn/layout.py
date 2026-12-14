"""Layout BPMN: rangos, capas, columnas, carriles y colocacion vertical."""
from __future__ import annotations

from specir.visual.renderers.bpmn.constants import (
    COL_GAP, DUMMY_GAP, ENTRY_STEP, EVENT, GATEWAY_LABEL_W, LANE_HEADER, LANE_INNER, LANE_PAD, LANE_RIGHT,
    MARGIN, MIN_COL_GAP, NODE_GAP, POOL_HEADER,
)
from specir.visual.renderers.bpmn.model import (
    _Edge, _LaneBandsParams, _LaneGeom, _LanedCentersParams, _LayersParams, _Node, _RouteParams,
)
from specir.visual.renderers.bpmn.route import route as _route_impl
from specir.visual.renderers.bpmn.text import _text_w

def _layout_out_in(nodes: dict[str, _Node], edges: list[_Edge]):
    real = list(nodes)
    out: dict[str, list[_Edge]] = {n: [] for n in real}
    in_count = dict.fromkeys(real, 0)
    for e in edges:
        out[e.src].append(e)
        in_count[e.tgt] += 1
    for nid, node in nodes.items():
        # a step that many flows enter grows so that each arrow keeps its own entry point
        if node.kind in ("task", "subprocess") and in_count[nid] > 1:
            node.h = max(node.h, (in_count[nid] - 1) * ENTRY_STEP + 36)
    return real, out

def _layout_dfs_order(real: list[str], out: dict[str, list[_Edge]]) -> list[str]:
    # back edges: DFS from the start event, then from any unvisited node, in spec order
    state: dict[str, int] = {}
    order: list[str] = []

    def dfs(root: str) -> None:
        stack = [(root, iter(out[root]))]
        state[root] = 1
        order.append(root)
        while stack:
            n, it = stack[-1]
            e = next(it, None)
            if e is None:
                state[n] = 2
                stack.pop()
                continue
            s = state.get(e.tgt, 0)
            if s == 1:
                e.back = True
            elif s == 0:
                state[e.tgt] = 1
                order.append(e.tgt)
                stack.append((e.tgt, iter(out[e.tgt])))

    for n in real:
        if n not in state:
            dfs(n)
    return order

def _layout_ranks(real: list[str], nodes: dict[str, _Node], edges: list[_Edge],
                  out: dict[str, list[_Edge]], order: list[str]) -> None:
    # longest-path ranks on the DAG (Kahn's order)
    fwd = [e for e in edges if not e.back]
    indeg = dict.fromkeys(real, 0)
    for e in fwd:
        indeg[e.tgt] += 1
    queue = [n for n in order if indeg[n] == 0]
    rank = dict.fromkeys(real, 0)
    while queue:
        n = queue.pop(0)
        for e in out[n]:
            if e.back:
                continue
            rank[e.tgt] = max(rank[e.tgt], rank[n] + 1)
            indeg[e.tgt] -= 1
            if indeg[e.tgt] == 0:
                queue.append(e.tgt)
    _adjust_end_ranks(real, nodes, rank)
    for n in real:
        nodes[n].rank = rank[n]


def _adjust_end_ranks(real: list[str], nodes: dict[str, _Node], rank: dict[str, int]) -> None:
    ends = [n for n in real if nodes[n].kind == "end"]
    if not ends:
        return
    last = max(rank.values()) if len(real) > 1 else 0
    for end_id in ends:
        rank[end_id] = last
    if any(rank[n] == last for n in real if nodes[n].kind != "end"):
        for end_id in ends:
            rank[end_id] = last + 1

def _layout_dummies(nodes: dict[str, _Node], edges: list[_Edge], all_nodes: dict[str, _Node]) -> None:
    # dummies for long forward edges
    for e in edges:
        e.chain = [e.src, e.tgt]
        if e.back:
            continue
        rs, rt = nodes[e.src].rank, nodes[e.tgt].rank
        if rt - rs > 1:
            dummies = []
            for r in range(rs + 1, rt):
                d = _Node(f"__dummy_{e.id}_{r}", "dummy", w=0, h=0, rank=r, lane=nodes[e.src].lane)
                all_nodes[d.id] = d
                dummies.append(d.id)
            e.chain = [e.src, *dummies, e.tgt]

def _layout_entry_dy(nodes: dict[str, _Node], edges: list[_Edge]) -> None:
    # every flow into the same step enters at its own height (parallel flows between the
    # same pair included): grouped by target, ordered by the height of their source
    entry_groups: dict[str, list[_Edge]] = {}
    for e in edges:
        if not e.back:
            entry_groups.setdefault(e.tgt, []).append(e)
    for tgt, group in entry_groups.items():
        group.sort(key=lambda e: nodes[e.src].cy if e.src in nodes else 0)
        k = len(group)
        if k == 1:
            group[0].entry_dy = 0
            continue
        span = min((k - 1) * ENTRY_STEP, max(0, nodes[tgt].h - 12))
        for i, e in enumerate(group):
            e.entry_dy = int(round((i - (k - 1) / 2) * span / (k - 1))) if k > 1 else 0

def _slot_head(n: _Node) -> float:  # slot top -> center
    return n.top_h + n.h / 2

def _slot_gap(a: _Node, b: _Node) -> int:
    return DUMMY_GAP if (a.kind == "dummy" and b.kind == "dummy") else NODE_GAP

def _slot_offsets(layer: list[str], all_nodes: dict[str, _Node]) -> list[float]:
    offs, acc = [], 0.0
    for i, nid in enumerate(layer):
        if i:
            a, b = all_nodes[layer[i - 1]], all_nodes[nid]
            acc += a.h / 2 + a.bottom_h + _slot_gap(a, b) + _slot_head(b)
        offs.append(acc)
    return offs

def _median(vals: list[float]) -> float:
    vals = sorted(vals)
    m = len(vals) // 2
    return vals[m] if len(vals) % 2 else (vals[m - 1] + vals[m]) / 2

def _place_layer(layer: list[str], all_nodes: dict[str, _Node],
                 center: dict[str, float], neighbors) -> None:
    offs = _slot_offsets(layer, all_nodes)
    z = []
    for nid, off in zip(layer, offs, strict=True):
        nb = [center[m] for m in neighbors(nid)]
        z.append((_median(nb) if nb else center[nid]) - off)
    blocks: list[list[float]] = []  # pool adjacent violators: non-decreasing fit of z
    for v in z:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s_, c_ = blocks.pop()
            blocks[-1][0] += s_
            blocks[-1][1] += c_
    fit = [b[0] / b[1] for b in blocks for _ in range(int(b[1]))]
    for nid, f, off in zip(layer, fit, offs, strict=True):
        center[nid] = f + off

def _both_neighbors(n: str, all_nodes: dict[str, _Node],
                    pred: dict[str, list[str]], succ: dict[str, list[str]]) -> list[str]:
    # a long edge stays straight: its slots follow the neighbor slot of the same edge
    if all_nodes[n].kind == "dummy":
        for m in pred[n] + succ[n]:
            if all_nodes[m].kind == "dummy":
                return [m]
    return pred[n] + succ[n]

def _layout_sweep(params: _LayersParams, down: bool) -> None:
    layers, all_nodes, pred, succ, laned = params.layers, params.all_nodes, params.pred, params.succ, params.laned
    rng = range(1, len(layers)) if down else range(len(layers) - 2, -1, -1)
    for r in rng:
        ref = layers[r - 1] if down else layers[r + 1]
        pos = {n: i for i, n in enumerate(ref)}
        cur = {n: i for i, n in enumerate(layers[r])}

        def bary(n: str) -> float:
            nb = [pos[m] for m in (pred[n] if down else succ[n]) if m in pos]  # noqa: B023 -- la función se usa en la misma iteración del barrido
            return sum(nb) / len(nb) if nb else float(cur[n])  # noqa: B023 -- la función se usa en la misma iteración del barrido

        if laned:
            layers[r].sort(key=lambda n: (all_nodes[n].lane, bary(n), cur[n]))
        else:
            layers[r].sort(key=lambda n: (bary(n), cur[n]))

def _layout_layers(all_nodes: dict[str, _Node], edges: list[_Edge],
                   order: list[str], laned: bool):
    # order inside each rank: discovery order, then barycenter sweeps
    disc = {n: i for i, n in enumerate(order)}
    pred: dict[str, list[str]] = {n: [] for n in all_nodes}
    succ: dict[str, list[str]] = {n: [] for n in all_nodes}
    for e in edges:
        if e.back:
            continue
        for a, b in zip(e.chain, e.chain[1:], strict=False):
            succ[a].append(b)
            pred[b].append(a)
    max_rank = max(n.rank for n in all_nodes.values())
    layers: list[list[str]] = [[] for _ in range(max_rank + 1)]
    # dummies are discovered right after their edge's source
    dkey: dict[str, float] = {}
    for e in edges:
        for d in e.chain[1:-1]:
            dkey[d] = disc[e.src] + 0.001 * (edges.index(e) + 1)
    for nid, n in all_nodes.items():
        layers[n.rank].append(nid)
    for layer in layers:
        if laned:
            layer.sort(key=lambda n: (all_nodes[n].lane, disc.get(n, dkey.get(n, 0.0))))
        else:
            layer.sort(key=lambda n: disc.get(n, dkey.get(n, 0.0)))
    sweep = _LayersParams(layers, all_nodes, pred, succ, laned)
    for _ in range(4):
        _layout_sweep(sweep, True)
        _layout_sweep(sweep, False)
    _layout_sweep(sweep, True)
    return layers, pred, succ

def _layout_columns(layers: list[list[str]], all_nodes: dict[str, _Node], edges: list[_Edge],
                    laned: bool, pool: bool):
    # x per column, y per slot (each column centered on the tallest)
    # a gateway's column is as wide as its label, so the label never reaches into a gap
    col_w = [max((max(all_nodes[n].span_w,
                     GATEWAY_LABEL_W if (all_nodes[n].kind == "gateway" and all_nodes[n].label_h) else 0)
                  for n in layer), default=0) or EVENT
             for layer in layers]
    # the gap between two columns is only as wide as the longest edge label crossing it,
    # so a mostly linear plan stays compact instead of paying COL_GAP at every column
    gap_need = [0.0] * max(len(layers) - 1, 0)
    for e in edges:
        if e.back or not e.name:
            continue
        need = _text_w(e.name) + 40
        # the label is drawn on the flow's first segment, so only that gap needs room
        r = all_nodes[e.chain[0]].rank
        if r < len(gap_need):
            gap_need[r] = max(gap_need[r], need)
    col_gap = [int(min(COL_GAP, max(MIN_COL_GAP, need))) for need in gap_need]
    left = MARGIN + ((POOL_HEADER if pool else 0) + LANE_HEADER + LANE_INNER) if laned else MARGIN
    col_x, x = [], left
    for i, w in enumerate(col_w):
        col_x.append(x)
        x += w + (col_gap[i] if i < len(col_gap) else COL_GAP)
    return col_w, col_gap, col_x, left

def _layout_place_unlaned(layers: list[list[str]], all_nodes: dict[str, _Node],
                          pred: dict[str, list[str]], succ: dict[str, list[str]],
                          center: dict[str, float]) -> None:
    for _ in range(6):
        for layer in layers[1:]:
            _place_layer(layer, all_nodes, center, lambda n: pred[n])
        for layer in reversed(layers[:-1]):
            _place_layer(layer, all_nodes, center, lambda n: succ[n])
    for _ in range(2):
        for layer in layers:
            _place_layer(layer, all_nodes, center,
                             lambda n: _both_neighbors(n, all_nodes, pred, succ))
    shift = MARGIN - min(center[n] - _slot_head(all_nodes[n]) for n in all_nodes)
    for nid, node in all_nodes.items():
        node.y = int(round(center[nid] + shift - node.h / 2))

def _layout_place_laned_centers(params: _LanedCentersParams) -> None:
    # y per lane: each band stacks its own ranks, pulled only toward same-lane neighbors,
    # so every shape stays inside its lane band
    for lane in range(len(params.lane_names)):
        _place_one_lane(params, lane)


def _place_one_lane(params: _LanedCentersParams, lane: int) -> None:
    layers, all_nodes, pred, succ, center = (params.layers, params.all_nodes, params.pred,
        params.succ, params.center)
    sublayers = [[n for n in layer if all_nodes[n].lane == lane] for layer in layers]
    for layer in sublayers:
        for nid, off in zip(layer, _slot_offsets(layer, all_nodes), strict=True):
            center[nid] = off
    pred_same = {n: [m for m in pred[n] if all_nodes[m].lane == lane] for n in all_nodes}
    succ_same = {n: [m for m in succ[n] if all_nodes[m].lane == lane] for n in all_nodes}

    def both_lane(n: str, _p=pred_same, _s=succ_same) -> list[str]:
        return _both_neighbors(n, all_nodes, _p, _s)

    _lane_sweeps(sublayers, all_nodes, center, pred_same, succ_same, both_lane)


def _lane_sweeps(sublayers, all_nodes, center, pred_same, succ_same, both_lane) -> None:
    for _ in range(6):
        for layer in sublayers[1:]:
            if layer:
                _place_layer(layer, all_nodes, center, lambda n, _p=pred_same: _p[n])
        for layer in reversed(sublayers[:-1]):
            if layer:
                _place_layer(layer, all_nodes, center, lambda n, _s=succ_same: _s[n])
    for _ in range(2):
        for layer in sublayers:
            if layer:
                _place_layer(layer, all_nodes, center, both_lane)

def _layout_lane_bands(params: _LaneBandsParams):
    nodes, all_nodes, edges, lane_names, center = params.nodes, params.all_nodes, params.edges, params.lane_names, params.center
    col_x, col_w, left, pool, lane_prefix = params.col_x, params.col_w, params.left, params.pool, params.lane_prefix
    corridors = [0] * len(lane_names)
    for e in edges:
        if e.back:
            corridors[max(nodes[e.src].lane, nodes[e.tgt].lane)] += 1
    right = col_x[-1] + col_w[-1] if col_x else left
    lane_x0 = MARGIN + POOL_HEADER if pool else max(0, MARGIN - POOL_HEADER)
    top = MARGIN
    lane_geoms: list[_LaneGeom] = []
    pool_rect = None
    for lane, name in enumerate(lane_names):
        members = [n for n in all_nodes if all_nodes[n].lane == lane]
        if members:
            lo = min(center[n] - _slot_head(all_nodes[n]) for n in members)
            hi = max(center[n] + all_nodes[n].h / 2 + all_nodes[n].bottom_h for n in members)
            content = hi - lo
        else:
            lo = content = 0.0
        extra = corridors[lane] * 36
        band_h = int(max(100, content + 2 * LANE_PAD + extra))
        offset = top + LANE_PAD - lo
        for nid in members:
            node = all_nodes[nid]
            node.y = int(round(center[nid] + offset - node.h / 2))
        lane_geoms.append(_LaneGeom(
            f"{lane_prefix}_{lane + 1}", name, x=lane_x0, y=top,
            w=right + LANE_RIGHT - lane_x0, h=band_h,
            nodes=[nid for nid, n in nodes.items() if n.lane == lane],
            content_bottom=int(round(top + LANE_PAD + content)),
        ))
        top += band_h
    if pool:
        pool_rect = (MARGIN, MARGIN, right + LANE_RIGHT - MARGIN, top - MARGIN)
    return lane_geoms, pool_rect

def _straight_free(all_nodes, layers, e, d: str, y: int) -> bool:
    lane = all_nodes[e.src].lane
    for m in layers[all_nodes[d].rank]:
        if m == d or all_nodes[m].lane != lane:
            continue
        o = all_nodes[m]
        if o.kind == "dummy":
            if m not in e.chain and abs(o.y - y) < 12:
                return False
        elif o.y - o.top_h - 6 <= y <= o.y + o.h + o.bottom_h + 6:
            return False
    return True


def _try_straight_flow(all_nodes, nodes, e, layers) -> None:
    src, tgt = nodes[e.src], nodes[e.tgt]
    candidates = [src.cy]
    if tgt.lane == src.lane:
        ty = tgt.cy + max(-(tgt.h // 2) + 6, min(tgt.h // 2 - 6, e.entry_dy))
        candidates.append(ty)
    dummy_ids = e.chain[1:-1]
    for y in candidates:
        if all(_straight_free(all_nodes, layers, e, d, y) for d in dummy_ids):
            for d in dummy_ids:
                all_nodes[d].y = y
            return


def _layout_straight_flows(all_nodes: dict[str, _Node], nodes: dict[str, _Node],
                           edges: list[_Edge], layers: list[list[str]]) -> None:
    # a long flow runs straight at its source height when that corridor of its lane is free
    for e in edges:
        if e.back or len(e.chain) <= 2:
            continue
        _try_straight_flow(all_nodes, nodes, e, layers)

def _layout(nodes: dict[str, _Node], edges: list[_Edge], lane_names: list[str] | None = None,
            pool: bool = False, lane_prefix: str = "Lane") -> tuple[list[_LaneGeom], tuple[int, int, int, int] | None]:
    laned = bool(lane_names)
    if not laned:
        for node in nodes.values():
            node.lane = 0
    real, out = _layout_out_in(nodes, edges)
    order = _layout_dfs_order(real, out)
    _layout_ranks(real, nodes, edges, out, order)

    all_nodes: dict[str, _Node] = dict(nodes)
    _layout_dummies(nodes, edges, all_nodes)
    _layout_entry_dy(nodes, edges)

    layers, pred, succ = _layout_layers(all_nodes, edges, order, laned)
    col_w, col_gap, col_x, left = _layout_columns(layers, all_nodes, edges, laned, pool)

    # y: each rank starts stacked, then every slot is pulled toward the median of its neighbors
    # in the next/previous rank; the order and minimum gaps hold (isotonic regression per rank)
    center: dict[str, float] = {}
    center.update({nid: off for layer in layers for nid, off in zip(layer, _slot_offsets(layer, all_nodes), strict=True)})

    lane_geoms: list[_LaneGeom] = []
    pool_rect = None
    if not laned:
        _layout_place_unlaned(layers, all_nodes, pred, succ, center)
    else:
        _layout_place_laned_centers(_LanedCentersParams(layers, all_nodes, pred, succ, lane_names, center))
        lane_geoms, pool_rect = _layout_lane_bands(
            _LaneBandsParams(nodes, all_nodes, edges, lane_names, center, col_x, col_w, left, pool, lane_prefix))
        _layout_straight_flows(all_nodes, nodes, edges, layers)
    for r, layer in enumerate(layers):
        for nid in layer:
            node = all_nodes[nid]
            node.x = col_x[r] + (col_w[r] - node.w) // 2
    _route_impl(_RouteParams(all_nodes, edges, col_x, col_w, col_gap, lane_geoms))
    return lane_geoms, pool_rect
