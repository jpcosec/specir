"""BPMN renderer: XML structure, DI coverage and the offline bpmn-js viewer page.

`tests/test_bpmn.py` of spec2viz (revision 2de1056) ported case by case to specIR (SV-C06 to SV-C08),
over the same fixtures (`fixtures/spec2viz/`), loading with sldb (`load_spec`, D3). The two cases
that checked the activity model (`tone`, groups and detail) go through sldb's `load_spec` on a spec
file, since the model is sldb's; the CLI cases run specIR's `diagram render`."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner
from sldb.api.notations import load_spec as load

from specir.cli import main
from specir.visual.compilers import compile_ir
from specir.visual.exceptions import RenderError
from specir.visual.ir import ActivityGroup, ActivityIR, ActivityStep, ComponentIR
from specir.visual.render_file import render_to_file
from specir.visual.renderers import render
from specir.visual.renderers.bpmn import BpmnRenderer, render_bpmn_html

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"
NS = {
    "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
    "dc": "http://www.omg.org/spec/DD/20100524/DC",
    "di": "http://www.omg.org/spec/DD/20100524/DI",
}
NODE_TAGS = ("startEvent", "endEvent", "task", "exclusiveGateway")
FLOW_NODE_TAGS = NODE_TAGS + (
    "userTask", "serviceTask", "manualTask", "sendTask", "receiveTask", "scriptTask",
    "intermediateCatchEvent", "subProcess",
)


def _parse(xml: str) -> ET.Element:
    return ET.fromstring(xml.encode("utf-8"))


def _check_structure(root: ET.Element) -> dict[str, int]:
    """Common invariants; returns the element counts."""
    assert root.tag == f"{{{NS['bpmn']}}}definitions"
    processes = root.findall("bpmn:process", NS)
    assert len(processes) == 1
    proc = processes[0]
    nodes = {el.get("id"): el for tag in FLOW_NODE_TAGS for el in proc.iter(f"{{{NS['bpmn']}}}{tag}")}
    flows = list(proc.iter(f"{{{NS['bpmn']}}}sequenceFlow"))
    ids = [el.get("id") for el in root.iter() if el.get("id")]
    assert len(ids) == len(set(ids)), "ids must be unique"
    for f in flows:
        assert f.get("sourceRef") in nodes and f.get("targetRef") in nodes
    collab = root.find("bpmn:collaboration", NS)
    plane = root.find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    assert plane.get("bpmnElement") == (collab.get("id") if collab is not None else proc.get("id"))
    shapes = {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)
              if s.get("bpmnElement") in nodes}
    flow_ids = {f.get("id") for f in flows}
    edges = {e.get("bpmnElement"): e for e in plane.findall("bpmndi:BPMNEdge", NS)
             if e.get("bpmnElement") in flow_ids}
    # every node *of this plane* has exactly one DI shape (subprocess children live in other planes)
    top_nodes = {el.get("id") for tag in FLOW_NODE_TAGS for el in proc.findall(f"bpmn:{tag}", NS)}
    assert set(shapes) == top_nodes, "every node has exactly one DI shape"
    assert set(edges) == {f.get("id") for f in proc.findall("bpmn:sequenceFlow", NS)}, "every flow has exactly one DI edge"
    for s in shapes.values():
        b = s.find("dc:Bounds", NS)
        assert int(b.get("width")) > 0 and int(b.get("height")) > 0
    for e in edges.values():
        pts = [(int(w.get("x")), int(w.get("y"))) for w in e.findall("di:waypoint", NS)]
        assert len(pts) >= 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            assert x0 == x1 or y0 == y1, "waypoints are orthogonal"
    # no two shapes overlap
    boxes = [tuple(int(s.find("dc:Bounds", NS).get(k)) for k in ("x", "y", "width", "height")) for s in shapes.values()]
    for i, (x, y, w, h) in enumerate(boxes):
        for (x2, y2, w2, h2) in boxes[i + 1:]:
            assert x + w <= x2 or x2 + w2 <= x or y + h <= y2 or y2 + h2 <= y
    return {
        **{tag: len(proc.findall(f"bpmn:{tag}", NS)) for tag in NODE_TAGS},
        "sequenceFlow": len(flows),
    }


def test_small_activity_counts():
    xml = render(compile_ir(load(FIXTURES / "activity.validation.yml")), "bpmn")
    root = _parse(xml)
    counts = _check_structure(root)
    assert counts == {"startEvent": 1, "endEvent": 1, "task": 4, "exclusiveGateway": 1, "sequenceFlow": 7}
    proc = root.find("bpmn:process", NS)
    gw = proc.find("bpmn:exclusiveGateway", NS)
    assert gw.get("id") == "Gateway_check_validity"
    assert gw.get("name") == "Is quotation valid?"
    names = {f.get("name") for f in proc.findall("bpmn:sequenceFlow", NS) if f.get("sourceRef") == gw.get("id")}
    assert names == {"yes", "no"}


def test_mepu_decision_example_counts():
    xml = render(compile_ir(load(FIXTURES / "activity.mepu-decision.yml")), "bpmn")
    root = _parse(xml)
    counts = _check_structure(root)
    assert counts == {"startEvent": 1, "endEvent": 1, "task": 12, "exclusiveGateway": 5, "sequenceFlow": 28}
    proc = root.find("bpmn:process", NS)
    # two branches of r5 go to the same step: two distinct flows with distinct paths
    to_peor = [f for f in proc.findall("bpmn:sequenceFlow", NS)
               if (f.get("sourceRef"), f.get("targetRef")) == ("Gateway_r5", "Task_peor")]
    assert len(to_peor) == 2
    plane = root.find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    paths = [
        [(w.get("x"), w.get("y")) for w in plane.find(f"bpmndi:BPMNEdge[@bpmnElement='{f.get('id')}']", NS)
         .findall("di:waypoint", NS)]
        for f in to_peor
    ]
    assert paths[0] != paths[1]


def test_layout_is_deterministic_and_left_to_right():
    ir = compile_ir(load(FIXTURES / "activity.mepu-decision.yml"))
    a, b = render(ir, "bpmn"), render(ir, "bpmn")
    assert a == b
    root = _parse(a)
    plane = root.find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    x = {s.get("bpmnElement"): int(s.find("dc:Bounds", NS).get("x")) for s in plane.findall("bpmndi:BPMNShape", NS)}
    for f in root.find("bpmn:process", NS).findall("bpmn:sequenceFlow", NS):
        assert x[f.get("sourceRef")] < x[f.get("targetRef")]


def _ir(steps, start="a", end="end"):
    return ActivityIR(title="T", start=start, steps=steps, end=end)


def test_cycles_terminal_steps_and_escaping():
    steps = [
        ActivityStep(id="a", label='Load <data> & "quote"', next="b?"),
        ActivityStep(id="b?", label="Valid?", kind="decision", branches={"retry <x>": "a", "ok": "done", "drop": "dead"}),
        ActivityStep(id="done", label="Done", next="end"),
        ActivityStep(id="dead", label="Dead end, no next"),  # terminal: flows to the end event
    ]
    xml = BpmnRenderer().render(_ir(steps))
    root = _parse(xml)
    counts = _check_structure(root)
    assert counts == {"startEvent": 1, "endEvent": 1, "task": 3, "exclusiveGateway": 1, "sequenceFlow": 7}
    proc = root.find("bpmn:process", NS)
    assert proc.find("bpmn:task[@id='Task_a']", NS).get("name") == 'Load <data> & "quote"'
    assert proc.find("bpmn:exclusiveGateway", NS).get("id") == "Gateway_b_"
    assert "&lt;data&gt; &amp;" in xml
    ends = [f for f in proc.findall("bpmn:sequenceFlow", NS) if f.get("targetRef").startswith("EndEvent_")]
    assert {f.get("sourceRef") for f in ends} == {"Task_done", "Task_dead"}


def test_end_that_is_also_a_step_and_id_collisions():
    steps = [
        ActivityStep(id="a b", label="A", next="a_b"),
        ActivityStep(id="a_b", label="A2", next="fin"),
        ActivityStep(id="fin", label="Finish"),
    ]
    root = _parse(BpmnRenderer().render(_ir(steps, start="a b", end="fin")))
    counts = _check_structure(root)
    assert counts["task"] == 3 and counts["endEvent"] == 1


def test_start_and_end_kinds_are_only_the_event():
    # un paso `kind: start`/`kind: end` nombrado por start/end es el evento mismo (con su
    # rotulo como name), sin un StartEvent/EndEvent sintetico ademas, como en spec2viz
    steps = [
        ActivityStep(id="inicio", label="Primera hora del dia", kind="start", next="trabaja"),
        ActivityStep(id="trabaja", label="Trabaja", next="fin"),
        ActivityStep(id="fin", label="Fin del dia", kind="end"),
    ]
    root = _parse(BpmnRenderer().render(_ir(steps, start="inicio", end="fin")))
    counts = _check_structure(root)
    assert counts == {"startEvent": 1, "endEvent": 1, "task": 1, "exclusiveGateway": 0, "sequenceFlow": 2}
    proc = root.find("bpmn:process", NS)
    assert proc.find("bpmn:startEvent", NS).get("name") == "Primera hora del dia"
    assert proc.find("bpmn:endEvent", NS).get("name") == "Fin del dia"
    flows = {(f.get("sourceRef"), f.get("targetRef")) for f in proc.findall("bpmn:sequenceFlow", NS)}
    assert flows == {("StartEvent_inicio", "Task_trabaja"), ("Task_trabaja", "EndEvent_fin")}


def test_rejects_other_ir():
    with pytest.raises(RenderError):
        BpmnRenderer().render(ComponentIR(title="x", nodes=[], edges=[]))


def test_viewer_html_inlines_bpmn_js_and_the_xml():
    xml = render(compile_ir(load(FIXTURES / "activity.validation.yml")), "bpmn")
    page = render_bpmn_html(xml, "T <1>", {"description": "Desc & more", "preguntas_abiertas": ["¿Q1 <b>?"]})
    assert "bpmn-js - bpmn-navigated-viewer v" in page
    assert ".djs-container" in page  # diagram-js.css
    assert "new BpmnJS(" in page and "fit-viewport" in page
    # nothing is loaded from outside the file
    assert "<script src=" not in page and "<link" not in page
    assert not re.search(r"url\(['\"]?https?:|@import", page)
    assert "T &lt;1&gt;" in page and "Desc &amp; more" in page and "¿Q1 &lt;b&gt;?" in page
    literal = re.search(r"var xml = (\".*?\");\n", page, re.S).group(1)
    assert json.loads(literal) == xml
    assert "</bpmn:" not in page  # the XML is inside a JSON string with `<` escaped


def test_cli_render_writes_bpmn_and_html(tmp_path):
    result = CliRunner().invoke(
        main,
        ["diagram", "render", str(FIXTURES / "activity.mepu-decision.yml"), "--out", str(tmp_path), "--renderer", "bpmn"],
    )
    assert result.exit_code == 0, result.output
    bpmn = tmp_path / "activity.mepu-decision.bpmn"
    page = tmp_path / "activity.mepu-decision.bpmn.html"
    assert bpmn.exists() and page.exists()
    text = bpmn.read_text(encoding="utf-8")
    assert text.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<!-- specir: generated from')
    _check_structure(_parse(text))
    html = page.read_text(encoding="utf-8")
    assert "Preguntas abiertas" in html and "R2 parcial" in html
    assert "MEPU · Cómo se decide una línea" in html
    assert str(page) in result.output


def test_render_to_file_returns_the_bpmn_path(tmp_path):
    out = render_to_file(FIXTURES / "activity.complex.yml", out=tmp_path, renderer="bpmn")
    assert out.name == "activity.complex.bpmn"
    assert (tmp_path / "activity.complex.bpmn.html").exists()


COLOR_NS = "http://www.omg.org/spec/BPMN/non-normative/color/1.0"
COLOR = {"color": COLOR_NS}


def _shapes(xml: str) -> dict[str, ET.Element]:
    plane = _parse(xml).find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    return {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)}


def _edges(xml: str) -> dict[str, ET.Element]:
    plane = _parse(xml).find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    return {e.get("bpmnElement"): e for e in plane.findall("bpmndi:BPMNEdge", NS)}


def test_tones_emit_bpmn_in_color_attributes_and_namespace():
    steps = [
        ActivityStep(id="a", label="Prepare", tone="info", next="ok"),
        ActivityStep(id="ok", label="Accepted", tone="success", next="gate"),
        ActivityStep(id="gate", label="Decide", kind="decision", tone="rule2",
                     branches={"yes": "warn", "no": "bad"}),
        ActivityStep(id="warn", label="Review", tone="warning", next="end"),
        ActivityStep(id="bad", label="Rejected", tone="danger"),
        ActivityStep(id="plain", label="Neutral task", tone="neutral", next="end"),
    ]
    xml = BpmnRenderer().render(_ir(steps, start="a", end="end"))
    assert f'xmlns:color="{COLOR_NS}"' in xml
    shapes = _shapes(xml)
    assert shapes["Task_a"].get(f"{{{COLOR_NS}}}background-color") == "#E1EEFB"
    assert shapes["Task_a"].get(f"{{{COLOR_NS}}}border-color") == "#1D4ED8"
    assert shapes["Task_ok"].get(f"{{{COLOR_NS}}}background-color") == "#E3F4E6"
    assert shapes["Task_warn"].get(f"{{{COLOR_NS}}}border-color") == "#B26A00"
    assert shapes["Task_bad"].get(f"{{{COLOR_NS}}}border-color") == "#B42318"
    assert shapes["Task_plain"].get(f"{{{COLOR_NS}}}border-color") == "#6B7280"
    # the gateway carries its own tone; its outgoing flows take that border colour
    assert shapes["Gateway_gate"].get(f"{{{COLOR_NS}}}border-color") == "#C2410C"
    edges = _edges(xml)
    gw_flows = [e for name, e in edges.items() if name.startswith("Flow_gate__")]
    assert len(gw_flows) == 2
    assert all(e.get(f"{{{COLOR_NS}}}border-color") == "#C2410C" for e in gw_flows)
    # flows that do not leave a gateway stay unstyled
    assert edges["Flow_start__a"].get(f"{{{COLOR_NS}}}border-color") is None


def test_events_and_untinted_gateway_get_default_colors():
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="A", next="d"),
        ActivityStep(id="d", label="Decide", kind="decision", branches={"x": "end"}),
    ], start="a"))
    shapes = _shapes(xml)
    start = next(v for k, v in shapes.items() if k.startswith("StartEvent_"))
    end = next(v for k, v in shapes.items() if k.startswith("EndEvent_"))
    assert start.get(f"{{{COLOR_NS}}}background-color") == "#E3F4E6"
    assert end.get(f"{{{COLOR_NS}}}border-color") == "#8B1A1A"
    assert shapes["Gateway_d"].get(f"{{{COLOR_NS}}}background-color") == "#F4F0FB"
    # a task without tone stays at the default BPMN white, no colour attributes
    assert shapes["Task_a"].get(f"{{{COLOR_NS}}}background-color") is None


def test_rule_tones_are_five_distinct_soft_colors():
    from specir.visual.renderers.bpmn import TONE_PALETTE

    rules = [TONE_PALETTE[f"rule{i}"] for i in range(1, 6)]
    assert len(set(rules)) == 5
    assert len({bg for bg, _ in TONE_PALETTE.values()}) == len(TONE_PALETTE)


def test_tasks_are_wrapped_and_sized_to_their_text():
    long_label = "Una línea de una OC abierta de Laboratorio Chile con un texto bastante largo que debe envolverse"
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="short", label="Do it", next="long"),
        ActivityStep(id="long", label=long_label, next="end"),
    ], start="short"))
    shapes = _shapes(xml)

    def bounds(nid):
        b = shapes[nid].find("dc:Bounds", NS)
        return int(b.get("width")), int(b.get("height"))

    w_short, h_short = bounds("Task_short")
    w_long, h_long = bounds("Task_long")
    assert w_long <= 240 and w_long >= 120
    assert h_long > h_short, "a long label grows the box in height instead of overflowing"
    assert w_short <= w_long
    assert h_short >= 60


def _column_gaps(xml: str) -> list[int]:
    """Horizontal space between consecutive columns: shapes plus their gateway labels."""
    plane = _parse(xml).find("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)
    spans: list[tuple[int, int]] = []
    for shape in plane.findall("bpmndi:BPMNShape", NS):
        for bounds in shape.iter(f"{{{NS['dc']}}}Bounds"):
            x, w = int(bounds.get("x")), int(bounds.get("width"))
            spans.append((x, x + w))
    spans.sort()
    merged: list[list[int]] = []
    for a, b in spans:
        if merged and a < merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    ends = [m[1] for m in merged]
    starts = [m[0] for m in merged[1:]]
    return [start - end for end, start in zip(ends, starts)]


def test_text_width_is_estimated_per_character_class():
    from specir.visual.renderers.bpmn import TASK_PAD, _task_box, _text_w, _wrap

    # uppercase, '_' and 'm'/'w' are wider than the old flat 7.7px, narrow signs are thinner
    assert _text_w("PARTIAL_STOCK") > len("PARTIAL_STOCK") * 7.7
    assert _text_w("mmmm") > _text_w("iiii")
    assert _text_w("...") < _text_w("III")
    # PARTIAL_STOCK (the label that used to break in two) fits on a single line
    w, _h = _task_box("PARTIAL_STOCK")
    assert w - TASK_PAD + 4 >= _text_w("PARTIAL_STOCK")
    assert _wrap("PARTIAL_STOCK", w - TASK_PAD + 4) == 1
    # even the widest label of the real specs stays whole inside its box
    w2, _h2 = _task_box("Revisar + RESERVA_INSTITUCIONAL · Customer Service")
    assert _wrap("RESERVA_INSTITUCIONAL", w2 - TASK_PAD + 4) == 1
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="Aceptar + PARTIAL_STOCK", next="end"),
    ], start="a"))
    bounds = _shapes(xml)["Task_a"].find("dc:Bounds", NS)
    assert int(bounds.get("width")) - TASK_PAD + 4 >= _text_w("PARTIAL_STOCK")


def test_column_gaps_shrink_without_labels_and_grow_with_the_longest_one():
    from specir.visual.renderers.bpmn import COL_GAP, MIN_COL_GAP, _text_w

    # a linear plan with no edge labels only pays the minimum gap at every column
    steps = [ActivityStep(id=f"s{i}", label=f"Paso {i}", next=f"s{i + 1}") for i in range(5)]
    steps.append(ActivityStep(id="s5", label="Fin del camino"))
    linear = _column_gaps(BpmnRenderer().render(_ir(steps, start="s0")))
    assert linear and all(gap == MIN_COL_GAP for gap in linear)

    # a labelled flow widens only the gap it crosses, up to the old COL_GAP ceiling
    label = "etiqueta de rama"
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="A", next="d"),
        ActivityStep(id="d", label="¿Sigue?", kind="decision", branches={label: "b", "no": "end"}),
        ActivityStep(id="b", label="B", next="end"),
    ], start="a"))
    gaps = _column_gaps(xml)
    assert int(min(COL_GAP, max(MIN_COL_GAP, _text_w(label) + 40))) in gaps
    assert MIN_COL_GAP in gaps and max(gaps) < COL_GAP
    long_label = "una etiqueta considerablemente mas larga que el hueco maximo permitido"
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="A", next="d"),
        ActivityStep(id="d", label="¿Sigue?", kind="decision", branches={long_label: "b", "no": "end"}),
        ActivityStep(id="b", label="B", next="end"),
    ], start="a"))
    assert max(_column_gaps(xml)) == COL_GAP


def _activity_spec(tmp_path: Path, data: dict) -> Path:
    spec = tmp_path / "activity.yml"
    spec.write_text(yaml.safe_dump({"id": "a", "title": "A", "type": "activity", "version": "1", "data": data}), encoding="utf-8")
    return spec


def test_tone_field_is_validated_by_the_model(tmp_path):
    """The step model is sldb's (D3): a step's `tone` is one of the palette's tones or nothing."""
    from sldb.api.notations import validate_spec

    steps = {"a": {"label": "x", "tone": "rule5", "next": "b"}, "b": {"label": "y", "next": "end"}}
    diagram = load(_activity_spec(tmp_path, {"start": "a", "end": "end", "steps": steps}))
    validate_spec(diagram)
    assert diagram.data.steps["a"].tone == "rule5" and diagram.data.steps["b"].tone is None
    steps["a"]["tone"] = "chartreuse"
    with pytest.raises(Exception, match="tone"):
        load(_activity_spec(tmp_path, {"start": "a", "end": "end", "steps": steps}))


def test_viewer_has_a_compact_header_full_height_canvas_and_collapsed_meta():
    xml = render(compile_ir(load(FIXTURES / "activity.validation.yml")), "bpmn")
    page = render_bpmn_html(xml, "T", {"description": "Desc", "preguntas_abiertas": ["¿Q?"]})
    # title, buttons and legend stay in the bar; description and questions are collapsed
    assert "<details class=\"meta\">" in page and "<summary>Descripción y preguntas abiertas</summary>" in page
    assert " open" not in page.split("<details")[1].split(">")[0]
    assert 'class="legend"' in page and "white-space: nowrap" in page
    # the canvas takes whatever the bar leaves, on a full-viewport flex column
    assert "height: 100vh" in page and "flex-direction: column" in page
    assert "#canvas { flex: 1 1 auto" in page
    assert "<header>" in page


def test_viewer_font_size_and_initial_zoom():
    xml = render(compile_ir(load(FIXTURES / "activity.validation.yml")), "bpmn")
    page = render_bpmn_html(xml, "T", None)
    assert "textRenderer" in page and "defaultStyle" in page and "externalStyle" in page
    assert "fontSize: 14" in page
    assert "MIN_ZOOM = 0.6" in page and "canvas.zoom(MIN_ZOOM)" in page
    # Fit really fits, it does not re-apply the minimum-zoom initial view
    assert "function fitViewport()" in page
    assert "document.getElementById('fit').addEventListener('click', fitViewport)" in page
    assert ".zoom('fit-viewport', 'auto')" in page
    assert "getAbsoluteBBox(start)" in page  # the initial view is anchored on the start event
    # entering a subprocess applies the same rule as the initial view
    assert "viewer.on('root.set', function () { try { initialView(); }" in page


def test_legend_shows_only_used_tones_with_generic_spanish_labels():
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="A", tone="success", next="bad"),
        ActivityStep(id="bad", label="Bad", tone="danger", next="d"),
        ActivityStep(id="d", label="Decide", kind="decision", branches={"x": "end"}),
    ], start="a"))
    page = render_bpmn_html(xml, "T", None)
    assert ">favorable</span>" in page and ">rechazo</span>" in page
    assert ">gateway por defecto</span>" in page
    # start/end events never take a legend colour
    assert ">inicio</span>" not in page and ">fin</span>" not in page
    # unused tones are not in the legend
    for unused in ("atención", "informativo", "neutro", "regla 1", "regla 5"):
        assert f">{unused}</span>" not in page


def test_legend_reads_custom_labels_from_metadata():
    xml = BpmnRenderer().render(_ir([
        ActivityStep(id="a", label="A", tone="rule2", next="ok"),
        ActivityStep(id="ok", label="OK", tone="success", next="end"),
    ], start="a"))
    page = render_bpmn_html(xml, "T", {"legend": {"rule2": "R2 · Stock", "success": "Aceptar"}})
    assert ">R2 · Stock</span>" in page and ">Aceptar</span>" in page
    assert ">regla 2</span>" not in page


def test_cli_render_takes_legend_and_questions_from_the_metadata_model(tmp_path):
    spec = tmp_path / "leyenda.yml"
    raw = yaml.safe_load((FIXTURES / "activity.mepu-decision.yml").read_text(encoding="utf-8"))
    raw["metadata"]["preguntas_abiertas"] = "¿Una sola pregunta?"
    raw["metadata"]["legend"] = {"gateway": "Decisión de negocio"}
    spec.write_text(yaml.safe_dump(raw, allow_unicode=True, sort_keys=False), encoding="utf-8")
    result = CliRunner().invoke(main, ["diagram", "render", str(spec), "--out", str(tmp_path), "--renderer", "bpmn"])
    assert result.exit_code == 0, result.output
    page = (tmp_path / "leyenda.bpmn.html").read_text(encoding="utf-8")
    assert "<li>¿Una sola pregunta?</li>" in page and ">Decisión de negocio</span>" in page


def _group_ir() -> ActivityIR:
    return ActivityIR(
        title="Grupos", start="a", end="e",
        steps=[
            ActivityStep(id="a", label="Entrada", group="g1", detail="Texto largo de a.", next="b"),
            ActivityStep(id="b", label="¿Sigue?", kind="decision", group="g1",
                         branches={"ok": "c", "no": "x"}),
            ActivityStep(id="c", label="Cierre interno", group="g1", next="d"),
            ActivityStep(id="x", label="Afuera", next="d"),
            ActivityStep(id="d", label="Evaluar", group="g2", next="e"),
            ActivityStep(id="e", label="Fin del grupo", group="g2"),
        ],
        groups={
            "g1": ActivityGroup(id="g1", label="Grupo uno", tone="info", detail="Detalle del grupo uno."),
            "g2": ActivityGroup(id="g2", label="Grupo dos", tone="warning", detail="Detalle del grupo dos."),
        },
    )


def test_groups_are_collapsed_subprocesses_with_their_own_planes():
    from specir.visual.renderers.bpmn import TONE_PALETTE

    root = _parse(BpmnRenderer().render(_group_ir()))
    proc = root.find("bpmn:process", NS)
    subs = {el.get("id"): el for el in proc.findall("bpmn:subProcess", NS)}
    assert set(subs) == {"SubProcess_g1", "SubProcess_g2"}
    assert subs["SubProcess_g1"].get("name") == "Grupo uno"
    planes = {p.get("bpmnElement"): p for p in root.findall("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS)}
    assert set(planes) == {"Process_1", "SubProcess_g1", "SubProcess_g2"}
    top_shapes = {s.get("bpmnElement"): s for s in planes["Process_1"].findall("bpmndi:BPMNShape", NS)}
    for sid in subs:
        assert top_shapes[sid].get("isExpanded") == "false"
        assert top_shapes[sid].get(f"{{{COLOR_NS}}}background-color") in {
            background for background, _ in TONE_PALETTE.values()
        }
    # ids are unique across every plane
    ids = [el.get("id") for el in root.iter() if el.get("id")]
    assert len(ids) == len(set(ids))
    # each subprocess plane has its own start, its steps and its external end events
    g1 = planes["SubProcess_g1"]
    g1_nodes = [el.get("bpmnElement") for el in g1.findall("bpmndi:BPMNShape", NS)]
    assert {"StartEvent_g1__in", "Task_a", "Gateway_b", "Task_c"} <= set(g1_nodes)
    g1_ends = {el.get("bpmnElement") for el in g1.findall("bpmndi:BPMNShape", NS)
               if el.get("bpmnElement", "").startswith("EndEvent_g1__")}
    assert len(g1_ends) == 2  # one per distinct external destination (step x, group g2)
    g1_flows = g1.findall("bpmndi:BPMNEdge", NS)
    assert len(g1_flows) == 5
    g2 = planes["SubProcess_g2"]
    g2_ends = [el.get("bpmnElement") for el in g2.findall("bpmndi:BPMNShape", NS)
               if el.get("bpmnElement", "").startswith("EndEvent_g2__")]
    assert len(g2_ends) == 1  # terminal step e exits to the process end
    # top level: flows enter the subprocess and leave it toward the real destinations
    top_flows = proc.findall("bpmn:sequenceFlow", NS)
    assert {(f.get("sourceRef"), f.get("targetRef")) for f in top_flows} == {
        ("StartEvent_a", "SubProcess_g1"),
        ("SubProcess_g1", "Task_x"),
        ("SubProcess_g1", "SubProcess_g2"),
        ("Task_x", "SubProcess_g2"),
        ("SubProcess_g2", "EndEvent_e"),
    }
    labels = {f.get("name") for f in top_flows if f.get("sourceRef") == "SubProcess_g1"}
    assert labels == {"Afuera", "Grupo dos"}
    # the inner flows reach those end events
    inner = {(f.get("sourceRef"), f.get("targetRef")) for f in subs["SubProcess_g1"].findall("bpmn:sequenceFlow", NS)}
    assert ("Gateway_b", "Task_c") in inner and ("Task_c", "EndEvent_g1__g2") in inner


def test_group_and_step_detail_reach_the_viewer_json():
    xml = BpmnRenderer().render(_group_ir())
    page = render_bpmn_html(xml, "T", None)
    literal = re.search(r"var info = (\{.*?\});\n", page, re.S).group(1)
    info = json.loads(literal)
    assert info["Task_a"]["detail"] == "Texto largo de a."
    assert info["SubProcess_g1"]["detail"] == "Detalle del grupo uno."
    assert info["SubProcess_g1"]["label"] == "Grupo uno"
    assert info["SubProcess_g1"]["subprocess"] is True
    assert info["Gateway_b"]["branches"] == [
        {"label": "ok", "target": "Cierre interno"},
        {"label": "no", "target": "Afuera"},
    ]
    assert "id=\"panel\"" in page and "340px" in page and "toggle-panel" in page


def test_spec_without_groups_produces_one_plane_and_no_subprocess():
    xml = render(compile_ir(load(FIXTURES / "activity.mepu-decision.yml")), "bpmn")
    root = _parse(xml)
    assert root.findall(".//bpmn:subProcess", NS) == []
    assert len(root.findall("bpmndi:BPMNDiagram", NS)) == 1
    _check_structure(root)


def test_other_renderers_accept_groups_and_detail():
    ir = compile_ir(load(FIXTURES / "activity.groups.yml"))
    for name in ("mermaid", "plantuml", "d2"):
        assert render(ir, name)


def test_model_validates_groups_and_detail(tmp_path):
    """The step and group models are sldb's (D3)."""
    from sldb.api.notations import validate_spec

    groups = {"g": {"label": "G", "tone": "info", "detail": "GD"}}
    data = {"start": "a", "end": "end", "steps": {"a": {"label": "A", "detail": "D", "group": "g", "next": "end"}}, "groups": groups}
    diagram = load(_activity_spec(tmp_path, data))
    validate_spec(diagram)
    step = diagram.data.steps["a"]
    assert step.detail == "D" and step.group == "g"
    assert diagram.data.groups["g"].label == "G"
    data["steps"]["a"]["group"] = "missing"
    with pytest.raises(Exception, match="unknown group 'missing'"):
        validate_spec(load(_activity_spec(tmp_path, data)))


# ── paridad con spec2viz tras la migración (255b27b/ca2d22a): carriles, kinds ──

def _bounds(el):
    b = el.find("dc:Bounds", NS)
    return tuple(int(b.get(k)) for k in ("x", "y", "width", "height"))


def _lane_refs(parent):
    lane_set = parent.find("bpmn:laneSet", NS)
    if lane_set is None:
        return {}
    return {
        lane.get("name"): {r.text for r in lane.findall("bpmn:flowNodeRef", NS)}
        for lane in lane_set.findall("bpmn:lane", NS)
    }


def _plane(root, element):
    for p in root.findall("bpmndi:BPMNDiagram/bpmndi:BPMNPlane", NS):
        if p.get("bpmnElement") == element:
            return p
    raise AssertionError(f"sin plano para {element}")


def _assert_shapes_inside_lanes(root, element, lane_set_parent):
    plane = _plane(root, element)
    shapes = {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)}
    for lane in lane_set_parent.find("bpmn:laneSet", NS).findall("bpmn:lane", NS):
        lx, ly, lw, lh = _bounds(shapes[lane.get("id")])
        for ref in lane.findall("bpmn:flowNodeRef", NS):
            x, y, w, h = _bounds(shapes[ref.text])
            assert lx < x and x + w < lx + lw and ly < y and y + h < ly + lh, f"{ref.text} fuera de su lane"


def test_partition_es_un_pool_con_un_lane_por_partition():
    # reproductor de la nota 20261130-011220 (hbc_latina)
    steps = [
        ActivityStep(id="a", label="Inicio", kind="start", partition="Cliente", next="b"),
        ActivityStep(id="b", label="Revisa", kind="user", partition="Operación", next="c"),
        ActivityStep(id="c", label="Fin", kind="end", partition="Operación"),
    ]
    root = _parse(BpmnRenderer().render(_ir(steps, start="a", end="c")))
    _check_structure(root)
    collab = root.find("bpmn:collaboration", NS)
    assert collab is not None
    assert collab.find("bpmn:participant", NS).get("processRef") == "Process_1"
    proc = root.find("bpmn:process", NS)
    refs = _lane_refs(proc)
    assert list(refs) == ["Cliente", "Operación"]
    assert refs["Cliente"] == {"StartEvent_a"}
    assert refs["Operación"] == {"Task_b", "EndEvent_c"}
    assert proc.find("bpmn:startEvent", NS).get("name") == "Inicio"
    assert proc.find("bpmn:endEvent", NS).get("name") == "Fin"
    assert proc.find("bpmn:userTask[@id='Task_b']", NS) is not None
    plane = _plane(root, collab.get("id"))
    shapes = {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)}
    assert shapes["Participant_1"].get("isHorizontal") == "true"
    _assert_shapes_inside_lanes(root, collab.get("id"), proc)


def _label_bounds(plane, nid):
    shape = next(s for s in plane.findall("bpmndi:BPMNShape", NS) if s.get("bpmnElement") == nid)
    label = shape.find("bpmndi:BPMNLabel", NS)
    return _bounds(label) if label is not None else None


def _assert_label_debajo(plane, nid):
    # el rótulo del evento cuelga centrado bajo su forma, como el de spec2viz (255b27b)
    shape = next(s for s in plane.findall("bpmndi:BPMNShape", NS) if s.get("bpmnElement") == nid)
    x, y, w, h = _bounds(shape)
    box = _label_bounds(plane, nid)
    assert box is not None, f"{nid}: el evento con nombre no tiene BPMNLabel"
    lx, ly, lw, lh = box
    assert ly == y + h + 6, f"{nid}: el rótulo no está debajo del evento"
    assert lx + lw // 2 == x + w // 2, f"{nid}: el rótulo no está centrado"
    return lx, ly, lw, lh


def test_el_pool_lleva_el_titulo_y_los_eventos_con_nombre_su_rotulo_debajo():
    # ftcourier: el participant llevaba el título del diagrama y spec2viz dibujaba el
    # rótulo de los eventos con nombre debajo; sin pool, sin nombre y sin rótulos
    steps = [
        ActivityStep(id="a", label="Cada 2 horas, de lunes a viernes", kind="start",
                     partition="Cliente", next="b"),
        ActivityStep(id="b", label="Revisa", kind="user", partition="Operación", next="c"),
        ActivityStep(id="c", label="El cliente recibe el aviso", kind="end", partition="Operación"),
    ]
    ir = ActivityIR(title="Flujo de datos: de Bejerman al aviso", start="a", end="c", steps=steps)
    root = _parse(BpmnRenderer().render(ir))
    _check_structure(root)
    collab = root.find("bpmn:collaboration", NS)
    assert collab.find("bpmn:participant", NS).get("name") == "Flujo de datos: de Bejerman al aviso"
    plane = _plane(root, collab.get("id"))
    shapes = {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)}
    # también dentro de su lane, como la forma
    lane_of = {nid: name for name, nids in _lane_refs(root.find("bpmn:process", NS)).items() for nid in nids}
    lane_id_of = {l.get("name"): l.get("id")
                  for l in root.find("bpmn:process", NS).find("bpmn:laneSet", NS).findall("bpmn:lane", NS)}
    for nid in ("StartEvent_a", "EndEvent_c"):
        lx, ly, lw, lh = _assert_label_debajo(plane, nid)
        lx_lane, ly_lane, lw_lane, lh_lane = _bounds(shapes[lane_id_of[lane_of[nid]]])
        assert lx_lane < lx and lx + lw < lx_lane + lw_lane
        assert ly_lane < ly and ly + lh < ly_lane + lh_lane, f"el rótulo de {nid} fuera de su lane"


def test_los_eventos_con_nombre_tambien_llevan_rotulo_en_el_subproceso():
    steps = [
        ActivityStep(id="a", label="A", partition="Uno", group="g1", next="t"),
        ActivityStep(id="t", label="Cada dos horas", kind="timer", partition="Uno", group="g1", next="b"),
        ActivityStep(id="b", label="B", partition="Dos"),
    ]
    ir = ActivityIR(title="T", start="a", end="fin", steps=steps, groups={
        "g1": ActivityGroup(id="g1", label="Modulo uno"),
    })
    root = _parse(BpmnRenderer().render(ir))
    _check_structure(root)
    plane = _plane(root, "SubProcess_g1")
    _assert_label_debajo(plane, "Event_t")
    # el fin externo del subproceso lleva de name el destino: también dibuja su rótulo
    _assert_label_debajo(plane, "EndEvent_g1__b")
    # el evento inicial interno se genera sin nombre: sin rótulo
    assert _label_bounds(plane, "StartEvent_g1__in") is None


def test_los_eventos_sinteticos_sin_nombre_no_llevan_rotulo():
    steps = [
        ActivityStep(id="a", label="A", next="b"),
        ActivityStep(id="b", label="B"),
    ]
    root = _parse(BpmnRenderer().render(_ir(steps, start="a", end="end")))
    _check_structure(root)
    plane = _plane(root, "Process_1")
    assert _label_bounds(plane, "StartEvent_a") is None
    assert _label_bounds(plane, "EndEvent_end") is None


def test_task_and_event_kinds_segun_kind():
    chain = [
        ("a", "user"), ("b", "service"), ("c", "manual"), ("d", "send"),
        ("e", "receive"), ("f", "script"), ("g", "timer"), ("h", "message"),
    ]
    steps = []
    for i, (sid, kind) in enumerate(chain):
        nxt = chain[i + 1][0] if i + 1 < len(chain) else "end"
        steps.append(ActivityStep(id=sid, label=f"Paso {sid}", kind=kind, next=nxt))
    steps.append(ActivityStep(id="z", label="Raro", kind="whatever", next="end"))
    root = _parse(BpmnRenderer().render(_ir(steps, start="a", end="end")))
    _check_structure(root)
    proc = root.find("bpmn:process", NS)
    for sid, tag in [("a", "userTask"), ("b", "serviceTask"), ("c", "manualTask"),
                     ("d", "sendTask"), ("e", "receiveTask"), ("f", "scriptTask")]:
        assert proc.find(f"bpmn:{tag}[@id='Task_{sid}']", NS) is not None, sid
    timer = proc.find("bpmn:intermediateCatchEvent[@id='Event_g']", NS)
    assert timer is not None and timer.get("name") == "Paso g"
    assert timer.find("bpmn:timerEventDefinition", NS) is not None
    message = proc.find("bpmn:intermediateCatchEvent[@id='Event_h']", NS)
    assert message is not None and message.find("bpmn:messageEventDefinition", NS) is not None
    # un kind desconocido sigue siendo una task genérica
    assert proc.find("bpmn:task[@id='Task_z']", NS) is not None


def test_lanes_tambien_dentro_de_cada_subprocess():
    # nota 20261130-134231 (mepu_ocs_dev): laneSet en el plano de cada subProcess
    steps = [
        ActivityStep(id="a", label="A", partition="Etapa 1", group="g1", next="b"),
        ActivityStep(id="b", label="B", kind="user", partition="Orquestación", group="g1", next="c"),
        ActivityStep(id="c", label="C", kind="service", partition="Etapa 1", group="g1", next="d"),
        ActivityStep(id="d", label="D", partition="Equipo", group="g2", next="e"),
        ActivityStep(id="e", label="E", partition="Equipo", group="g2"),
    ]
    ir = ActivityIR(title="T", start="a", end="fin", steps=steps, groups={
        "g1": ActivityGroup(id="g1", label="Modulo uno"),
        "g2": ActivityGroup(id="g2", label="Modulo dos"),
    })
    root = _parse(BpmnRenderer().render(ir))
    _check_structure(root)
    proc = root.find("bpmn:process", NS)
    subs = {el.get("id"): el for el in proc.findall("bpmn:subProcess", NS)}
    refs1 = _lane_refs(subs["SubProcess_g1"])
    assert list(refs1) == ["Etapa 1", "Orquestación"]
    assert refs1["Orquestación"] == {"Task_b"}
    assert {"Task_a", "Task_c"} <= refs1["Etapa 1"]
    refs2 = _lane_refs(subs["SubProcess_g2"])
    assert list(refs2) == ["Equipo"]
    assert {"Task_d", "Task_e"} <= refs2["Equipo"]
    _assert_shapes_inside_lanes(root, "SubProcess_g1", subs["SubProcess_g1"])
    _assert_shapes_inside_lanes(root, "SubProcess_g2", subs["SubProcess_g2"])
    # en el plano principal el grupo mezclado no cabe en un carril: sin pool (sus planos sí tienen)
    assert _lane_refs(proc) == {}
    assert root.find("bpmn:collaboration", NS) is None


def test_grupo_uniforme_queda_en_ese_lane_en_el_plano_principal():
    steps = [
        ActivityStep(id="a", label="A", partition="Cliente", group="g1", next="c"),
        ActivityStep(id="c", label="C", partition="Operación", group="g2"),
    ]
    ir = ActivityIR(title="T", start="a", end="fin", steps=steps, groups={
        "g1": ActivityGroup(id="g1", label="Uno"),
        "g2": ActivityGroup(id="g2", label="Dos"),
    })
    root = _parse(BpmnRenderer().render(ir))
    _check_structure(root)
    proc = root.find("bpmn:process", NS)
    refs = _lane_refs(proc)
    assert list(refs) == ["Cliente", "Operación"]
    assert refs["Cliente"] >= {"SubProcess_g1", "StartEvent_a"}
    assert refs["Operación"] >= {"SubProcess_g2", "EndEvent_fin"}
    collab = root.find("bpmn:collaboration", NS)
    _assert_shapes_inside_lanes(root, collab.get("id"), proc)


def test_las_flechas_a_un_mismo_fin_entran_separadas():
    # ftcourier (nota 20261122-215815): varias flechas a un mismo fin no comparten el punto de entrada
    steps = [ActivityStep(id="s", label="S", next="g"),
             ActivityStep(id="g", label="G", kind="decision",
                          branches={f"a{i}": f"t{i}" for i in range(1, 7)})]
    steps += [ActivityStep(id=f"t{i}", label=f"T{i}", next="fin") for i in range(1, 7)]
    steps.append(ActivityStep(id="fin", label="Fin", kind="end"))
    xml = BpmnRenderer().render(_ir(steps, start="s", end="fin"))
    root = _parse(xml)
    _check_structure(root)
    plane = _plane(root, "Process_1")
    ends_y = []
    proc = root.find("bpmn:process", NS)
    for f in proc.findall("bpmn:sequenceFlow", NS):
        if f.get("targetRef") == "EndEvent_fin":
            edge = plane.find(f"bpmndi:BPMNEdge[@bpmnElement='{f.get('id')}']", NS)
            pts = [(int(w.get("x")), int(w.get("y"))) for w in edge.findall("di:waypoint", NS)]
            ends_y.append(pts[-1][1])
    assert len(ends_y) == 6
    assert len(set(ends_y)) == 6, f"puntos de entrada compartidos: {ends_y}"


def test_la_vista_inicial_muestra_el_alto_y_el_borde_izquierdo_y_el_panel_sabe_el_lane():
    # ca2d22a: con zoom mínimo, centrar el alto si cabe / partir del borde superior si no,
    # y alinear el borde izquierdo (el pool) en vez del 40 % del alto
    steps = [
        ActivityStep(id="a", label="Inicio", kind="start", partition="Cliente", next="b"),
        ActivityStep(id="b", label="Revisa", kind="user", partition="Operación", next="c"),
        ActivityStep(id="c", label="Fin", kind="end", partition="Operación"),
    ]
    xml = BpmnRenderer().render(_ir(steps, start="a", end="c"))
    page = render_bpmn_html(xml, "T", None)
    assert "var PAD = 28" in page
    assert "height + 2 * PAD <= outer.height" in page
    assert "(vb.inner.x - vb.x) * zoom" in page
    info = json.loads(re.search(r"var info = (\{.*?\});\n", page, re.S).group(1))
    assert info["Task_b"]["lane"] == "Operación"


def _annotations(root, parent=None):
    scope = parent if parent is not None else root
    return {el.get("id"): el.find("bpmn:text", NS).text
            for el in scope.findall("bpmn:textAnnotation", NS)}


def _associations(scope):
    return {el.get("targetRef"): el.get("sourceRef")
            for el in scope.findall("bpmn:association", NS)}


def _assert_annotations_sin_solapes(plane, annot_ids):
    shapes = {s.get("bpmnElement"): s for s in plane.findall("bpmndi:BPMNShape", NS)}
    # flow-node and annotation shapes only: lanes and the pool contain them by design
    boxes = {eid: _bounds(shapes[eid]) for eid in shapes
             if not eid.startswith(("Lane_", "Participant_"))}
    items = list(boxes.items())
    for i, (eid, (x, y, w, h)) in enumerate(items):
        for eid2, (x2, y2, w2, h2) in items[i + 1:]:
            assert x + w <= x2 or x2 + w2 <= x or y + h <= y2 or y2 + h2 <= y, f"{eid} se solapa con {eid2}"
    return shapes


def test_las_notas_de_los_pasos_son_textannotation_en_su_lane():
    # ftcourier: spec2viz dibujaba una TextAnnotation por paso con notes; specir no las emitía
    nota_larga = "Una nota bastante larga que no entra en una sola línea y debe envolverse dentro de su caja"
    steps = [
        ActivityStep(id="a", label="Inicio", kind="start", partition="Cliente",
                     notes="nota de a", next="b"),
        ActivityStep(id="b", label="Revisa", kind="user", partition="Operación",
                     notes=nota_larga, next="d"),
        ActivityStep(id="d", label="¿Sigue?", kind="decision", partition="Operación",
                     notes="nota del gateway", branches={"ok": "fin"}),
        ActivityStep(id="fin", label="Fin", kind="end", partition="Operación"),
    ]
    xml = BpmnRenderer().render(_ir(steps, start="a", end="fin"))
    root = _parse(xml)
    _check_structure(root)
    proc = root.find("bpmn:process", NS)
    anns = _annotations(root, proc)
    assert anns == {
        "TextAnnotation_a": "nota de a",
        "TextAnnotation_b": nota_larga,
        "TextAnnotation_d": "nota del gateway",
    }
    assocs = _associations(proc)
    assert assocs == {
        "TextAnnotation_a": "StartEvent_a",
        "TextAnnotation_b": "Task_b",
        "TextAnnotation_d": "Gateway_d",
    }
    plane = _plane(root, "Collaboration_1")
    shapes = _assert_annotations_sin_solapes(plane, set(anns))
    # cada anotación cuelga sobre su paso (y sobre la etiqueta, en un gateway) dentro de su lane
    refs = _lane_refs(proc)
    lane_of = {nid: name for name, nids in refs.items() for nid in nids}
    lane_id_of = {l.get("name"): l.get("id") for l in proc.find("bpmn:laneSet", NS).findall("bpmn:lane", NS)}
    for ann_id, node_id in assocs.items():
        ax, ay, aw, ah = _bounds(shapes[ann_id])
        nx, ny, nw, nh = _bounds(shapes[node_id])
        assert ay + ah <= ny, f"{ann_id} no está sobre {node_id}"
        assert aw <= 190 + 14
        lane_id = lane_id_of[lane_of[node_id]]
        lx, ly, lw, lh = _bounds(shapes[lane_id])
        assert lx < ax and ax + aw < lx + lw and ly < ay and ay + ah < ly + lh, f"{ann_id} fuera de su lane"
        suffix = ann_id.removeprefix("TextAnnotation_")
        edge = plane.find(f"bpmndi:BPMNEdge[@bpmnElement='Association_{suffix}']", NS)
        assert edge is not None
        pts = [(int(w.get("x")), int(w.get("y"))) for w in edge.findall("di:waypoint", NS)]
        assert len(pts) >= 2
        assert pts[0][0] == nx + nw // 2 and pts[-1][0] == nx + nw // 2
    # la nota larga envuelve: su caja crece en alto respecto de una de una línea
    assert _bounds(shapes["TextAnnotation_b"])[3] > _bounds(shapes["TextAnnotation_a"])[3]
    # el panel del visor muestra la nota junto al detalle
    page = render_bpmn_html(xml, "T", None)
    info = json.loads(re.search(r"var info = (\{.*?\});\n", page, re.S).group(1))
    assert info["Task_b"]["notes"] == [nota_larga]
    assert info["Gateway_d"]["notes"] == ["nota del gateway"]
    assert "(data.notes || [])" in page and "'Nota'" in page


def test_las_notas_tambien_van_dentro_de_los_subprocesos():
    steps = [
        ActivityStep(id="a", label="A", partition="Etapa 1", group="g1",
                     notes="nota interna de a", next="b"),
        ActivityStep(id="b", label="B", partition="Orquestación", group="g1",
                     notes="nota interna de b", next="c"),
        ActivityStep(id="c", label="C", partition="Cliente", notes="nota de c", next="d"),
        ActivityStep(id="d", label="D", partition="Equipo", group="g2", notes="nota interna de d"),
    ]
    ir = ActivityIR(title="T", start="a", end="fin", steps=steps, groups={
        "g1": ActivityGroup(id="g1", label="Modulo uno"),
        "g2": ActivityGroup(id="g2", label="Modulo dos"),
    })
    root = _parse(BpmnRenderer().render(ir))
    _check_structure(root)
    proc = root.find("bpmn:process", NS)
    subs = {el.get("id"): el for el in proc.findall("bpmn:subProcess", NS)}
    # cada anotación vive en el elemento de su plano: adentro del subProcess o en el proceso
    assert _annotations(root, subs["SubProcess_g1"]) == {
        "TextAnnotation_a": "nota interna de a", "TextAnnotation_b": "nota interna de b"}
    assert _annotations(root, subs["SubProcess_g2"]) == {"TextAnnotation_d": "nota interna de d"}
    assert _annotations(root, proc) == {"TextAnnotation_c": "nota de c"}
    assert _associations(subs["SubProcess_g1"]) == {
        "TextAnnotation_a": "Task_a", "TextAnnotation_b": "Task_b"}
    # DI en el plano de cada subproceso, dentro de la lane de su paso y sin solapes
    for sub_id, expects in (("SubProcess_g1", {"Task_a": "Etapa 1", "Task_b": "Orquestación"}),
                            ("SubProcess_g2", {"Task_d": "Equipo"})):
        plane = _plane(root, sub_id)
        ann_ids = {aid for aid in _annotations(root, subs[sub_id])}
        shapes = _assert_annotations_sin_solapes(plane, ann_ids)
        for ann_id in ann_ids:
            assert f"Association_{ann_id.removeprefix('TextAnnotation_')}_di" in {
                e.get("id") for e in plane.findall("bpmndi:BPMNEdge", NS)}
        refs = _lane_refs(subs[sub_id])
        lane_id_of = {l.get("name"): l.get("id") for l in subs[sub_id].find("bpmn:laneSet", NS).findall("bpmn:lane", NS)}
        for node_id, lane_name in expects.items():
            ann_id = f"TextAnnotation_{node_id.removeprefix('Task_')}"
            ax, ay, aw, ah = _bounds(shapes[ann_id])
            lx, ly, lw, lh = _bounds(shapes[lane_id_of[lane_name]])
            assert refs[lane_name] >= {node_id}
            assert lx < ax and ax + aw < lx + lw and ly < ay and ay + ah < ly + lh, f"{ann_id} fuera de su lane"
    # el paso de afuera dibuja su anotación en el plano principal
    top = _plane(root, "Process_1")
    assert "TextAnnotation_c" in {s.get("bpmnElement") for s in top.findall("bpmndi:BPMNShape", NS)}
