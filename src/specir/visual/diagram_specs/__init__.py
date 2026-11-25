"""Modelos de spec por tipo de diagrama, con su carga y su validación (migrados de spec2viz)."""

from specir.visual.diagram_specs.activity import ActivityDiagram
from specir.visual.diagram_specs.class_diagram import ClassDiagram
from specir.visual.diagram_specs.component import ComponentDiagram
from specir.visual.diagram_specs.deployment import DeploymentDiagram
from specir.visual.diagram_specs.matrix import MatrixDiagram
from specir.visual.diagram_specs.reflection import ReflectionDiagram
from specir.visual.diagram_specs.sequence import SequenceDiagram
from specir.visual.diagram_specs.state import StateDiagram

__all__ = ["ActivityDiagram", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram", "MatrixDiagram", "ReflectionDiagram", "SequenceDiagram", "StateDiagram"]
