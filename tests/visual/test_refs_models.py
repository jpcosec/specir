"""The model and schema cases of spec2viz's `tests/test_refs.py` (SV-I03, IR13), ported against sldb's
spec models (D3) and specIR's schema export, without a wrapper.

The resolution cases of that file are in sldb (`tests/matching/test_matching_refs.py`, D4), the store
discovery and the import rule in `tests/test_imports.py`."""

from __future__ import annotations

import inspect
import json
import typing

import pytest
import sldb.api as api
from pydantic import BaseModel

from specir.visual import json_schema


def _models_under(diagram) -> dict[str, type[BaseModel]]:
    def _types(annotation):
        args = typing.get_args(annotation)
        return [annotation] if not args else [part for arg in args for part in _types(arg)]

    found: dict[str, type[BaseModel]] = {}
    pending = [diagram]
    while pending:
        model = pending.pop()
        if model.__name__ in found or not issubclass(model, BaseModel):
            continue
        found[model.__name__] = model
        for field in model.model_fields.values():
            pending.extend(part for part in _types(field.annotation) if inspect.isclass(part) and issubclass(part, BaseModel))
    return found


_MODELS = {}
for _diagram in (
    api.ActivityDiagram, api.ClassDiagram, api.ComponentDiagram,
    api.DeploymentDiagram, api.SequenceDiagram, api.StateDiagram,
):
    _MODELS.update(_models_under(_diagram))

StepModel = _MODELS["StepModel"]
ClassDefinition = _MODELS["ClassDefinition"]
NodeModel = _MODELS["NodeModel"]
ArtifactModel = _MODELS["ArtifactModel"]
DeploymentNodeModel = _MODELS["DeploymentNodeModel"]
ParticipantModel = _MODELS["ParticipantModel"]
StateData = _MODELS["StateData"]


@pytest.mark.parametrize("model", [NodeModel, DeploymentNodeModel, ArtifactModel, StepModel, ClassDefinition, ParticipantModel])
def test_models_accept_refs(model):
    assert model.model_fields["refs"].default_factory() == []
    kwargs = {"id": "p"} if model is ParticipantModel else {"label": "L"} if model is StepModel else {}
    assert model(**kwargs, refs=["st/TaskDoc/task-x", "desk:st/AtomDoc/atom-y"]).refs == ["st/TaskDoc/task-x", "desk:st/AtomDoc/atom-y"]


@pytest.mark.parametrize("bad", ["sin-modelo", "Model:", ":name", "a b:c", "Model:na me"])
def test_refs_without_model_part_are_rejected(bad):
    with pytest.raises(Exception):
        NodeModel(refs=[bad])


def test_state_model_and_schema_expose_refs():
    data = StateData(entity="E", initial="a", states=[{"id": "a", "label": "A", "refs": ["st/TaskDoc/t"]}], transitions=[])
    assert data.states[0].refs == ["st/TaskDoc/t"]
    assert "refs" in json.dumps(json_schema("state"))
