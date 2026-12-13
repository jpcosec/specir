from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from specir.visual.exceptions import RenderError
from specir.visual.ir import ActivityIR, ActivityStep
from specir.visual.renderers.bpmn_palette import (
    END_TONE,
    GATEWAY_TONE,
    START_TONE,
    TONE_PALETTE,
)

BPMN_NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
BPMNDI_NS = "http://www.omg.org/spec/BPMN/20100524/DI"
DC_NS = "http://www.omg.org/spec/DD/20100524/DC"
DI_NS = "http://www.omg.org/spec/DD/20100524/DI"
COLOR_NS = "http://www.omg.org/spec/BPMN/non-normative/color/1.0"
NAMESPACES = {"bpmn": BPMN_NS, "bpmndi": BPMNDI_NS, "dc": DC_NS, "di": DI_NS, "color": COLOR_NS}

GATEWAY_KINDS = {"decision", "merge"}
# step kinds drawn as a BPMN task of a given type (spec2viz 255b27b); anything else is a plain task
TASK_TAGS = {
    "user": "userTask", "service": "serviceTask", "manual": "manualTask",
    "send": "sendTask", "receive": "receiveTask", "script": "scriptTask",
}
# step kinds drawn as an intermediate catch event with an event definition
EVENT_DEFINITIONS = {"timer": "timerEventDefinition", "message": "messageEventDefinition"}

# geometry (px); the viewer draws text at TEXT_FONT_SIZE in Arial, so a character's width
# depends on its class: uppercase, '_', 'm' and 'w' are wide, lowercase and digits medium,
# spaces and thin punctuation narrow
TEXT_FONT_SIZE = 14
CHAR_W_WIDE = 9.8
CHAR_W_LOWER = 7.7
CHAR_W_NARROW = 4.0
LINE_H = 17
TASK_MAX_W = 240
TASK_MIN_W = 120
TASK_PAD = 16      # text padding inside a task (bpmn-js wraps at width - 12)
TASK_MIN_H = 64
GATEWAY = 50
EVENT = 36
GATEWAY_LABEL_W = 190
EVENT_LABEL_W = 120
EDGE_LABEL_W = 150
COL_GAP = 190
MIN_COL_GAP = 70
NODE_GAP = 44
DUMMY_GAP = 30
MARGIN = 60
LANE_STEP = 10
ENTRY_STEP = 14      # vertical distance between flows entering the same step from different sources
POOL_HEADER = 30     # vertical title band of the pool on the left
LANE_HEADER = 30     # vertical lane-name band on the left of each lane
LANE_INNER = 24      # between the lane name band and the first column
LANE_PAD = 24        # free space above and below the content of a lane
LANE_RIGHT = 40      # free space right of the last column, inside the pool/lanes
NOTE_MAX_W = 190     # widest a step's notes annotation grows; longer notes wrap
NOTE_GAP = 16        # between a text annotation and the step (or its label) it annotates
SUB_MIN_W = 150
SUB_MIN_H = 80
SHORT_LABEL = 42

# punctuation and separators that take almost no room in Arial 14
_NARROW_CHARS = set(" .,:;!?'\"`|()[]{}-–—/\\·&")
# lower-case letters that are as wide as an uppercase one
_WIDE_LOWER = set("mw")


def _q(ns: str, tag: str) -> str:
    return f"{{{NAMESPACES[ns]}}}{tag}"


def _ncname(raw: str) -> str:
    """An XML NCName from a step id: invalid characters become `_`."""
    s = re.sub(r"[^A-Za-z0-9_.-]", "_", raw)
    if not s or not re.match(r"[A-Za-z_]", s[0]):
        s = "_" + s
    return s


def _char_w(ch: str) -> float:
    """Estimated advance of `ch` in Arial 14px."""
    if ch in _NARROW_CHARS:
        return CHAR_W_NARROW
    if ch.isupper() or ch == "_" or ch in _WIDE_LOWER:
        return CHAR_W_WIDE
    return CHAR_W_LOWER


def _text_w(text: str) -> float:
    """Estimated rendered width of `text` in Arial 14px."""
    return sum(_char_w(ch) for ch in text)


def _task_box(label: str) -> tuple[int, int]:
    """A task box sized to its label: wrapped at most at TASK_MAX_W, at least TASK_MIN_W wide."""
    longest = max((_text_w(word) for word in label.split()), default=CHAR_W_LOWER)
    natural = longest + TASK_PAD
    w = int(min(TASK_MAX_W, max(TASK_MIN_W, natural)))
    lines = _wrap(label, w - TASK_PAD + 4)
    return w, max(TASK_MIN_H, lines * LINE_H + 24)


def _note_box(text: str) -> tuple[int, int]:
    """(width, height) of a text annotation: wrapped at NOTE_MAX_W, never narrower than its
    longest word, plus room for the annotation bracket and its padding on each side."""
    w = int(min(NOTE_MAX_W, _text_w(text) + 8))
    w = max(w, int(min(NOTE_MAX_W, max((_text_w(word) for word in text.split()), default=0) + 8)))
    return w + 14, _wrap(text, w - 4) * LINE_H + 14


def _label_block(text: str, max_w: int) -> tuple[int, int]:
    """Width and height of an external label wrapped at `max_w`."""
    if not text:
        return 0, 0
    w = int(min(max_w, _text_w(text) + 8))
    w = max(w, int(min(max_w, max((_text_w(word) for word in text.split()), default=0) + 8)))
    return w, _wrap(text, w - 4) * LINE_H


def _sub_box(label: str) -> tuple[int, int]:
    """A collapsed subprocess: compact by default, growing with its label."""
    natural = _text_w(label) + TASK_PAD
    w = int(min(TASK_MAX_W, max(SUB_MIN_W, natural)))
    lines = _wrap(label, w - TASK_PAD + 4)
    return w, max(SUB_MIN_H, lines * LINE_H + 24)


def _wrap(text: str, width_px: float) -> int:
    """Number of lines `text` takes when word-wrapped in `width_px`."""
    width = max(CHAR_W_NARROW, float(width_px))
    lines, current = 1, 0.0
    for word in text.split():
        w = _text_w(word)
        if current and current + CHAR_W_NARROW + w <= width:
            current += CHAR_W_NARROW + w
            continue
        if current:
            lines += 1
            current = 0.0
        while w > width:  # only a word wider than the whole line is broken
            w -= width
            lines += 1
        current = w
    return lines


@dataclass
class _Node:
    id: str            # BPMN id
    kind: str          # start | end | task | gateway | dummy
    name: str = ""
    step: str | None = None
    doc: str | None = None
    detail: str | None = None
    tone: str | None = None
    w: int = 0
    h: int = 0
    tag: str = ""      # BPMN tag when it differs from the one implied by kind (userTask, ...)
    event_def: str | None = None  # timerEventDefinition / messageEventDefinition for kind "event"
    lane: int = 0      # lane index inside its plane (0 when the plane has no lanes)
    label_w: int = 0   # external label: above a gateway, below an event
    label_h: int = 0
    note: str | None = None  # step notes, drawn as a textAnnotation above the shape
    note_w: int = 0
    note_h: int = 0
    rank: int = 0
    x: int = 0
    y: int = 0

    @property
    def top_h(self) -> int:
        """Space taken above the shape: a gateway's label and the note's text annotation."""
        h = self.label_h + 6 if (self.label_h and self.kind == "gateway") else 0
        if self.note:
            h += self.note_h + NOTE_GAP
        return h

    @property
    def bottom_h(self) -> int:
        """Space taken below the shape: an event's label."""
        return self.label_h + 6 if (self.label_h and self.kind in ("start", "end", "event")) else 0

    @property
    def slot_h(self) -> int:
        return self.h + self.top_h + self.bottom_h

    @property
    def span_w(self) -> int:
        """Width of the shape with its label and annotation, centered on the shape."""
        return max(self.w, self.label_w, self.note_w)

    @property
    def cx(self) -> int:
        return self.x + self.w // 2

    @property
    def cy(self) -> int:
        return self.y + self.h // 2

    def label_box(self) -> tuple[int, int, int, int] | None:
        if not self.label_h:
            return None
        if self.kind == "gateway":
            return (self.cx - self.label_w // 2, self.y - self.label_h - 6, self.label_w, self.label_h)
        return (self.cx - self.label_w // 2, self.y + self.h + 6, self.label_w, self.label_h)

    def note_box(self) -> tuple[int, int, int, int] | None:
        """The annotation's box: centered on the shape, above its label when it has one."""
        if not self.note:
            return None
        above = self.label_h + 6 if (self.label_h and self.kind == "gateway") else 0
        return (self.cx - self.note_w // 2, self.y - above - NOTE_GAP - self.note_h,
                self.note_w, self.note_h)


@dataclass
class _Edge:
    id: str
    src: str
    tgt: str
    name: str = ""
    back: bool = False
    chain: list[str] = field(default_factory=list)  # src, dummies..., tgt
    entry_dy: int = 0
    points: list[tuple[int, int]] = field(default_factory=list)
    label: tuple[int, int, int, int] | None = None


@dataclass
class _LaneGeom:
    id: str
    name: str
    x: int = 0
    y: int = 0
    w: int = 0
    h: int = 0
    nodes: list[str] = field(default_factory=list)  # real (non-dummy) node ids in this lane, in spec order
    content_bottom: int = 0  # bottom of the lane content (back-edge corridors run below it)


@dataclass(frozen=True)
class _LayersParams:
    """Las capas y vecindades que el barrido de barycentros ordena."""

    layers: list[list[str]]
    all_nodes: dict[str, _Node]
    pred: dict[str, list[str]]
    succ: dict[str, list[str]]
    laned: bool


@dataclass(frozen=True)
class _LanedCentersParams:
    """Las capas y vecindades de la colocación Y dentro de cada carril."""

    layers: list[list[str]]
    all_nodes: dict[str, _Node]
    pred: dict[str, list[str]]
    succ: dict[str, list[str]]
    lane_names: list[str]
    center: dict[str, float]


@dataclass(frozen=True)
class _LaneBandsParams:
    """La geometría de columnas y carriles de la que salen las bandas horizontales."""

    nodes: dict[str, _Node]
    all_nodes: dict[str, _Node]
    edges: list[_Edge]
    lane_names: list[str]
    center: dict[str, float]
    col_x: list[int]
    col_w: list[int]
    left: int
    pool: bool
    lane_prefix: str


@dataclass(frozen=True)
class _RouteParams:
    """Los nodos, aristas y columnas del ruteo de segmentos."""

    nodes: dict[str, _Node]
    edges: list[_Edge]
    col_x: list[int]
    col_w: list[int]
    col_gap: list[int]
    lane_geoms: list[_LaneGeom] | None = None


@dataclass
class _Plane:
    """The BPMNDiagram of a collapsed subProcess: its own nodes, edges and layout."""
    id: str
    bpmn_element: str
    nodes: dict[str, _Node] = field(default_factory=dict)
    edges: list[_Edge] = field(default_factory=list)
    lanes: list[str] = field(default_factory=list)  # lane names of this plane, in order (partition order)
    lane_geoms: list[_LaneGeom] = field(default_factory=list)


@dataclass
class _Diagram:
    nodes: dict[str, _Node]
    edges: list[_Edge]
    planes: list[_Plane] = field(default_factory=list)
    lanes: list[str] = field(default_factory=list)  # top-plane lane names (empty: no pool)
    lane_geoms: list[_LaneGeom] = field(default_factory=list)
    pool: tuple[int, int, int, int] | None = None  # (x, y, w, h) of the Participant DI shape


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
        self._uid = BpmnRenderer._make_uid(self.used)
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
            node = BpmnRenderer._step_node(self.uid, step, events=step.kind not in ("start", "end"))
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
        ir = self.ir
        # the top-level start event enters the subProcess when the start step lives inside one
        if ir.start:
            start_level = self.step_level[ir.start]
            start_target = self.group_node[start_level] if start_level else self.node_of[ir.start]
            self.add_edge(None, self.top_start.id, start_target)
            if start_level:
                self.external_in[start_level].append(self.node_of[ir.start])

        for step in ir.steps:
            src_level = self.step_level[step.id]
            outs = list(step.branches.items())
            if step.next:
                outs.append(("", step.next))
            if not outs:  # terminal step: to the process end event, even when it is this step
                outs.append(("", None))
            for label, ref in outs:
                if ref is None and self.top_end is None:
                    continue  # paso terminal sin `end` (un lazo): no hay evento final al que fluir
                if ref is None:
                    tgt, tgt_level = self.top_end.id, None
                else:
                    tgt, tgt_level = self.resolve(ref)
                if src_level == tgt_level:
                    self.add_edge(src_level, self.node_of[step.id], tgt, label)
                elif src_level is None:
                    dest = self.group_node[tgt_level] if tgt_level else tgt
                    self.add_edge(None, self.node_of[step.id], dest, label)
                    if tgt_level:
                        self.external_in[tgt_level].append(tgt)
                else:
                    key = tgt_level if tgt_level is not None else tgt
                    if key not in self.external_out[src_level]:
                        suffix = tgt_level or (self.by_step[ref].id if ref in self.by_step else "fin")
                        end_id = self.uid(f"EndEvent_{_ncname(src_level)}__{_ncname(suffix)}")
                        name = self.target_label(ref, tgt_level) if ref is not None else "fin"
                        short = BpmnRenderer._short(name)
                        lw, lh = _label_block(short, EVENT_LABEL_W)
                        end_node = _Node(end_id, "end", short, w=EVENT, h=EVENT, label_w=lw, label_h=lh)
                        self.level_nodes[src_level][end_id] = end_node
                        self.external_out[src_level][key] = (tgt_level, tgt, end_id)
                    self.add_edge(src_level, self.node_of[step.id],
                                  self.external_out[src_level][key][2], label)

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
                BpmnRenderer._assign_lanes(plane.nodes, plane.edges, lane_of)

    def assign_top_lanes(self) -> list[str]:
        ir = self.ir
        top_lanes: list[str] = []
        for step in ir.steps:
            name = step.partition if step.group is None else self.group_partition(step.group)
            if name and name not in top_lanes:
                top_lanes.append(name)
        mixed = {self.group_node[gid] for gid in ir.groups if self.group_partition(gid) is None
                 and any(s.partition for s in ir.steps if s.group == gid)}
        if top_lanes and not mixed:
            index = {name: i for i, name in enumerate(top_lanes)}

            def top_partition_of(step) -> int | None:
                name = step.partition if step.group is None else self.group_partition(step.group)
                return index.get(name) if name else None

            lane_of_top: dict[str, int | None] = {}
            for step in ir.steps:
                if step.group is None:
                    lane_of_top[self.node_of[step.id]] = index.get(step.partition) if step.partition else None
            for gid, nid in self.group_node.items():
                name = self.group_partition(gid)
                lane_of_top[nid] = index.get(name) if name else None
            if self.top_start is not None and ir.start in self.by_step:
                lane_of_top[self.top_start.id] = top_partition_of(self.by_step[ir.start])
            if self.top_end is not None and ir.end in self.by_step:
                lane_of_top[self.top_end.id] = top_partition_of(self.by_step[ir.end])
            if not BpmnRenderer._assign_lanes(self.top_nodes, self.level_edges[None],
                                              lane_of_top, frozenset(mixed)):
                top_lanes = []
        else:
            top_lanes = []  # a mixed group cannot sit in one top lane: the top plane has no pool
        return top_lanes


class BpmnRenderer:
    """Renders an ActivityIR as BPMN 2.0 XML with diagram interchange (DI).

    Tambien acepta una vista resuelta de sldb (`dict` de `resolve_view`, `diagram_type`
    `activity`): la traduce a la misma estructura de pasos/grupos (`view_activity`)
    y de ahi sigue el mismo layout y la misma salida; los grupos llegan como nodos
    con `tone`/`detail` y la contencion se reconstruye desde `data.group` (declarado
    en `view_activity`)."""

    def render(self, ir) -> str:
        if isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            from specir.visual.renderers.view_activity import activity_from_view

            ir = activity_from_view(ir)
        elif not isinstance(ir, ActivityIR):
            raise RenderError(f"BpmnRenderer cannot render {type(ir).__name__}")
        diagram = self._build(ir)
        diagram.lane_geoms, diagram.pool = self._layout(diagram.nodes, diagram.edges, diagram.lanes, pool=True)
        for plane in diagram.planes:
            suffix = plane.bpmn_element[len("SubProcess_"):] if plane.bpmn_element.startswith("SubProcess_") else "sub"
            plane.lane_geoms, _ = self._layout(plane.nodes, plane.edges, plane.lanes, lane_prefix=f"Lane_{suffix}")
        return self._xml(ir, diagram)

    @staticmethod
    def _assign_lanes(nodes: dict[str, _Node], edges: list[_Edge],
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

    def _build(self, ir: ActivityIR) -> _Diagram:
        if not ir.groups:
            nodes, edges, lanes = self._graph(ir)
            return _Diagram(nodes, edges, lanes=lanes)
        return self._grouped_graph(ir)

    @staticmethod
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

    @staticmethod
    def _short(text: str) -> str:
        text = " ".join((text or "").split())
        return text if len(text) <= SHORT_LABEL else text[:SHORT_LABEL - 1].rstrip() + "…"

    def _grouped_graph(self, ir: ActivityIR) -> _Diagram:
        """Steps in a group become a collapsed subProcess with its own drill-down plane."""
        return _GroupedBuilder(ir).build()

    # ── graph ────────────────────────────────────────────────────────────────

    @staticmethod
    def _make_uid(used: set[str]):
        def uid(base: str) -> str:
            cand, i = base, 2
            while cand in used:
                cand, i = f"{base}_{i}", i + 1
            used.add(cand)
            return cand

        return uid

    @staticmethod
    def _graph_nodes(ir: ActivityIR, uid, own_start: bool, own_end: bool):
        nodes: dict[str, _Node] = {}
        start = None
        if ir.start and not own_start:
            start = _Node(uid(f"StartEvent_{_ncname(ir.start)}"), "start", w=EVENT, h=EVENT)
            nodes[start.id] = start
        by_step: dict[str, str] = {}
        for step in ir.steps:
            node = BpmnRenderer._step_node(uid, step)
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

    @staticmethod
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
            src = by_step[step.id]
            outs = [(label, target(t)) for label, t in step.branches.items()]
            if step.next:
                outs.append(("", target(step.next)))
            if not outs and end_id is not None:  # terminal step: flows to the end event, if there is one
                outs.append(("", end_id))
            for label, tgt in outs:
                pairs.append((src, tgt, label))
        return pairs

    def _graph(self, ir: ActivityIR) -> tuple[dict[str, _Node], list[_Edge], list[str]]:
        uid = self._make_uid(set())
        steps_by_id = {step.id: step for step in ir.steps}
        # un paso `kind: start`/`kind: end` nombrado por start/end es el propio evento
        # (con su rotulo); si no, se genera el evento inicial/final, como en spec2viz
        own_start = ir.start is not None and steps_by_id.get(ir.start) is not None and steps_by_id[ir.start].kind == "start"
        own_end = ir.end is not None and steps_by_id.get(ir.end) is not None and steps_by_id[ir.end].kind == "end"
        nodes, by_step, start, end, end_id = self._graph_nodes(ir, uid, own_start, own_end)
        pairs = self._graph_pairs(ir, by_step, start, end_id)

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
        lanes = list(dict.fromkeys(step.partition for step in ir.steps if step.partition))
        if lanes:
            index = {name: i for i, name in enumerate(lanes)}
            lane_of = {by_step[s.id]: (index[s.partition] if s.partition else None) for s in ir.steps}
            self._assign_lanes(nodes, edges, lane_of)
        return nodes, edges, lanes

    # ── layout ───────────────────────────────────────────────────────────────

    @staticmethod
    def _layout_out_in(nodes: dict[str, _Node], edges: list[_Edge]):
        real = list(nodes)
        out: dict[str, list[_Edge]] = {n: [] for n in real}
        in_count = {n: 0 for n in real}
        for e in edges:
            out[e.src].append(e)
            in_count[e.tgt] += 1
        for nid, node in nodes.items():
            # a step that many flows enter grows so that each arrow keeps its own entry point
            if node.kind in ("task", "subprocess") and in_count[nid] > 1:
                node.h = max(node.h, (in_count[nid] - 1) * ENTRY_STEP + 36)
        return real, out

    @staticmethod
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

    @staticmethod
    def _layout_ranks(real: list[str], nodes: dict[str, _Node], edges: list[_Edge],
                      out: dict[str, list[_Edge]], order: list[str]) -> None:
        # longest-path ranks on the DAG (Kahn's order)
        fwd = [e for e in edges if not e.back]
        indeg = {n: 0 for n in real}
        for e in fwd:
            indeg[e.tgt] += 1
        queue = [n for n in order if indeg[n] == 0]
        rank = {n: 0 for n in real}
        while queue:
            n = queue.pop(0)
            for e in out[n]:
                if e.back:
                    continue
                rank[e.tgt] = max(rank[e.tgt], rank[n] + 1)
                indeg[e.tgt] -= 1
                if indeg[e.tgt] == 0:
                    queue.append(e.tgt)
        ends = [n for n in real if nodes[n].kind == "end"]
        if ends:
            last = max(rank.values()) if len(real) > 1 else 0
            for end_id in ends:
                rank[end_id] = last
            if any(rank[n] == last for n in real if nodes[n].kind != "end"):
                for end_id in ends:
                    rank[end_id] = last + 1
        for n in real:
            nodes[n].rank = rank[n]

    @staticmethod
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

    @staticmethod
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

    @staticmethod
    def _slot_head(n: _Node) -> float:  # slot top -> center
        return n.top_h + n.h / 2

    @staticmethod
    def _slot_gap(a: _Node, b: _Node) -> int:
        return DUMMY_GAP if (a.kind == "dummy" and b.kind == "dummy") else NODE_GAP

    @classmethod
    def _slot_offsets(cls, layer: list[str], all_nodes: dict[str, _Node]) -> list[float]:
        offs, acc = [], 0.0
        for i, nid in enumerate(layer):
            if i:
                a, b = all_nodes[layer[i - 1]], all_nodes[nid]
                acc += a.h / 2 + a.bottom_h + cls._slot_gap(a, b) + cls._slot_head(b)
            offs.append(acc)
        return offs

    @staticmethod
    def _median(vals: list[float]) -> float:
        vals = sorted(vals)
        m = len(vals) // 2
        return vals[m] if len(vals) % 2 else (vals[m - 1] + vals[m]) / 2

    @classmethod
    def _place_layer(cls, layer: list[str], all_nodes: dict[str, _Node],
                     center: dict[str, float], neighbors) -> None:
        offs = cls._slot_offsets(layer, all_nodes)
        z = []
        for nid, off in zip(layer, offs):
            nb = [center[m] for m in neighbors(nid)]
            z.append((cls._median(nb) if nb else center[nid]) - off)
        blocks: list[list[float]] = []  # pool adjacent violators: non-decreasing fit of z
        for v in z:
            blocks.append([v, 1])
            while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
                s_, c_ = blocks.pop()
                blocks[-1][0] += s_
                blocks[-1][1] += c_
        fit = [b[0] / b[1] for b in blocks for _ in range(int(b[1]))]
        for nid, f, off in zip(layer, fit, offs):
            center[nid] = f + off

    @staticmethod
    def _both_neighbors(n: str, all_nodes: dict[str, _Node],
                        pred: dict[str, list[str]], succ: dict[str, list[str]]) -> list[str]:
        # a long edge stays straight: its slots follow the neighbor slot of the same edge
        if all_nodes[n].kind == "dummy":
            for m in pred[n] + succ[n]:
                if all_nodes[m].kind == "dummy":
                    return [m]
        return pred[n] + succ[n]

    @classmethod
    def _layout_sweep(cls, params: _LayersParams, down: bool) -> None:
        layers, all_nodes, pred, succ, laned = params.layers, params.all_nodes, params.pred, params.succ, params.laned
        rng = range(1, len(layers)) if down else range(len(layers) - 2, -1, -1)
        for r in rng:
            ref = layers[r - 1] if down else layers[r + 1]
            pos = {n: i for i, n in enumerate(ref)}
            cur = {n: i for i, n in enumerate(layers[r])}

            def bary(n: str) -> float:
                nb = [pos[m] for m in (pred[n] if down else succ[n]) if m in pos]
                return sum(nb) / len(nb) if nb else float(cur[n])

            if laned:
                layers[r].sort(key=lambda n: (all_nodes[n].lane, bary(n), cur[n]))
            else:
                layers[r].sort(key=lambda n: (bary(n), cur[n]))

    @classmethod
    def _layout_layers(cls, all_nodes: dict[str, _Node], edges: list[_Edge],
                       order: list[str], laned: bool):
        # order inside each rank: discovery order, then barycenter sweeps
        disc = {n: i for i, n in enumerate(order)}
        pred: dict[str, list[str]] = {n: [] for n in all_nodes}
        succ: dict[str, list[str]] = {n: [] for n in all_nodes}
        for e in edges:
            if e.back:
                continue
            for a, b in zip(e.chain, e.chain[1:]):
                succ[a].append(b)
                pred[b].append(a)
        max_rank = max(n.rank for n in all_nodes.values())
        layers: list[list[str]] = [[] for _ in range(max_rank + 1)]
        # dummies are discovered right after their edge's source
        dkey: dict[str, float] = {}
        for e in edges:
            for j, d in enumerate(e.chain[1:-1]):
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
            cls._layout_sweep(sweep, True)
            cls._layout_sweep(sweep, False)
        cls._layout_sweep(sweep, True)
        return layers, pred, succ

    @staticmethod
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

    @classmethod
    def _layout_place_unlaned(cls, layers: list[list[str]], all_nodes: dict[str, _Node],
                              pred: dict[str, list[str]], succ: dict[str, list[str]],
                              center: dict[str, float]) -> None:
        for _ in range(6):
            for layer in layers[1:]:
                cls._place_layer(layer, all_nodes, center, lambda n: pred[n])
            for layer in reversed(layers[:-1]):
                cls._place_layer(layer, all_nodes, center, lambda n: succ[n])
        for _ in range(2):
            for layer in layers:
                cls._place_layer(layer, all_nodes, center,
                                 lambda n: cls._both_neighbors(n, all_nodes, pred, succ))
        shift = MARGIN - min(center[n] - cls._slot_head(all_nodes[n]) for n in all_nodes)
        for nid, node in all_nodes.items():
            node.y = int(round(center[nid] + shift - node.h / 2))

    @classmethod
    def _layout_place_laned_centers(cls, params: _LanedCentersParams) -> None:
        layers, all_nodes, pred, succ, lane_names, center = (params.layers, params.all_nodes, params.pred,
            params.succ, params.lane_names, params.center)
        # y per lane: each band stacks its own ranks, pulled only toward same-lane neighbors,
        # so every shape stays inside its lane band
        for lane in range(len(lane_names)):
            sublayers = [[n for n in layer if all_nodes[n].lane == lane] for layer in layers]
            for layer in sublayers:
                for nid, off in zip(layer, cls._slot_offsets(layer, all_nodes)):
                    center[nid] = off
            pred_same = {n: [m for m in pred[n] if all_nodes[m].lane == lane] for n in all_nodes}
            succ_same = {n: [m for m in succ[n] if all_nodes[m].lane == lane] for n in all_nodes}

            def both_lane(n: str, _p=pred_same, _s=succ_same) -> list[str]:
                return cls._both_neighbors(n, all_nodes, _p, _s)

            for _ in range(6):
                for layer in sublayers[1:]:
                    if layer:
                        cls._place_layer(layer, all_nodes, center, lambda n, _p=pred_same: _p[n])
                for layer in reversed(sublayers[:-1]):
                    if layer:
                        cls._place_layer(layer, all_nodes, center, lambda n, _s=succ_same: _s[n])
            for _ in range(2):
                for layer in sublayers:
                    if layer:
                        cls._place_layer(layer, all_nodes, center, both_lane)

    @classmethod
    def _layout_lane_bands(cls, params: _LaneBandsParams):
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
                lo = min(center[n] - cls._slot_head(all_nodes[n]) for n in members)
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

    @staticmethod
    def _layout_straight_flows(all_nodes: dict[str, _Node], nodes: dict[str, _Node],
                               edges: list[_Edge], layers: list[list[str]]) -> None:
        # a long flow runs straight at its source height when that corridor of its lane is free
        for e in edges:
            if e.back or len(e.chain) <= 2:
                continue
            src, tgt = nodes[e.src], nodes[e.tgt]
            candidates = [src.cy]
            if tgt.lane == src.lane:
                ty = tgt.cy + max(-(tgt.h // 2) + 6, min(tgt.h // 2 - 6, e.entry_dy))
                candidates.append(ty)
            for y in candidates:
                def free(d: str, _y=y, _lane=src.lane) -> bool:
                    for m in layers[all_nodes[d].rank]:
                        if m == d or all_nodes[m].lane != _lane:
                            continue
                        o = all_nodes[m]
                        if o.kind == "dummy":
                            if m not in e.chain and abs(o.y - _y) < 12:
                                return False
                        elif o.y - o.top_h - 6 <= _y <= o.y + o.h + o.bottom_h + 6:
                            return False
                    return True
                dummy_ids = e.chain[1:-1]
                if all(free(d) for d in dummy_ids):
                    for d in dummy_ids:
                        all_nodes[d].y = y
                    break

    def _layout(self, nodes: dict[str, _Node], edges: list[_Edge], lane_names: list[str] | None = None,
                pool: bool = False, lane_prefix: str = "Lane") -> tuple[list[_LaneGeom], tuple[int, int, int, int] | None]:
        laned = bool(lane_names)
        if not laned:
            for node in nodes.values():
                node.lane = 0
        real, out = self._layout_out_in(nodes, edges)
        order = self._layout_dfs_order(real, out)
        self._layout_ranks(real, nodes, edges, out, order)

        all_nodes: dict[str, _Node] = dict(nodes)
        self._layout_dummies(nodes, edges, all_nodes)
        self._layout_entry_dy(nodes, edges)

        layers, pred, succ = self._layout_layers(all_nodes, edges, order, laned)
        col_w, col_gap, col_x, left = self._layout_columns(layers, all_nodes, edges, laned, pool)

        # y: each rank starts stacked, then every slot is pulled toward the median of its neighbors
        # in the next/previous rank; the order and minimum gaps hold (isotonic regression per rank)
        center: dict[str, float] = {}
        for layer in layers:
            for nid, off in zip(layer, self._slot_offsets(layer, all_nodes)):
                center[nid] = off

        lane_geoms: list[_LaneGeom] = []
        pool_rect = None
        if not laned:
            self._layout_place_unlaned(layers, all_nodes, pred, succ, center)
        else:
            self._layout_place_laned_centers(_LanedCentersParams(layers, all_nodes, pred, succ, lane_names, center))
            lane_geoms, pool_rect = self._layout_lane_bands(
                _LaneBandsParams(nodes, all_nodes, edges, lane_names, center, col_x, col_w, left, pool, lane_prefix))
            self._layout_straight_flows(all_nodes, nodes, edges, layers)
        for r, layer in enumerate(layers):
            for nid in layer:
                node = all_nodes[nid]
                node.x = col_x[r] + (col_w[r] - node.w) // 2
        self._route(_RouteParams(all_nodes, edges, col_x, col_w, col_gap, lane_geoms))
        return lane_geoms, pool_rect

    @staticmethod
    def _station_y(nodes: dict[str, _Node], e: _Edge, i: int) -> int:
        n = nodes[e.chain[i]]
        if n.kind == "dummy":
            return n.y
        if i == len(e.chain) - 1:
            return n.cy + max(-(n.h // 2) + 6, min(n.h // 2 - 6, e.entry_dy))
        return n.cy

    @classmethod
    def _route_lane_x(cls, nodes: dict[str, _Node], edges: list[_Edge], col_x: list[int],
                      col_w: list[int], col_gap: list[int]) -> dict[tuple[int, tuple], int]:
        lanes: dict[int, dict[tuple, int]] = {}
        for e in edges:
            if e.back:
                continue
            for i in range(len(e.chain) - 1):
                a = nodes[e.chain[i]]
                ya, yb = cls._station_y(nodes, e, i), cls._station_y(nodes, e, i + 1)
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

    @classmethod
    def _route_forward(cls, nodes: dict[str, _Node], edges: list[_Edge], col_x: list[int],
                       col_w: list[int], lane_x: dict[tuple[int, tuple], int]) -> None:
        for e in edges:
            if e.back:
                continue
            src, tgt = nodes[e.src], nodes[e.tgt]
            pts = [(src.x + src.w, src.cy)]
            label_seg = None
            for i in range(len(e.chain) - 1):
                a, b = nodes[e.chain[i]], nodes[e.chain[i + 1]]
                ya, yb = cls._station_y(nodes, e, i), cls._station_y(nodes, e, i + 1)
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

    @staticmethod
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

    def _route(self, params: _RouteParams) -> None:
        nodes, edges, col_x, col_w, col_gap, lane_geoms = (params.nodes, params.edges, params.col_x,
            params.col_w, params.col_gap, params.lane_geoms)
        # hops in each gap that change height get a vertical lane: fan-outs near the source column,
        # fan-ins near the target column
        lane_x = self._route_lane_x(nodes, edges, col_x, col_w, col_gap)
        self._route_forward(nodes, edges, col_x, col_w, lane_x)
        self._route_back(nodes, edges, lane_geoms)

    # ── xml ──────────────────────────────────────────────────────────────────

    def _xml(self, ir: ActivityIR, diagram: _Diagram) -> str:
        for prefix, uri in NAMESPACES.items():
            ET.register_namespace(prefix, uri)
        pid = "Process_1"
        defs = ET.Element(_q("bpmn", "definitions"), {
            "id": "Definitions_1",
            "targetNamespace": "http://specir/bpmn",
            "exporter": "specir",
        })
        laned_top = bool(diagram.lanes)
        if laned_top:
            collab = ET.SubElement(defs, _q("bpmn", "collaboration"), {"id": "Collaboration_1"})
            participant = {"id": "Participant_1", "processRef": pid}
            if ir.title:
                participant["name"] = ir.title
            ET.SubElement(collab, _q("bpmn", "participant"), participant)
        proc = ET.SubElement(defs, _q("bpmn", "process"), {"id": pid, "name": ir.title, "isExecutable": "false"})
        tags = {
            "start": "startEvent", "end": "endEvent", "task": "task", "event": "intermediateCatchEvent",
            "gateway": "exclusiveGateway", "subprocess": "subProcess",
        }

        def emit_lane_set(parent: ET.Element, geoms: list[_LaneGeom]) -> None:
            if not geoms:
                return
            lane_set = ET.SubElement(parent, _q("bpmn", "laneSet"), {"id": f"{geoms[0].id.rsplit('_', 1)[0]}Set"})
            for geom in geoms:
                lane_el = ET.SubElement(lane_set, _q("bpmn", "lane"), {"id": geom.id, "name": geom.name})
                for nid in geom.nodes:
                    ET.SubElement(lane_el, _q("bpmn", "flowNodeRef")).text = nid
        planes_by_element = {plane.bpmn_element: plane for plane in diagram.planes}

        def indexes(nodes: dict[str, _Node], edges: list[_Edge]):
            incoming: dict[str, list[str]] = {n: [] for n in nodes}
            outgoing: dict[str, list[str]] = {n: [] for n in nodes}
            for e in edges:
                outgoing[e.src].append(e.id)
                incoming[e.tgt].append(e.id)
            return incoming, outgoing

        def annotation_ids(n: _Node) -> tuple[str, str]:
            # from the node id (uid-made unique), not the raw step id: TextAnnotation_<step>
            base = n.id.split("_", 1)[1] if "_" in n.id else n.id
            return f"TextAnnotation_{base}", f"Association_{base}"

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

        def emit_element(parent: ET.Element, n: _Node, incoming, outgoing) -> None:
            attrs = {"id": n.id}
            if n.name:
                attrs["name"] = n.name
            el = ET.SubElement(parent, _q("bpmn", n.tag or tags[n.kind]), attrs)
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
            if n.kind == "subprocess":
                plane = planes_by_element[n.id]
                emit_lane_set(el, plane.lane_geoms)
                inner_in, inner_out = indexes(plane.nodes, plane.edges)
                for child in plane.nodes.values():
                    emit_element(el, child, inner_in, inner_out)
                emit_flows(el, plane.edges)
                emit_annotations(el, plane.nodes)

        emit_lane_set(proc, diagram.lane_geoms)
        top_in, top_out = indexes(diagram.nodes, diagram.edges)
        for n in diagram.nodes.values():
            emit_element(proc, n, top_in, top_out)
        emit_flows(proc, diagram.edges)
        emit_annotations(proc, diagram.nodes)

        def emit_shapes(plane_el: ET.Element, nodes: dict[str, _Node], edges: list[_Edge],
                        geoms: list[_LaneGeom] | None = None,
                        pool_rect: tuple[int, int, int, int] | None = None) -> None:
            if pool_rect is not None:
                shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"),
                                      {"id": "Participant_1_di", "bpmnElement": "Participant_1", "isHorizontal": "true"})
                _bounds(shape, *pool_rect)
            for geom in geoms or []:
                shape = ET.SubElement(plane_el, _q("bpmndi", "BPMNShape"),
                                      {"id": f"{geom.id}_di", "bpmnElement": geom.id, "isHorizontal": "true"})
                _bounds(shape, geom.x, geom.y, geom.w, geom.h)
            gateway_border = {n.id: _tone_colors(n)[1] for n in nodes.values() if n.kind == "gateway"}
            for n in nodes.values():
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
            for e in edges:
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
            for n in nodes.values():
                box = n.note_box()
                if not box:
                    continue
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

        top_diagram = ET.SubElement(defs, _q("bpmndi", "BPMNDiagram"), {"id": "BPMNDiagram_1"})
        top_plane = ET.SubElement(top_diagram, _q("bpmndi", "BPMNPlane"),
                                  {"id": "BPMNPlane_1", "bpmnElement": "Collaboration_1" if laned_top else pid})
        emit_shapes(top_plane, diagram.nodes, diagram.edges, diagram.lane_geoms,
                    diagram.pool if laned_top else None)

        for plane in diagram.planes:
            suffix = plane.id[len("BPMNPlane_"):]
            sub_diagram = ET.SubElement(defs, _q("bpmndi", "BPMNDiagram"),
                                        {"id": f"BPMNDiagram_{suffix}"})
            sub_plane = ET.SubElement(sub_diagram, _q("bpmndi", "BPMNPlane"),
                                      {"id": plane.id, "bpmnElement": plane.bpmn_element})
            emit_shapes(sub_plane, plane.nodes, plane.edges, plane.lane_geoms)

        ET.indent(defs, space="  ")
        body = ET.tostring(defs, encoding="unicode")
        return '<?xml version="1.0" encoding="UTF-8"?>\n' + body + "\n"


def _tone_colors(node: "_Node") -> tuple[str | None, str | None]:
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
    ET.SubElement(parent, _q("dc", "Bounds"), {"x": str(int(x)), "y": str(int(y)), "width": str(int(w)), "height": str(int(h))})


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


def provenance_comment(text: str) -> str:
    """`text` as an XML comment (`--` is not allowed inside one)."""
    return "<!-- " + text.replace("--", "- -") + " -->\n"


def with_xml_provenance(xml: str, header: str) -> str:
    """The XML with a provenance comment right after its declaration."""
    decl, sep, rest = xml.partition("\n")
    if not decl.startswith("<?xml"):
        return provenance_comment(header) + xml
    return decl + sep + provenance_comment(header) + rest


__all__ = ["BpmnRenderer", "with_xml_provenance", "NAMESPACES", "BPMN_NS"]
