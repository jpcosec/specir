"""D2 desde la vista resuelta de sldb (`view_to_d2`), sobre specs reales sincronizados con
`SpecSync` y resueltos con `sldb.api.resolve_view` — el mismo camino que
`test_view_plantuml`/`test_view_mermaid`.

La aceptacion es la de la tarea: el texto es D2 valido en forma y nombra los nodos y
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

from specir.visual.renderers.d2 import D2Renderer
from specir.visual.renderers.view_d2 import view_to_d2

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"


def resolved_view(tmp_path: Path, spec: Path) -> dict:
    root = tmp_path / "scratch"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(spec, root / "docs" / spec.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=default_notation_for_spec(copy))
    return resolve_view(root / ".sldb", report.spec_id)


def test_d2_from_view_component_names_nodes_and_edges(tmp_path):
    out = view_to_d2(resolved_view(tmp_path, FIXTURES / "component.kinds.yml"))
    assert out.startswith("direction: right")
    assert 'api: "API"' in out and 'db: "Store"' in out and 'web: "Web"' in out
    assert 'web -> api: "calls"' in out
    assert 'api -> db: "reads"' in out


def test_d2_from_view_state_marks_initial_and_composes_transitions(tmp_path):
    out = view_to_d2(resolved_view(tmp_path, FIXTURES / "state.quotation.yml"))
    assert 'browsing: "Browsing"' in out
    assert "__initial_browsing.shape: circle" in out
    assert "__initial_browsing -> browsing" in out
    assert 'browsing -> client_selected: "select_client"' in out
    assert 'client_selected -> completed: "complete [all validations passed]"' in out
    assert "__any_state" not in out  # la vista de un SpecDoc no tiene origen anonimo


def test_d2_from_view_deployment_nests_by_path_and_dashes_deploy(tmp_path):
    out = view_to_d2(resolved_view(tmp_path, FIXTURES / "deployment.nested.yml"))
    assert 'vpc: "«network» VPC"' in out
    assert 'vpc.subnet.cluster.api_service: "«container» api service"' in out
    assert 'edge -> vpc.subnet.cluster: "HTTPS"' in out
    assert 'api_image -> vpc.subnet.cluster: "«deploy»" {style.stroke-dash: 3}' in out
    assert 'api_image -> vpc.subnet.cluster.api_service: "«manifest»" {style.stroke-dash: 3}' in out


def test_d2_from_view_sequence_names_participants_and_messages(tmp_path):
    out = view_to_d2(resolved_view(tmp_path, FIXTURES / "sequence.create-quotation.yml"))
    assert 'User: "User"' in out and 'QuotationFlow: "QuotationFlow"' in out
    assert 'User -> QuotationFlow: "open quotation flow"' in out
    assert 'QuotationFlow -> Store: "load catalog"' in out


def test_d2_renderer_accepts_a_resolved_view_dict(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "component.kinds.yml")
    assert D2Renderer().render(view) == view_to_d2(view)


def _synthetic_boundary_view() -> dict:
    # spec sintetico: boundary con contains, style.kinds neutral (fill/stroke) e id con guion
    def node(element, label, kind, fill=None, stroke=None):
        style = {}
        if fill:
            style["fill"] = {"light": fill, "dark": fill}
        if stroke:
            style["stroke"] = {"light": stroke, "dark": stroke}
        return {"doc": f"st/SpecNodeDoc/synthetic.{element}", "element": element, "label": label, "kind": kind, "style": style}

    zona = node("ZONA-afuera", "Zona Afuera", "zona", "#aabbcc", "#112233")
    dentro = node("dentro", "Dentro", "core", "#ddeeff", "#445566")
    externo = node("externo", "Externo", "core", "#ddeeff", "#445566")
    return {
        "diagram_type": "component",
        "nodes": [zona, dentro, externo],
        "links": [
            {"source": zona["doc"], "target": dentro["doc"], "draw": "nest", "relation": "contains"},
            {"source": externo["doc"], "target": dentro["doc"], "draw": "line", "relation": "calls", "label": "llama"},
        ],
    }


def test_d2_from_view_boundary_member_once_inside_with_neutral_colors():
    out = view_to_d2(_synthetic_boundary_view())
    # cada miembro una sola vez, dentro de su contenedor; la flecha va a la ruta anidada
    assert out.count('"Dentro"') == 1
    assert 'ZONA-afuera.dentro: "Dentro"' in out
    assert '\ndentro: "Dentro"' not in out
    assert 'externo -> ZONA-afuera.dentro: "llama"' in out
    # colores neutrales de style.kinds (fill/stroke ya resueltos en la vista)
    assert 'ZONA-afuera.style.fill: "#aabbcc"' in out
    assert 'ZONA-afuera.style.stroke: "#112233"' in out
    assert 'ZONA-afuera.dentro.style.fill: "#ddeeff"' in out
    assert 'ZONA-afuera.dentro.style.stroke: "#445566"' in out


def test_d2_from_view_refuses_types_the_view_does_not_cover(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "matrix.quotation-view.yml")
    with pytest.raises(ValueError, match="component_view_matrix.*no D2-from-view"):
        view_to_d2(view)
    with pytest.raises(ValueError, match="diagram_type ''"):
        view_to_d2({"nodes": [], "links": []})
