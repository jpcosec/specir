"""`activity_diagram`."""

from __future__ import annotations

from typing import Literal
from pydantic import Field

from specir.visual.diagram_specs.activity.activity_data import ActivityData
from specir.visual.diagram_specs.base.base_diagram import BaseDiagram
from specir.visual.notation_style import DiagramType


class ActivityDiagram(BaseDiagram):
    type: Literal[DiagramType.activity] = Field(
        default=DiagramType.activity,
        description="Discriminator for activity diagram specs.",
    )
    data: ActivityData = Field(description="Activity-specific steps and control flow.")
