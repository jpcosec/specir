"""Grupos y carriles: subprocesos colapsados con planos propios y asignacion de carriles."""
from __future__ import annotations

from dataclasses import dataclass, field

from specir.visual.exceptions import RenderError
from specir.visual.ir import ActivityIR, ActivityStep
from specir.visual.renderers.bpmn.constants import EVENT, EVENT_LABEL_W
from specir.visual.renderers.bpmn.graph import _make_uid, _short, _step_node, assign_lanes
from specir.visual.renderers.bpmn.model import _Diagram, _Edge, _Node, _Plane
from specir.visual.renderers.bpmn.text import _label_block, _ncname, _sub_box

@dataclass
class _GroupedBuilder:
    """Builds a grouped activity (collapsed subProcesses with drill-down planes), phase by phase."""

    ir: ActivityIR
    used: set[str] = field(default_factory=set)
    by_step: dict[str, ActivityStep] = field(default_factory=dict)
    step_level: dict[str, str | None] = field(default_factory=dict)
    top_nodes: dict[str, _Node] = field(default_factory=dict)
    level_nodes: dict[str | None, dict[str, _Node]] = field(default_factory=dict)
    level_edges: dict[str | None, list[_Edge]] = field(default_factory=dict)
    group_node: dict[str, str] = field(default_factory=dict)
    planes: dict[str, _Plane] = field(default_factory=dict)
    node_of: dict[str, str] = field(default_factory=dict)
    external_in: dict[str, list[str]] = field(default_factory=dict)
    external_out: dict[str, dict[str, tuple[str | None, str, str]]] = field(default_factory=dict)
    top_start: _Node | None = None
    top_end: _Node | None = None

    def __post_init__(self) -> None:
        self._uid = _make_uid(self.used)
        ir = self.ir
        self.by_step = {step.id: step for step in ir.steps}
        if ir.start and ir.start not in self.by_step:
            raise RenderError(f"Start step '{ir.start}' not found")
        for step in ir.steps:
            if step.group is not None and step.group not in ir.groups:
                raise RenderError(f"Step '{step.id}' references unknown group '{step.group}'")
        self.level_nodes = {None: self.top_nodes}
        self.level_edges = {None: []}
        self.external_in = {gid: [] for gid in ir.groups}
        self.external_out = {gid: {} for gid in ir.groups}

    def uid(self, base: str) -> str:
        return self._uid(base)

    def build(self) -> _Diagram:
        self.make_top_nodes()
        self.make_step_nodes()
        self.make_top_end()
        self.make_flows()
        self.finish_external_in()
        self.finish_external_out()
        self.assign_plane_lanes()
        return _Diagram(self.top_nodes, self.level_edges[None], list(self.planes.values()),
                        lanes=self.assign_top_lanes())

    def make_top_nodes(self) -> None:
        ir = self.ir
        if ir.start:
            self.top_start = _Node(self.uid(f"StartEvent_{_ncname(ir.start)}"), "start", w=EVENT, h=EVENT)
            self.top_nodes[self.top_start.id] = self.top_start
        for gid, group in ir.groups.items():
            if not any(step.group == gid for step in ir.steps):
                raise RenderError(f"Group '{gid}' has no steps")
            nid = self.uid(f"SubProcess_{_ncname(gid)}")
            self.group_node[gid] = nid
            sub_w, sub_h = _sub_box(group.label or gid)
            self.top_nodes[nid] = _Node(
                nid, "subprocess", group.label or gid, doc=group.detail, tone=group.tone,
                w=sub_w, h=sub_h,
            )
            self.level_nodes[gid] = {}
            self.level_edges[gid] = []
            self.planes[gid] = _Plane(self.uid(f"BPMNPlane_{_ncname(gid)}"), nid,
                                      self.level_nodes[gid], self.level_edges[gid])

    def make_step_nodes(self) -> None:
        for step in self.ir.steps:
            # dentro de los grupos los eventos inicial/final del proceso se generan: un paso
            # `kind: start`/`kind: end` se dibuja como tarea, como en spec2viz
            node = _step_node(self.uid, step, events=step.kind not in ("start", "end"))
            level = step.group
            self.level_nodes[level][node.id] = node
            self.node_of[step.id] = node.id
            self.step_level[step.id] = level

    def make_top_end(self) -> None:
        if self.ir.end:
            self.top_end = _Node(self.uid(f"EndEvent_{_ncname(self.ir.end)}"), "end", w=EVENT, h=EVENT)
            self.top_nodes[self.top_end.id] = self.top_end

    def resolve(self, ref: str) -> tuple[str, str | None]:
        if ref in self.by_step:
            return self.node_of[ref], self.step_level[ref]
        if self.ir.end and ref == self.ir.end:
            return self.top_end.id, None
        raise RenderError(f"Activity reference '{ref}' is neither a step nor the end")

    def add_edge(self, level: str | None, src: str, tgt: str, name: str = "") -> _Edge:
        nodes = self.level_nodes[level]
        s, t = nodes[src], nodes[tgt]
        base = f"Flow_{_ncname(s.step or s.id)}__{_ncname(t.step or t.id)}"
        edge = _Edge(self.uid(base), src, tgt, name)
        self.level_edges[level].append(edge)
        return edge

    def target_label(self, ref: str, level: str | None) -> str:
        if level is not None:
            return self.ir.groups[level].label or level
        if ref in self.by_step:
            return self.by_step[ref].label or ref
        return "fin"

    def make_flows(self) -> None:
        self._add_start_flow()
        for step in self.ir.steps:
            for label, ref in self._step_outs(step):
                self._add_out(step, label, ref)

    def _add_start_flow(self) -> None:
        ir = self.ir
        # the top-level start event enters the subProcess when the start step lives inside one
        if not ir.start:
            return
        start_level = self.step_level[ir.start]
        start_target = self.group_node[start_level] if start_level else self.node_of[ir.start]
        self.add_edge(None, self.top_start.id, start_target)
        if start_level:
            self.external_in[start_level].append(self.node_of[ir.start])

    @staticmethod
    def _step_outs(step):
        outs = list(step.branches.items())
        if step.next:
            outs.append(("", step.next))
        if not outs:  # terminal step: to the process end event, even when it is this step
            outs.append(("", None))
        return outs

    def _add_out(self, step, label: str, ref) -> None:
        if ref is None and self.top_end is None:
            return  # paso terminal sin `end` (un lazo): no hay evento final al que fluir
        tgt, tgt_level = (self.top_end.id, None) if ref is None else self.resolve(ref)
        src_level = self.step_level[step.id]
        if src_level == tgt_level:
            self.add_edge(src_level, self.node_of[step.id], tgt, label)
        elif src_level is None:
            self._add_out_from_top(step, label, tgt, tgt_level)
        else:
            self._add_out_from_group(step, label, ref, tgt, tgt_level, src_level)

    def _add_out_from_top(self, step, label: str, tgt: str, tgt_level) -> None:
        dest = self.group_node[tgt_level] if tgt_level else tgt
        self.add_edge(None, self.node_of[step.id], dest, label)
        if tgt_level:
            self.external_in[tgt_level].append(tgt)

    def _add_out_from_group(self, step, label: str, ref, tgt: str, tgt_level, src_level: str) -> None:
        end_id = self._external_end_id(src_level, ref, tgt, tgt_level)
        self.add_edge(src_level, self.node_of[step.id], end_id, label)

    def _external_end_id(self, src_level: str, ref, tgt: str, tgt_level) -> str:
        key = tgt_level if tgt_level is not None else tgt
        if key in self.external_out[src_level]:
            return self.external_out[src_level][key][2]
        suffix = tgt_level or (self.by_step[ref].id if ref in self.by_step else "fin")
        end_id = self.uid(f"EndEvent_{_ncname(src_level)}__{_ncname(suffix)}")
        name = self.target_label(ref, tgt_level) if ref is not None else "fin"
        short = _short(name)
        lw, lh = _label_block(short, EVENT_LABEL_W)
        end_node = _Node(end_id, "end", short, w=EVENT, h=EVENT, label_w=lw, label_h=lh)
        self.level_nodes[src_level][end_id] = end_node
        self.external_out[src_level][key] = (tgt_level, tgt, end_id)
        return end_id

    def finish_external_in(self) -> None:
        # the internal start event feeds every step that received a flow from outside
        for gid, entries in self.external_in.items():
            unique = list(dict.fromkeys(entries))
            if not unique:
                continue
            start = _Node(self.uid(f"StartEvent_{_ncname(gid)}__in"), "start", w=EVENT, h=EVENT)
            self.planes[gid].nodes = {start.id: start, **self.planes[gid].nodes}
            self.level_nodes[gid] = self.planes[gid].nodes
            first: list[_Edge] = []
            for entry in unique:
                base = f"Flow_{_ncname(gid)}__in_{_ncname(self.level_nodes[gid][entry].step or entry)}"
                first.append(_Edge(self.uid(base), start.id, entry))
            self.level_edges[gid][0:0] = first
            self.planes[gid].edges = self.level_edges[gid]

    def finish_external_out(self) -> None:
        # one top-level flow per distinct external destination; labelled when the group has several
        for gid, destinations in self.external_out.items():
            many = len(destinations) > 1
            for tgt_level, tgt, end_id in destinations.values():
                dest = self.group_node[tgt_level] if tgt_level else tgt
                name = ""
                if many:
                    end_node = self.level_nodes[gid][end_id]
                    name = end_node.name
                self.add_edge(None, self.group_node[gid], dest, name)

    def group_partition(self, gid: str) -> str | None:
        parts = {s.partition for s in self.ir.steps if s.group == gid and s.partition}
        return parts.pop() if len(parts) == 1 else None

    def assign_plane_lanes(self) -> None:
        # lanes: one lane per partition in the plane of each subProcess, and in the top plane
        # when every top node has a single partition (an ungrouped step's, or the only partition
        # of its group: a uniform group stays inside that lane in the top plane)
        for gid, plane in self.planes.items():
            names = list(dict.fromkeys(s.partition for s in self.ir.steps
                                       if s.group == gid and s.partition))
            plane.lanes = names
            if names:
                index = {name: i for i, name in enumerate(names)}
                lane_of = {self.node_of[s.id]: (index[s.partition] if s.partition else None)
                           for s in self.ir.steps if s.group == gid}
                assign_lanes(plane.nodes, plane.edges, lane_of)

    def _step_top_partition(self, step) -> str | None:
        return step.partition if step.group is None else self.group_partition(step.group)

    def _top_lane_names(self) -> list[str]:
        top_lanes: list[str] = []
        for step in self.ir.steps:
            name = self._step_top_partition(step)
            if name and name not in top_lanes:
                top_lanes.append(name)
        return top_lanes

    def _mixed_top_groups(self) -> set[str]:
        return {self.group_node[gid] for gid in self.ir.groups if self.group_partition(gid) is None
                and any(s.partition for s in self.ir.steps if s.group == gid)}

    def _lane_of_top(self, index: dict[str, int]) -> dict[str, int | None]:
        def top_partition_of(step) -> int | None:
            name = self._step_top_partition(step)
            return index.get(name) if name else None

        lane_of_top: dict[str, int | None] = {}
        for step in self.ir.steps:
            if step.group is None:
                lane_of_top[self.node_of[step.id]] = index.get(step.partition) if step.partition else None
        for gid, nid in self.group_node.items():
            name = self.group_partition(gid)
            lane_of_top[nid] = index.get(name) if name else None
        if self.top_start is not None and self.ir.start in self.by_step:
            lane_of_top[self.top_start.id] = top_partition_of(self.by_step[self.ir.start])
        if self.top_end is not None and self.ir.end in self.by_step:
            lane_of_top[self.top_end.id] = top_partition_of(self.by_step[self.ir.end])
        return lane_of_top

    def assign_top_lanes(self) -> list[str]:
        top_lanes = self._top_lane_names()
        mixed = self._mixed_top_groups()
        if not top_lanes or mixed:
            return []  # a mixed group cannot sit in one top lane: the top plane has no pool
        index = {name: i for i, name in enumerate(top_lanes)}
        if not assign_lanes(self.top_nodes, self.level_edges[None],
                            self._lane_of_top(index), frozenset(mixed)):
            return []
        return top_lanes

