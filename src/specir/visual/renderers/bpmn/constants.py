"""Constantes del renderer BPMN: namespaces, tags y geometria (px)."""
from __future__ import annotations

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
