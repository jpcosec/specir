"""Renderers of specIR's visual layer: `tests/test_renderers.py` of spec2viz (revision 2de1056) ported
case by case, over the same fixtures (`fixtures/spec2viz/`), loading with sldb (`load_spec`, D3) and
rendering the resolved view with specIR. The drawing of a transition without a source state is in
`test_render_projections.py`."""

import pytest
from pathlib import Path

from sldb.api.notations import load_spec as load

from specir.visual.render_file import _resolved_view
from specir.visual.renderers import render
from specir.visual.renderers.plantuml import PlantUMLRenderer
from specir.visual.renderers.vega import VegaRenderer
from specir.visual.renderers.mermaid import MermaidRenderer
from specir.visual.renderers.d2 import D2Renderer
from specir.visual.renderers import JsonRenderer
from specir.visual.exceptions import RenderError
CORPUS = Path(__file__).resolve().parent / "fixtures" / "spec2viz"
FIXTURES = CORPUS / "tests" / "fixtures"
EXAMPLES = CORPUS / "examples"


def _view(name):
    return _resolved_view(FIXTURES / name)


def _view_of(tmp_path, spec: dict):
    import yaml
    from sldb.api.notations import validate_spec

    path = tmp_path / "spec.yml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    validate_spec(load(path))
    return _resolved_view(path)


# ── PlantUML ──────────────────────────────────────────────────────────────────


def test_sequence_puml():
    out = PlantUMLRenderer().render(_view("sequence.create-quotation.yml"))
    assert "@startuml" in out and "@enduml" in out
    assert "actor User" in out
    assert "User -> QuotationFlow" in out


def test_state_puml():
    out = PlantUMLRenderer().render(_view("state.quotation.yml"))
    assert "[*] --> browsing" in out
    assert "select_client" in out
    assert "all validations passed" in out


def test_component_puml():
    out = PlantUMLRenderer().render(_view("component.quotation.yml"))
    assert "@startuml" in out and "@enduml" in out
    assert "QuotationFlow" in out
    assert 'rectangle "Store" as Store <<boundary>>' in out


def test_component_puml_styled_spec_renders():
    out = PlantUMLRenderer().render(_view("component.styled.yml"))
    assert "App" in out and "Boundary" in out


def test_activity_puml():
    out = PlantUMLRenderer().render(_view("activity.validation.yml"))
    assert "start" in out and "stop" in out
    assert "Load basket" in out
    assert "if (" in out


def test_activity_complex_puml():
    out = PlantUMLRenderer().render(_view("activity.complex.yml"))
    assert out.count("if (") == 2
    assert "Load data" in out
    assert "Save result" in out
    assert "Show auth error" in out
    assert "Show data error" in out


def test_activity_complex_mermaid():
    out = MermaidRenderer().render(_view("activity.complex.yml"))
    assert out.count("{") == 2
    assert "Load data" in out
    assert "Save result" in out
    assert "Show auth error" in out
    assert "Show data error" in out


def test_deployment_puml():
    out = PlantUMLRenderer().render(_view("deployment.runtime.yml"))
    assert "Browser" in out
    assert "HTTPS" in out


# ── Vega ──────────────────────────────────────────────────────────────────────


def test_vega_schema():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    assert spec["$schema"].startswith("https://vega.github.io/schema/vega/")


def test_vega_data_sections():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    names = {d["name"] for d in spec["data"]}
    assert {"stages", "rows", "spans", "stageBoundaries"} <= names


def test_vega_stages():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    stages = next(d for d in spec["data"] if d["name"] == "stages")["values"]
    assert [s["id"] for s in stages] == [
        "browse",
        "client",
        "basket",
        "validation",
        "completed",
    ]


def test_vega_spans():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    spans = next(d for d in spec["data"] if d["name"] == "spans")["values"]
    qf = next(s for s in spans if s["component"] == "QuotationFlow")
    assert qf["start"] == 0 and qf["end"] == 5


def test_vega_rows():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    rows = next(d for d in spec["data"] if d["name"] == "rows")["values"]
    ids = [r["id"] for r in rows]
    assert "QuotationFlow" in ids
    depths = {r["id"]: r["depth"] for r in rows}
    assert depths["QuotationFlow"] == 0
    assert depths["BasketItem"] > depths["Basket"]


def test_vega_signals():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    names = {s["name"] for s in spec["signals"]}
    assert {"left", "top", "cellWidth", "rowHeight", "barPadding"} <= names


def test_vega_scales():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    assert any(s["name"] == "kindColor" for s in spec["scales"])


def test_vega_marks_types():
    spec = VegaRenderer().render(_view("matrix.quotation-view.yml"))
    types = {m["type"] for m in spec["marks"]}
    assert {"text", "rect", "rule"} <= types


def test_vega_rejects_wrong_diagram_type():
    ir = _view("sequence.create-quotation.yml")
    with pytest.raises(RenderError):
        VegaRenderer().render(ir)


def test_plantuml_rejects_matrix():
    ir = _view("matrix.quotation-view.yml")
    with pytest.raises(ValueError, match="no PlantUML-from-view"):
        PlantUMLRenderer().render(ir)


def test_mermaid_rejects_matrix():
    ir = _view("matrix.quotation-view.yml")
    with pytest.raises(ValueError, match="not a graph"):
        MermaidRenderer().render(ir)


# ── Mermaid ───────────────────────────────────────────────────────────────────


def test_mermaid_sequence():
    out = MermaidRenderer().render(_view("sequence.create-quotation.yml"))
    assert "sequenceDiagram" in out
    assert "User" in out


def test_mermaid_state():
    out = MermaidRenderer().render(_view("state.quotation.yml"))
    assert "stateDiagram-v2" in out
    assert "[*] --> browsing" in out


def test_mermaid_component():
    out = MermaidRenderer().render(_view("component.quotation.yml"))
    assert "flowchart TD" in out and "layout: elk" in out
    assert "QuotationFlow" in out


def test_mermaid_activity():
    out = MermaidRenderer().render(_view("activity.validation.yml"))
    assert "flowchart TD" in out
    assert "Load basket" in out


def test_mermaid_deployment():
    out = MermaidRenderer().render(_view("deployment.runtime.yml"))
    assert "flowchart LR" in out and "layout: elk" in out
    assert "Browser" in out
    assert "HTTPS" in out


# ── D2 / HTML / JSON ──────────────────────────────────────────────────────────


def test_d2_sequence():
    out = D2Renderer().render(_view("sequence.create-quotation.yml"))
    assert "direction: right" in out
    assert 'User -> QuotationFlow: "open quotation flow"' in out


def test_d2_state():
    out = D2Renderer().render(_view("state.quotation.yml"))
    assert 'browsing -> client_selected: "select_client"' in out


def test_d2_component():
    out = D2Renderer().render(_view("component.quotation.yml"))
    assert 'QuotationFlow: "QuotationFlow"' in out
    assert 'QuotationFlow -> Store: "reads_writes reads/writes"' in out


def test_d2_activity():
    out = D2Renderer().render(_view("activity.validation.yml"))
    assert "__start: Start" in out
    assert "check_validity.shape: diamond" in out
    assert "__end: End" in out


def test_d2_deployment():
    out = D2Renderer().render(_view("deployment.runtime.yml"))
    assert 'browser.quotation_ui: "«frontend» Quotation UI"' in out
    # las aristas usan la ruta del contenedor; un id suelto haria que d2 creara otro elemento
    assert 'browser.quotation_ui -> app_server.quotation_api: "HTTPS"' in out


def test_d2_and_mermaid_deployment_without_protocol(tmp_path):
    view = _view_of(tmp_path, {
        "id": "runtime", "title": "runtime", "type": "deployment", "version": "1",
        "data": {
            "nodes": {"a": {"label": "A", "kind": "server"}, "b": {"label": "B", "kind": "server"}},
            "connections": [{"from": "a", "to": "b"}],
        },
    })
    assert "a -> b" in D2Renderer().render(view)
    assert "n0 --- n1" in MermaidRenderer().render(view)


def test_d2_rejects_matrix():
    with pytest.raises(ValueError, match="no D2-from-view"):
        D2Renderer().render(_view("matrix.quotation-view.yml"))


def test_plantuml_sequence_message_group(tmp_path):
    view = _view_of(tmp_path, {
        "id": "sq", "title": "Test", "type": "sequence", "version": "1",
        "data": {
            "participants": [{"id": "A"}, {"id": "B"}],
            "messages": [
                {"from": "A", "to": "B", "message": "hello", "condition": "cond1", "group": "g1"},
                {"from": "B", "to": "A", "message": "world", "condition": "cond2"},
            ],
        },
    })
    out = PlantUMLRenderer().render(view)
    assert "group g1" in out
    assert "end" in out  # group close
    assert out.count("group g1") == 1  # group appears only once for first message
    assert "A -> B: hello" in out and "B -> A: world" in out


def test_plantuml_state_transition_with_action(tmp_path):
    view = _view_of(tmp_path, {
        "id": "st", "title": "Test", "type": "state", "version": "1",
        "data": {
            "entity": "Order", "initial": "open",
            "states": [{"id": "open", "label": "Open"}, {"id": "closed", "label": "Closed"}],
            "transitions": [{"from": "open", "to": "closed", "event": "finish", "action": "doSomething"}],
        },
    })
    out = PlantUMLRenderer().render(view)
    assert " / doSomething" in out


def test_plantuml_activity_broken_chain():
    view = {
        "diagram_type": "activity", "title": "Test",
        "nodes": [
            {"doc": "SpecNodeDoc:t.__initial", "element": "__initial", "label": "", "data": {"initial": True}},
            {"doc": "SpecNodeDoc:t.step1", "element": "step1", "label": "Step 1", "title": "Step 1",
             "kind": "action", "data": {"next": "missing"}},
            {"doc": "SpecNodeDoc:t.end", "element": "end", "label": "", "data": {"final": True}},
        ],
        "links": [{"source": "SpecNodeDoc:t.__initial", "target": "SpecNodeDoc:t.step1", "relation": "next"}],
    }
    out = PlantUMLRenderer().render(view)
    assert "@startuml" in out
    assert "start" in out
    assert "stop" in out
    assert ":Step 1;" in out  # Should not crash on missing step


def test_plantuml_activity_decision_branches(tmp_path):
    view = _view_of(tmp_path, {
        "id": "act", "title": "Test", "type": "activity", "version": "1",
        "data": {
            "start": "decide", "end": "end",
            "steps": {
                "decide": {"label": "Decide?", "kind": "decision", "branches": {"yes": "yes_step", "no": "no_step"}},
                "yes_step": {"label": "Yes", "next": "end"},
                "no_step": {"label": "No", "next": "end"},
            },
        },
    })
    out = PlantUMLRenderer().render(view)
    assert "if (Decide??) then (yes)" in out or "if (Decide?) then (yes)" in out
    assert "else (no)" in out
    assert "endif" in out


def test_activity_loop_without_start_or_end_renders_in_all_formats(tmp_path):
    # Un lazo no tiene entrada ni salida unicas: sldb acepta la spec sin `start` ni
    # `end`; los cuatro renderers omiten los nodos inicial y final en vez de
    # dibujarlos con un destino vacio.
    from specir.visual.renderers.bpmn import BpmnRenderer

    view = _view_of(tmp_path, {
        "id": "activity.loop", "title": "Loop", "type": "activity", "version": "1",
        "data": {"steps": {
            "a": {"label": "A", "next": "b"},
            "b": {"label": "B", "next": "a"},
        }},
    })

    mermaid_out = MermaidRenderer().render(view)
    assert "__start" not in mermaid_out and "__end" not in mermaid_out
    assert "a --> b" in mermaid_out and "b --> a" in mermaid_out

    d2_out = D2Renderer().render(view)
    assert "__start" not in d2_out and "__end" not in d2_out
    assert "a -> b" in d2_out and "b -> a" in d2_out

    plantuml_out = PlantUMLRenderer().render(view)
    plantuml_lines = plantuml_out.splitlines()
    assert "start" not in plantuml_lines and "stop" not in plantuml_lines
    assert ":A;" in plantuml_out and ":B;" in plantuml_out

    bpmn_out = BpmnRenderer().render(view)
    assert "startEvent" not in bpmn_out and "endEvent" not in bpmn_out
    assert 'id="Task_a"' in bpmn_out and 'id="Task_b"' in bpmn_out
    assert 'sourceRef="Task_a" targetRef="Task_b"' in bpmn_out
    assert 'sourceRef="Task_b" targetRef="Task_a"' in bpmn_out


def test_activity_named_start_end_steps_are_the_events_in_all_formats(tmp_path):
    # Un paso `kind: start`/`kind: end` nombrado por start/end es el propio evento: sin
    # __start/__end sinteticos y con forma de evento, como en spec2viz. Si start/end no
    # nombran pasos de ese tipo, el nodo sintetico sigue (test_d2_activity y otros).
    from specir.visual.renderers.bpmn import BpmnRenderer

    view = _view_of(tmp_path, {
        "id": "act", "title": "T", "type": "activity", "version": "1",
        "data": {
            "start": "inicio", "end": "fin",
            "steps": {
                "inicio": {"label": "Inicio", "kind": "start", "next": "trabaja"},
                "trabaja": {"label": "Trabaja", "next": "fin"},
                "fin": {"label": "Fin", "kind": "end"},
            },
        },
    })

    mermaid_out = MermaidRenderer().render(view)
    assert "__start" not in mermaid_out and "__end" not in mermaid_out
    assert 'inicio(["Inicio"])' in mermaid_out and 'fin(["Fin"])' in mermaid_out
    assert 'trabaja["Trabaja"]' in mermaid_out and "trabaja --> fin" in mermaid_out

    d2_out = D2Renderer().render(view)
    assert "__start" not in d2_out and "__end" not in d2_out
    assert "inicio.shape: circle" in d2_out and "fin.shape: circle" in d2_out
    assert "inicio -> trabaja" in d2_out and "trabaja -> fin" in d2_out

    plantuml_out = PlantUMLRenderer().render(view)
    plantuml_lines = plantuml_out.splitlines()
    assert plantuml_lines.count("start") == 1 and plantuml_lines.count("stop") == 1
    assert ":Inicio;" not in plantuml_out and ":Fin;" not in plantuml_out
    assert ":Trabaja;" in plantuml_out

    bpmn_out = BpmnRenderer().render(view)
    assert '<bpmn:startEvent id="StartEvent_inicio" name="Inicio">' in bpmn_out
    assert '<bpmn:endEvent id="EndEvent_fin" name="Fin">' in bpmn_out
    assert "Task_inicio" not in bpmn_out and "Task_fin" not in bpmn_out
    assert 'sourceRef="StartEvent_inicio" targetRef="Task_trabaja"' in bpmn_out
    assert 'sourceRef="Task_trabaja" targetRef="EndEvent_fin"' in bpmn_out


def test_json_renderer_handles_model_and_plain_dict():
    from sldb.api.notations import EnforcementArtifact, EnforcementFact

    artifact = EnforcementArtifact(
        fingerprint="abc",
        facts=[EnforcementFact(source="a", target="b", relation="uses", context={})],
    )
    model_payload = JsonRenderer().render(artifact)
    plain_payload = JsonRenderer().render({"ok": True})
    assert model_payload == {"fingerprint": "abc", "facts": [{"source": "a", "target": "b", "relation": "uses", "context": {}}]}
    assert plain_payload == {"ok": True}


# ── Mermaid linter ─────────────────────────────────────────────────


def test_mermaid_return_arrow_is_valid_and_lints_clean():
    from specir.visual.lint_mermaid import lint_mermaid

    out = MermaidRenderer().render(_view("sequence.create-quotation.yml"))
    assert "<<--" not in out  # invalid mermaid must never be emitted
    assert lint_mermaid(out) == []


def test_linter_flags_invalid_return_arrow():
    from specir.visual.lint_mermaid import lint_mermaid

    bad = "sequenceDiagram\n    A<<--B: reply"
    problems = lint_mermaid(bad)
    assert any("<<--" in p or "invalid sequence arrow" in p for p in problems)


def test_linter_flags_raw_angle_brackets():
    from specir.visual.lint_mermaid import lint_mermaid

    bad = "sequenceDiagram\n    A->>B: GET path?x=<id>"
    assert lint_mermaid(bad, check_html=True)
    assert lint_mermaid(bad, check_html=False) == []


def test_render_to_file_sanitizes_mermaid_messages(tmp_path):
    from specir.visual.render_file import render_to_file

    spec = tmp_path / "s.yml"
    spec.write_text(
        'id: s\ntitle: S\ntype: sequence\nversion: "0.1"\n'
        "data:\n  participants:\n    - id: A\n      kind: actor\n"
        "    - id: B\n      kind: component\n"
        "  messages:\n    - from: A\n      to: B\n      message: get <id> now\n"
    )
    out = render_to_file(spec, out=tmp_path, renderer="mermaid")
    text = out.read_text(encoding="utf-8")
    assert "#lt;id#gt;" in text


# ── Dispatch ──────────────────────────────────────────────────────────────────


def test_render_dispatch_plantuml():
    out = render(_view("sequence.create-quotation.yml"))
    assert isinstance(out, str) and "@startuml" in out


def test_render_dispatch_vega():
    out = render(_view("matrix.quotation-view.yml"))
    assert isinstance(out, dict) and "$schema" in out


def test_render_dispatch_override():
    out = render(_view("sequence.create-quotation.yml"), renderer="mermaid")
    assert "sequenceDiagram" in out


def test_render_dispatch_unknown_renderer():
    with pytest.raises(RenderError):
        render(_view("sequence.create-quotation.yml"), renderer="nope")


def test_render_dispatch_without_default_renderer():
    class UnknownSource:
        pass

    with pytest.raises(RenderError):
        render(UnknownSource())


def test_sequence_consecutive_group_renders_as_one_block(tmp_path):
    view = _view_of(tmp_path, {
        "id": "sq", "title": "Test", "type": "sequence", "version": "1",
        "data": {
            "participants": [{"id": "A"}, {"id": "B"}, {"id": "C"}],
            "messages": [
                {"from": "A", "to": "B", "message": "one", "group": "g"},
                {"from": "A", "to": "C", "message": "two", "group": "g"},
                {"from": "B", "to": "C", "message": "three", "condition": "c"},
            ],
        },
    })
    puml = PlantUMLRenderer().render(view)
    assert puml.count("group g") == 1
    assert puml.count("\nend") == 1
    mmd = MermaidRenderer().render(view)
    assert mmd.count("rect ") == 1
    assert "Note over A,B: g" in mmd
    assert mmd.count("    end") == 1
    assert "B->>C: three" in mmd


def test_mermaid_sequence_escapes_semicolon(tmp_path):
    view = _view_of(tmp_path, {
        "id": "sq", "title": "Test", "type": "sequence", "version": "1",
        "data": {
            "participants": [{"id": "A"}, {"id": "B"}],
            "messages": [{"from": "A", "to": "B", "message": "uno; dos"}],
        },
    })
    out = MermaidRenderer().render(view)
    assert "uno#59; dos" in out


def test_mermaid_flowcharts_select_elk_with_orthogonal_curves():
    out = MermaidRenderer().render(_view("deployment.runtime.yml"))
    assert out.startswith("---\nconfig:\n  layout: elk\n  flowchart:\n    curve: linear\n---\nflowchart LR\n")


