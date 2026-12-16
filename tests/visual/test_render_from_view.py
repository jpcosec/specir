"""`render_to_file` (y por el CLI, que pasa por el) lee la vista resuelta de sldb para
`component`, `state`, `deployment`, `sequence`, `class` y `activity` con
`plantuml`/`mermaid`/`d2`, para la matriz con `vega` y para `activity` con `bpmn`.

La aceptacion: el archivo escrito es el texto del renderer-de-vista sobre la vista que
`SpecSync`+`resolve_view` resuelven del mismo spec (con su cabecera de procedencia), nombra
nodos y relaciones, y los tipos no cubiertos siguen saliendo de la IR.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import sldb.api as sldb_api
from sldb.api import resolve_view
from sldb.api import SpecSync
from specir.own_notations import default_notation_for_spec

from specir.visual.render_file import render_to_file, with_provenance
from specir.visual.renderers.view_d2 import view_to_d2
from specir.visual.renderers.view_mermaid import view_to_mermaid, view_to_mermaid_class
from specir.visual.renderers.view_plantuml import view_to_plantuml
from specir.visual.renderers.view_vega import view_to_vega

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"
_VIEW = {"plantuml": view_to_plantuml, "mermaid": view_to_mermaid, "d2": view_to_d2}


def resolved_view(tmp_path: Path, spec: Path) -> dict:
    root = tmp_path / "scratch"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(spec, root / "docs" / spec.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=default_notation_for_spec(copy))
    return resolve_view(root / ".sldb", report.spec_id)


def _rendered(tmp_path: Path, fixture: str, renderer: str) -> str:
    spec = FIXTURES / fixture
    return render_to_file(spec, out=tmp_path, renderer=renderer).read_text(encoding="utf-8")


def test_render_to_file_component_mermaid_comes_from_the_view(tmp_path):
    spec = FIXTURES / "component.kinds.yml"
    text = _rendered(tmp_path, spec.name, "mermaid")
    expected = with_provenance("mermaid", spec, view_to_mermaid(resolved_view(tmp_path, spec)))
    assert text == expected
    assert '["API"]' in text and '-->|"calls"|' in text


def test_render_to_file_state_plantuml_comes_from_the_view(tmp_path):
    spec = FIXTURES / "state.quotation.yml"
    text = _rendered(tmp_path, spec.name, "plantuml")
    expected = with_provenance("plantuml", spec, view_to_plantuml(resolved_view(tmp_path, spec)))
    assert text == expected
    assert "[*] --> browsing" in text


def test_render_to_file_deployment_d2_comes_from_the_view(tmp_path):
    spec = FIXTURES / "deployment.nested.yml"
    text = _rendered(tmp_path, spec.name, "d2")
    expected = with_provenance("d2", spec, view_to_d2(resolved_view(tmp_path, spec)))
    assert text == expected
    assert 'vpc.subnet.cluster.api_service: "«container» api service"' in text


def test_render_to_file_sequence_mermaid_comes_from_the_view(tmp_path):
    spec = FIXTURES / "sequence.create-quotation.yml"
    text = _rendered(tmp_path, spec.name, "mermaid")
    expected = with_provenance("mermaid", spec, view_to_mermaid(resolved_view(tmp_path, spec)))
    assert text == expected
    assert "sequenceDiagram" in text and "User->>QuotationFlow: open quotation flow" in text


def test_render_to_file_default_renderer_also_uses_the_view(tmp_path):
    # sin renderer explicito: el default de component es mermaid y debe salir de la vista
    text = _rendered(tmp_path, "component.kinds.yml", "mermaid")
    default = render_to_file(FIXTURES / "component.kinds.yml", out=tmp_path / "o").read_text(encoding="utf-8")
    assert default == text


def test_render_to_file_class_comes_from_the_view(tmp_path):
    # el mermaid de clase es el classDiagram de la vista, no el flowchart generico
    # del catalogo ni el de la IR (con la direction LR del spec, que la vista trae)
    spec = FIXTURES / "class.packages.yml"
    text = _rendered(tmp_path, spec.name, "mermaid")
    expected = with_provenance("mermaid", spec, view_to_mermaid_class(resolved_view(tmp_path, spec)))
    assert text == expected
    assert "classDiagram" in text and "flowchart" not in text and "direction LR" in text


def test_render_to_file_activity_comes_from_the_view(tmp_path):
    spec = FIXTURES / "activity.validation.yml"
    text = _rendered(tmp_path, spec.name, "plantuml")
    expected = with_provenance("plantuml", spec, view_to_plantuml(resolved_view(tmp_path, spec)))
    assert text == expected
    assert "@startuml" in text and "start" in text  # recorrido de actividad desde la vista


def test_render_to_file_matrix_vega_comes_from_the_view(tmp_path):
    import json as _json

    spec = FIXTURES / "matrix.quotation-view.yml"
    text = _rendered(tmp_path, spec.name, "vega")
    assert _json.loads(text) == view_to_vega(resolved_view(tmp_path, spec))


def test_render_to_file_bpmn_comes_from_the_view(tmp_path):
    from specir.visual.render_file import provenance_text
    from specir.visual.renderers.bpmn import BpmnRenderer, with_xml_provenance
    from specir.visual.renderers.view_activity import activity_from_view

    spec = FIXTURES / "activity.groups.yml"
    out = render_to_file(spec, out=tmp_path, renderer="bpmn")
    view = resolved_view(tmp_path, spec)
    expected = with_xml_provenance(BpmnRenderer().render(view), provenance_text(spec))
    assert out.read_text(encoding="utf-8") == expected
    assert "SubProcess_admission" in expected
    assert activity_from_view(view).groups["admission"].tone == "info"
