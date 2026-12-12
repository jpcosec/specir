"""The spec models of the eight diagram types, taken from SLDB (D3), never defined here.

The models, their loading and their validation live in sldb and reach specIR only through
`sldb.api.notations` (`load_spec`, `validate_spec` and the model classes, including the union of
the eight types `AnyDiagram`, `DiagramType`, `BaseDiagram`, `EnforcementArtifact`,
`EnforcementFact` and the catalog envelope `DiagramStoreEnvelope` that the JSON Schema export
needs). Nothing here imports `sldb.models.notation`.

Decisión (mover las clases a specIR): no se mueven. Son el contenido tipado que la unión
`AnyDiagram` de `load_spec`/`validate_spec` despacha en sldb.api; copiarlas crearía tipos
paralelos incompatibles con ese mecanismo, que sigue en sldb. Lo que sí es contenido de
specIR y se muda son las ocho notaciones YAML, sembradas por `specir.install`."""

from __future__ import annotations

from sldb.api.notations import (
    ActivityDiagram,
    AnyDiagram,
    BaseDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    DiagramStoreEnvelope,
    DiagramType,
    EnforcementArtifact,
    EnforcementFact,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
    load_spec,
    validate_spec,
)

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
