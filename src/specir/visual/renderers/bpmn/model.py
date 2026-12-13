"""Datos del layout BPMN: nodos, aristas, carriles, planos y parametros."""
from __future__ import annotations

from dataclasses import dataclass, field

from specir.visual.renderers.bpmn.constants import NOTE_GAP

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

