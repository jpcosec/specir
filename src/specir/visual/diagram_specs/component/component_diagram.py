"""`component_diagram`."""

from __future__ import annotations

from typing import Literal
from pydantic import Field

from specir.visual.diagram_specs.base.base_diagram import BaseDiagram
from specir.visual.diagram_specs.component.component_data import ComponentData
from specir.visual.notation_style import DiagramType


class ComponentDiagram(BaseDiagram):
    type: Literal[DiagramType.component] = Field(
        default=DiagramType.component,
        description="Discriminator for component diagram specs.",
    )
    data: ComponentData = Field(
        description="Component-specific nodes and relationships."
    )
