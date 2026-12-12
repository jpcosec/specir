"""PlantUML desde la vista resuelta de sldb (`view_to_plantuml`), sobre specs reales
sincronizados con `SpecSync` y resueltos con `sldb.api.notations.resolve_view` — el mismo
camino que `test_render_cases.resolved_view` usa para `view_to_mermaid`.

La aceptacion es la de la tarea: el texto es PlantUML valido en forma y nombra los nodos y
relaciones del diagrama, no una salida byte a byte igual a la del renderer de IR.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import sldb.api as sldb_api
from sldb.api.notations import SpecSync, resolve_view
from specir.own_notations import default_notation_for_spec

from specir.visual.renderers.plantuml import PlantUMLRenderer
from specir.visual.renderers.view_plantuml import view_to_plantuml

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"


def resolved_view(tmp_path: Path, spec: Path) -> dict:
    root = tmp_path / "scratch"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(spec, root / "docs" / spec.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=default_notation_for_spec(copy))
    return resolve_view(root / ".sldb", report.spec_id)


def test_plantuml_from_view_component_names_nodes_kinds_and_edges(tmp_path):
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "component.kinds.yml"))
    assert out.startswith("@startuml") and out.endswith("@enduml")
    assert 'component "API" as api' in out
    assert 'database "Store" as db' in out  # kind database, fill resuelto incluido abajo
    assert "#ffeecc" in out  # el fill (tema claro) que la vista ya resolvio para db
    assert "web --> api : calls" in out
    assert "api --> db : reads" in out


def test_plantuml_from_view_state_marks_initial_and_composes_transitions(tmp_path):
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "state.quotation.yml"))
    assert "[*] --> browsing" in out
    assert "browsing --> client_selected : select_client" in out
    assert "client_selected --> completed : complete [all validations passed]" in out
    assert "__any_state" not in out  # la vista de un SpecDoc no tiene origen anonimo


def test_plantuml_from_view_deployment_nests_and_marks_deploy(tmp_path):
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "deployment.nested.yml"))
    assert 'node "VPC" as vpc {' in out
    assert 'node "ECS cluster" as cluster {' in out
    assert 'artifact "api service" as api_service' in out
    assert "edge --> cluster : HTTPS" in out
    assert "api_image ..> cluster : «deploy»" in out
    assert "api_image ..> api_service : «manifest»" in out


def test_plantuml_from_view_sequence_names_participants_and_messages(tmp_path):
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "sequence.create-quotation.yml"))
    assert "actor User" in out
    assert "participant QuotationFlow" in out
    assert "User -> QuotationFlow: open quotation flow" in out
    assert "QuotationFlow -> Store: load catalog" in out


def test_plantuml_renderer_accepts_a_resolved_view_dict(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "component.kinds.yml")
    assert PlantUMLRenderer().render(view) == view_to_plantuml(view)


def test_plantuml_from_view_refuses_types_the_view_does_not_cover(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "class.packages.yml")
    with pytest.raises(ValueError, match="class.*no PlantUML-from-view"):
        view_to_plantuml(view)
    with pytest.raises(ValueError, match="diagram_type ''"):
        view_to_plantuml({"nodes": [], "links": []})
