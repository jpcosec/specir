"""`class_diagram`."""

from __future__ import annotations

from typing import Literal
from pydantic import ConfigDict

from specir.visual.diagram_specs.base.base_diagram import BaseDiagram
from specir.visual.diagram_specs.class_diagram.class_data import ClassData
from specir.visual.notation_style import DiagramType


class ClassDiagram(BaseDiagram):
    model_config = ConfigDict(extra="forbid")
    type: Literal[DiagramType.class_] = DiagramType.class_
    data: ClassData
