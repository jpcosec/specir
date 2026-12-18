"""Exportes ejecutables de un statechart (`--renderer scxml` / `python-statemachine`):
un spec sintetico con compuesto, paralelo e historia sale de la vista resuelta como
SCXML 1.0 que valida contra el esquema del W3C y como una maquina de python-statemachine
3.x que se ejecuta pasando por las regiones paralelas.
"""

from __future__ import annotations

import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from specir.visual.exceptions import RenderError
from specir.visual.render_file import render_to_file
from specir.visual.renderers import render
from specir.visual.renderers.scxml import SCXML_NS

SPEC = textwrap.dedent(
    """\
    id: job.flow
    title: Job
    type: state
    version: "0.1"
    data:
      entity: Job
      initial: work
      states:
        - id: work
          label: Work
          parallel: true
          contains: [r1, r2]
        - id: r1
          label: R1
          initial: a
          contains: [a, h, b]
          onentry: [enter_r1]
        - id: a
          label: A
        - id: b
          label: B
          final: true
          donedata: {outcome: ready}
        - id: h
          label: H
          history: deep
        - id: r2
          label: R2
          initial: p
          contains: [p, q]
        - id: p
          label: P
        - id: q
          label: Q
          final: true
        - id: done
          label: Done
          final: true
      transitions:
        - from: a
          to: b
          event: approve
          cond: paid
          action: send_receipt
        - from: p
          to: q
          event: finish_r2
        - from: r1
          to: h
          event: pause
          type: internal
        - from: work
          to: done
          cond: both_done
    """
)


@pytest.fixture()
def spec(tmp_path: Path) -> Path:
    p = tmp_path / "job.yml"
    p.write_text(SPEC, encoding="utf-8")
    return p


def _scxml(spec: Path, tmp_path: Path) -> tuple[str, ET.Element]:
    out = render_to_file(spec, out=tmp_path / "out", renderer="scxml")
    assert out.suffix == ".scxml" and out.name == "job.scxml"
    text = out.read_text(encoding="utf-8")
    return text, ET.fromstring(text)


def _one(root: ET.Element, path: str) -> ET.Element:
    el = root.find(path, {"s": SCXML_NS})
    assert el is not None, f"falta {path} en {ET.tostring(root, encoding='unicode')}"
    return el


def test_scxml_desde_la_vista_resuelta(spec, tmp_path):
    text, root = _scxml(spec, tmp_path)
    assert text.startswith('<?xml version="1.0"')
    assert root.tag == f"{{{SCXML_NS}}}scxml"
    assert root.get("version") == "1.0" and root.get("initial") == "work"

    parallel = _one(root, "s:parallel[@id='work']")
    r1 = _one(parallel, "s:state[@id='r1']")
    assert r1.get("initial") == "a"  # inicial del compuesto, no del documento
    assert _one(r1, "s:onentry/s:log").get("expr") == "enter_r1"

    transition = _one(r1, "s:state[@id='a']/s:transition")
    assert transition.get("event") == "approve" and transition.get("cond") == "paid"
    assert transition.get("target") == "b"
    assert _one(transition, "s:log").get("expr") == "send_receipt"

    history = _one(r1, "s:history[@id='h']")
    assert history.get("type") == "deep"
    assert _one(history, "s:transition").get("target") == "a"  # vuelve a la inicial de r1

    final = _one(r1, "s:final[@id='b']")
    param = _one(final, "s:donedata/s:param")
    assert param.get("name") == "outcome" and "ready" in param.get("expr")

    internal = _one(r1, "s:transition[@event='pause']")
    assert internal.get("type") == "internal" and internal.get("target") == "h"

    eventless = _one(parallel, "s:transition[@target='done']")
    assert eventless.get("event") is None and eventless.get("cond") == "both_done"


def test_scxml_valida_contra_el_esquema_del_w3c(spec, tmp_path):
    xmlschema = pytest.importorskip("xmlschema")
    text, _root = _scxml(spec, tmp_path)
    try:
        schema = xmlschema.XMLSchema("https://www.w3.org/2011/04/SCXML/scxml.xsd")
    except Exception as exc:  # sin red no hay esquema que bajar: se declara y se salta
        pytest.skip(f"esquema SCXML del W3C no descargable: {exc}")
    schema.validate(text)


def test_python_statemachine_desde_la_vista_resuelta_se_ejecuta(spec, tmp_path):
    pytest.importorskip("statemachine")
    out = render_to_file(spec, out=tmp_path / "out", renderer="python-statemachine")
    assert out.suffix == ".py" and out.name == "job.py"
    source = out.read_text(encoding="utf-8")
    compile(source, str(out), "exec")  # python valido aunque falte la libreria
    namespace: dict = {}
    exec(compile(source, str(out), "exec"), namespace)
    machine_cls = next(v for v in namespace.values() if isinstance(v, type) and v.__name__ == "JobMachine")

    machine = machine_cls()
    active = {state.id for state in machine.configuration}
    assert {"work", "r1", "a", "r2", "p"} <= active  # ambas regiones paralelas, en su inicial

    machine.approve()
    active = {state.id for state in machine.configuration}
    assert "b" in active and "a" not in active

    machine.finish_r2()
    active = {state.id for state in machine.configuration}
    assert "q" in active and "p" not in active


def test_python_statemachine_conserva_paralelo_historia_y_eventless(spec, tmp_path):
    out = render_to_file(spec, out=tmp_path / "out", renderer="python-statemachine")
    source = out.read_text(encoding="utf-8")
    assert "class work(State.Parallel" in source
    assert "HistoryState(HistoryType.DEEP)" in source
    assert "work.r1.a.to(work.r1.b" in source
    assert "auto_work_done" in source  # la transicion sin evento recibe un evento sintetico
    assert "type=internal" in source  # declarado, sin equivalente en la libreria
    assert "def paid(self)" in source and "def send_receipt(self)" in source  # stubs de cond/action


def test_ambos_renderers_salen_de_la_vista_y_rechazan_otro_tipo():
    def node(element, data=None):
        return {"doc": f"st/SpecNodeDoc/order.{element}", "element": element, "title": element.title(),
                "label": element.title(), "data": data or {}}

    view = {
        "diagram_type": "state", "title": "Order",
        "nodes": [node("open", {"initial": True}), node("closed")],
        "links": [{
            "source": "st/SpecNodeDoc/order.open", "target": "st/SpecNodeDoc/order.closed",
            "relation": "transitions_to", "data": {"event": "finish", "type": "internal"},
        }],
    }
    scxml = render(view, "scxml")
    assert 'event="finish" type="internal" target="closed"' in scxml
    source = render(view, "python-statemachine")
    assert "finish = open.to(closed)" in source
    with pytest.raises(RenderError):
        render({"diagram_type": "component", "nodes": [], "links": []}, "scxml")
    with pytest.raises(RenderError):
        render({"diagram_type": "component", "nodes": [], "links": []}, "python-statemachine")
