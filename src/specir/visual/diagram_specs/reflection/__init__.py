"""Modelos de spec del tipo `reflection`."""

from specir.visual.diagram_specs.reflection.semantic_metadata import SemanticMetadata
from specir.visual.diagram_specs.reflection.reflection_node import ReflectionNode
from specir.visual.diagram_specs.reflection.reflection_edge import ReflectionEdge
from specir.visual.diagram_specs.reflection.reflection_ir import ReflectionIR
from specir.visual.diagram_specs.reflection.enforcement_fact import EnforcementFact
from specir.visual.diagram_specs.reflection.enforcement_artifact import EnforcementArtifact
from specir.visual.diagram_specs.reflection.reflection_diagram import ReflectionDiagram

__all__ = ["SemanticMetadata", "ReflectionNode", "ReflectionEdge", "ReflectionIR", "EnforcementFact", "EnforcementArtifact", "ReflectionDiagram"]
