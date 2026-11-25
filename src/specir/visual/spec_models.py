"""The spec models of the eight diagram types, owned by specIR (`specir.visual.diagram_specs`).

The models, their loading (`load_spec`) and their validation (`validate_spec`) moved here from sldb
(decided 2026-11-25: sldb keeps the mechanism, specIR the content). IR12 adds the union of the eight
types (`AnyDiagram`), `DiagramType` and the catalog envelope (`DiagramStoreEnvelope`), which the JSON
Schema export needs."""

from __future__ import annotations

from pathlib import Path

from specir.visual.diagram_specs import (
    ActivityDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
)
from specir.visual.diagram_specs.base import BaseDiagram, DiagramType
from specir.visual.diagram_specs.catalog import DiagramStoreEnvelope
from specir.visual.diagram_specs.loader import AnyDiagram, load
from specir.visual.diagram_specs.reflection import EnforcementArtifact, EnforcementFact
from specir.visual.diagram_specs.validator import validate


def load_spec(path: str | Path) -> BaseDiagram:
    """The per-type model of a YAML spec (`ParseError` if it cannot be read or breaks the schema)."""
    return load(path)


def validate_spec(model: BaseDiagram) -> None:
    """The semantic validation of a loaded spec (`ValidationError` and its subclasses)."""
    validate(model)


#: The eight diagram spec models, in the order spec2viz's `compile_ir` dispatched them.
SPEC_MODELS = (
    ClassDiagram, SequenceDiagram, StateDiagram, ComponentDiagram,
    ActivityDiagram, DeploymentDiagram, MatrixDiagram, ReflectionDiagram,
)

__all__ = [
    "ActivityDiagram", "AnyDiagram", "BaseDiagram", "DiagramStoreEnvelope", "DiagramType", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram",
    "EnforcementArtifact", "EnforcementFact", "MatrixDiagram", "ReflectionDiagram", "SPEC_MODELS",
    "SequenceDiagram", "StateDiagram", "load_spec", "validate_spec",
]
