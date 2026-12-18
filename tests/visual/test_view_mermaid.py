"""Mermaid desde la vista resuelta de sldb (`view_to_mermaid`), sobre specs reales
sincronizados con `SpecSync` y resueltos con `sldb.api.resolve_view` — el mismo
camino que `test_view_plantuml` usa para PlantUML.

A diferencia del primer `view_to_mermaid` (solo flowchart de layout `graph`), la vista cubre
ahora los cuatro tipos migrados: `component` y `deployment` siguen como flowchart,
`state` sale como `stateDiagram-v2` y `sequence` como `sequenceDiagram`. La aceptacion es
la de la tarea: el texto es valido en forma y nombra los nodos y relaciones del diagrama,
no una salida byte a byte igual a la del renderer de IR. `class`/`activity`/`matrix` quedan
sobre la IR en `render_to_file` (la matriz, de layout `grid`, sigue rechazada aqui).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import sldb.api as sldb_api
from sldb.api import resolve_view
from sldb.api import SpecSync
from specir.own_notations import default_notation_for_spec

from specir.visual.lint_mermaid import lint_mermaid
from specir.visual.renderers.mermaid import MermaidRenderer
from specir.visual.renderers.view_mermaid import view_to_mermaid

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"


def resolved_view(tmp_path: Path, spec: Path) -> dict:
    root = tmp_path / "scratch"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(spec, root / "docs" / spec.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=default_notation_for_spec(copy))
    return resolve_view(root / ".sldb", report.spec_id)


def test_mermaid_from_view_component_names_nodes_and_edges(tmp_path):
    out = view_to_mermaid(resolved_view(tmp_path, FIXTURES / "component.kinds.yml"))
    assert "flowchart TD" in out
    assert '["API"]' in out and '["Store"]' in out and '["Web"]' in out
    assert '-->|"calls"|' in out and '-->|"reads"|' in out
    assert "#ffeecc" in out  # el fill que la vista ya resolvio para la database


def test_mermaid_from_view_component_uses_font_declared_in_style_kinds(tmp_path):
    # spec sintetico (component.render-fixes): el kind core declara font oscuro sobre relleno
    # claro; el color de texto del style es ese font, no el ink fijo del tema (que en dark es
    # #e6edf3, igual al fill: texto blanco sobre fondo claro)
    view = resolved_view(tmp_path, FIXTURES / "component.render-fixes.yml")
    out = view_to_mermaid(view)
    assert "fill:#e6edf3,stroke:#445566,color:#1a2b3c" in out
    assert "color:#e6edf3" not in out
    assert "color:#1a2b3c" in view_to_mermaid(view, theme="light")


def test_mermaid_from_view_without_font_keeps_theme_ink():
    # sin font en la vista resuelta, el texto sigue siendo el ink por defecto del tema
    view = {
        "diagram_type": "component",
        "nodes": [{"doc": "st/SpecNodeDoc/x.solo", "element": "solo", "label": "Solo", "kind": "core",
                   "style": {"fill": {"light": "#aabbcc", "dark": "#aabbcc"}}}],
        "links": [],
    }
    assert "fill:#aabbcc,color:#e6edf3" in view_to_mermaid(view)  # dark: ink de la paleta default
    assert "fill:#aabbcc,color:#1f2328" in view_to_mermaid(view, theme="light")


def test_mermaid_from_view_deployment_nests_and_names_relations(tmp_path):
    out = view_to_mermaid(resolved_view(tmp_path, FIXTURES / "deployment.nested.yml"))
    assert "flowchart LR" in out
    assert "subgraph" in out and "VPC" in out and "ECS cluster" in out and "api service" in out
    assert '«deploy»' in out and '«manifest»' in out and '"HTTPS"' in out


def test_mermaid_from_view_state_is_a_state_diagram_with_initial(tmp_path):
    out = view_to_mermaid(resolved_view(tmp_path, FIXTURES / "state.quotation.yml"))
    assert out.startswith("stateDiagram-v2")
    assert 'state "Browsing" as browsing' in out
    assert "[*] --> browsing" in out
    assert "browsing --> client_selected : select_client" in out
    assert "client_selected --> completed : complete [all validations passed]" in out
    assert lint_mermaid(out) == []


def test_mermaid_from_view_sequence_names_participants_and_messages(tmp_path):
    out = view_to_mermaid(resolved_view(tmp_path, FIXTURES / "sequence.create-quotation.yml"))
    assert out.startswith("sequenceDiagram")
    assert "actor User" in out
    assert "participant QuotationFlow" in out
    assert "participant Store" in out
    assert "User->>QuotationFlow: open quotation flow" in out
    assert "QuotationFlow->>Store: load catalog" in out
    assert lint_mermaid(out) == []


def test_mermaid_renderer_accepts_a_resolved_view_dict(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "sequence.create-quotation.yml")
    assert MermaidRenderer().render(view) == view_to_mermaid(view)


def test_mermaid_from_view_refuses_the_matrix_grid(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "matrix.quotation-view.yml")
    with pytest.raises(ValueError, match="not a graph"):
        view_to_mermaid(view)
