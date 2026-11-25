"""`deployment_diagram`."""

from __future__ import annotations

from typing import Literal
from pydantic import Field

from specir.visual.diagram_specs.base.base_diagram import BaseDiagram
from specir.visual.diagram_specs.deployment.deployment_data import DeploymentData
from specir.visual.notation_style import DiagramType


class DeploymentDiagram(BaseDiagram):
    type: Literal[DiagramType.deployment] = Field(
        default=DiagramType.deployment,
        description="Discriminator for deployment diagram specs.",
    )
    data: DeploymentData = Field(
        description="Deployment-specific nodes, artifacts, and connections."
    )
