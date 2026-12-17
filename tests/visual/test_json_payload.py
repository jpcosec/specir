"""El payload `json` se despacha por tipo de diagrama (dict), sin cadena de isinstance,
y la salida por tipo conserva las claves historicas de cada spec."""
import ast
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest
from sldb.api import (
    ActivityDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
    load_spec,
    validate_spec,
)

import specir.visual.render_file as render_file
from specir.visual.exceptions import RenderError

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz"
EXAMPLES = FIXTURES / "examples"

#: un spec valido por tipo y las claves de nivel superior de su payload `json`.
CASES = {
    ClassDiagram: (FIXTURES / "tests/fixtures/class.packages.yml", {"title", "direction", "classes", "relations", "packages", "style_kinds"}),
    SequenceDiagram: (FIXTURES / "tests/fixtures/sequence.create-quotation.yml", {"title", "participants", "messages"}),
    StateDiagram: (FIXTURES / "tests/fixtures/state.quotation.yml", {"title", "entity", "initial", "states", "transitions"}),
    ComponentDiagram: (FIXTURES / "tests/fixtures/component.kinds.yml", {"title", "nodes", "edges", "style_kinds"}),
    DeploymentDiagram: (FIXTURES / "tests/fixtures/deployment.nested.yml", {"title", "nodes", "artifacts", "connections", "style_kinds"}),
    ActivityDiagram: (FIXTURES / "tests/fixtures/activity.groups.yml", {"title", "start", "steps", "end", "style_kinds", "groups"}),
    MatrixDiagram: (FIXTURES / "tests/fixtures/matrix.quotation-view.yml", {"title", "stages", "rows", "spans"}),
    ReflectionDiagram: (EXAMPLES / "reflection/canonical.yml", {"fingerprint", "facts"}),
}


def test_json_payload_dispatches_by_diagram_type():
    assert set(render_file._JSON_PAYLOAD) == set(CASES)
    assert all(callable(builder) for builder in render_file._JSON_PAYLOAD.values())
    tree = ast.parse(inspect.getsource(render_file._json_payload))
    isinstance_calls = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "isinstance"
    ]
    assert not isinstance_calls


@pytest.mark.parametrize(("diagram_cls", "spec_and_keys"), CASES.items(), ids=lambda value: value[0].name if isinstance(value, tuple) else value.__name__)
def test_json_payload_keys_per_diagram_type(diagram_cls, spec_and_keys):
    spec, keys = spec_and_keys
    diagram = load_spec(spec)
    validate_spec(diagram)
    assert isinstance(diagram, diagram_cls)
    assert set(render_file._json_payload(diagram)) == keys


def test_json_payload_unknown_diagram_type_raises():
    with pytest.raises(RenderError, match="No JSON payload"):
        render_file._json_payload(SimpleNamespace(type="rings", title="T"))
