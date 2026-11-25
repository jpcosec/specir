"""`AnyDiagram`: la unión de los ocho tipos, discriminada por `type`, y su adaptador."""

from __future__ import annotations

from typing import Annotated, Union

from pydantic import Field, TypeAdapter

from specir.visual.diagram_specs.activity import ActivityDiagram
from specir.visual.diagram_specs.class_diagram import ClassDiagram
from specir.visual.diagram_specs.component import ComponentDiagram
from specir.visual.diagram_specs.deployment import DeploymentDiagram
from specir.visual.diagram_specs.matrix import MatrixDiagram
from specir.visual.diagram_specs.reflection import ReflectionDiagram
from specir.visual.diagram_specs.sequence import SequenceDiagram
from specir.visual.diagram_specs.state import StateDiagram
from specir.visual.notation_style import DiagramType

AnyDiagram = Annotated[
    Union[
        ClassDiagram,
        SequenceDiagram, StateDiagram, ComponentDiagram,
        ActivityDiagram, DeploymentDiagram, MatrixDiagram,
        ReflectionDiagram,
    ],
    Field(discriminator="type"),
]

ADAPTER: TypeAdapter[AnyDiagram] = TypeAdapter(AnyDiagram)
VALID_TYPES = {t.value for t in DiagramType}
