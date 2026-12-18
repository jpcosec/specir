"""PlantUML desde la vista resuelta de sldb (`view_to_plantuml`), sobre specs reales
sincronizados con `SpecSync` y resueltos con `sldb.api.resolve_view` — el mismo
camino que `test_render_cases.resolved_view` usa para `view_to_mermaid`.

La aceptacion es la de la tarea: el texto es PlantUML valido en forma y nombra los nodos y
relaciones del diagrama, no una salida byte a byte igual a la del renderer de IR.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import sldb.api as sldb_api
from sldb.api import resolve_view
from sldb.api import SpecSync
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


def _synthetic_boundary_view() -> dict:
    # spec sintetico: boundary con contains, style.kinds neutral (fill/stroke) e ids con
    # guion y con punto, que PlantUML no acepta en un alias
    def node(element, label, kind, fill=None, stroke=None):
        style = {}
        if fill:
            style["fill"] = {"light": fill, "dark": fill}
        if stroke:
            style["stroke"] = {"light": stroke, "dark": stroke}
        return {"doc": f"st/SpecNodeDoc/synthetic.{element}", "element": element, "label": label, "kind": kind, "style": style}

    zona = node("ZONA-afuera", "Zona Afuera", "zona", "#aabbcc", "#112233")
    dentro = node("dentro", "Dentro", "core", "#ddeeff", "#445566")
    otro = node("otro.malo", "Otro", "core", "#ffeecc")
    externo = node("externo", "Externo", "core", "#ddeeff", "#445566")
    borde = node("borde", "Borde", "core", stroke="#445566")  # solo stroke, sin fill
    return {
        "diagram_type": "component",
        "nodes": [zona, dentro, otro, externo, borde],
        "links": [
            {"source": zona["doc"], "target": dentro["doc"], "draw": "nest", "relation": "contains"},
            {"source": zona["doc"], "target": otro["doc"], "draw": "nest", "relation": "contains"},
            {"source": externo["doc"], "target": dentro["doc"], "draw": "line", "relation": "calls", "label": "llama"},
        ],
    }


def test_plantuml_from_view_boundary_hyphen_ids_and_neutral_colors():
    out = view_to_plantuml(_synthetic_boundary_view())
    # alias sanitizados (el rotulo conserva el texto original) y cada miembro una sola vez
    assert 'package "Zona Afuera" as ZONA_afuera <<zona>>' in out
    assert "as ZONA-afuera" not in out and "ZONA-afuera -->" not in out
    assert "as otro.malo" not in out and 'component "Otro" as otro_malo' in out
    assert out.count('"Dentro"') == 1 and out.count("ZONA_afuera") >= 1
    dentro_line = next(line for line in out.splitlines() if '"Dentro"' in line)
    assert dentro_line.startswith("  ")  # indentado: dentro del package
    assert "externo --> dentro : llama" in out
    # fill como fondo y stroke como borde en la misma declaracion (`#fondo;line:borde`),
    # la forma que PlantUML acepta en un elemento; tema claro
    assert '#aabbcc;line:112233' in out
    assert '#ddeeff;line:445566' in out
    assert '##112233' not in out and '##445566' not in out
    assert '#transparent;line:445566' in out  # solo stroke: fondo transparente, borde declarado


def test_plantuml_from_view_component_label_with_colon_and_commas_inside_package(tmp_path):
    # spec sintetico (component.render-fixes): etiqueta larga con dos puntos y comas dentro
    # de un package, con fill y stroke de style.kinds; el .puml cita el rotulo entre comillas
    # y declara fondo y borde en la forma que PlantUML acepta (`#fondo;line:borde`)
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "component.render-fixes.yml"))
    assert 'package "Servicio" as paquete <<servicio>> {' in out
    assert '  component "Motor: reglas, avisos y cola" as motor <<core>> #e6edf3;line:445566' in out
    assert '##445566' not in out
    assert "motor --> externo : calls" in out


def test_plantuml_from_view_refuses_types_the_view_does_not_cover(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "matrix.quotation-view.yml")
    with pytest.raises(ValueError, match="component_view_matrix.*no PlantUML-from-view"):
        view_to_plantuml(view)
    with pytest.raises(ValueError, match="diagram_type ''"):
        view_to_plantuml({"nodes": [], "links": []})
