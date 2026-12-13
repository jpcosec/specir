"""Exportes de un diagrama `state` (tarea e8-40): un spec sintetico con compuesto, accion en una
transicion e inicial interna sale sin error en json, plantuml y mermaid.

- `json`: el renderer devolvia la IR dataclass tal cual y `render_to_file` reventaba con
  `TypeError` al concatenarla con la cabecera de procedencia.
- `plantuml` (IR): no dibujaba los estados compuestos (`contains`).
- `mermaid` (IR): omitia la accion (`/ action`) de la transicion.
- inicial interna: un hijo de un compuesto marcado `initial` (en la vista resuelta,
  `data.initial`; el YAML de sldb solo declara la inicial del diagrama, que debe ser de primer
  nivel) sale como `[*] --> hijo` dentro del bloque del compuesto, en ambos caminos.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

import pytest
from click.testing import CliRunner
from sldb.api.notations import load_spec, validate_spec

from specir.cli import main
from specir.visual.compilers import compile_ir
from specir.visual.ir import StateIR, StateNode, Transition
from specir.visual.lint_mermaid import lint_mermaid
from specir.visual.render_file import render_to_file
from specir.visual.renderers.json_out import JsonRenderer
from specir.visual.renderers.mermaid import MermaidRenderer
from specir.visual.renderers.plantuml import PlantUMLRenderer
from specir.visual.renderers.view_mermaid import view_to_mermaid
from specir.visual.renderers.view_d2 import view_to_d2
from specir.visual.renderers.view_plantuml import view_to_plantuml

SPEC = textwrap.dedent(
    """\
    id: state.synthetic40
    title: Synthetic Life
    type: state
    version: "0.1"
    data:
      entity: Order
      initial: open
      states:
        - id: open
          label: Open
          contains: [pending, done_inside]
        - id: pending
          label: Pending
        - id: done_inside
          label: Done Inside
        - id: closed
          label: Closed
      transitions:
        - from: open
          to: closed
          event: finish
          action: notify_customer
        - from: pending
          to: done_inside
          event: approve
          cond: paid
          action: send_receipt
    """
)


@pytest.fixture()
def spec(tmp_path: Path) -> Path:
    p = tmp_path / "state.yml"
    p.write_text(SPEC, encoding="utf-8")
    return p


def _ir(spec: Path) -> StateIR:
    diagram = load_spec(spec)
    validate_spec(diagram)
    return compile_ir(diagram)


def test_json_export_of_a_state_spec_does_not_fail(spec, tmp_path):
    out = render_to_file(spec, out=tmp_path / "out", renderer="json")
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["initial"] == "open"
    states = {s["id"]: s for s in payload["states"]}
    assert states["open"]["contains"] == ["pending", "done_inside"]
    transitions = payload["transitions"]
    assert transitions[0]["event"] == "finish" and transitions[0]["action"] == "notify_customer" and transitions[0]["type"] == "external"
    assert transitions[1]["action"] == "send_receipt" and transitions[1]["cond"] == "paid"
    # el renderer, directo sobre la IR dataclass, tambien devuelve un dict serializable
    assert json.loads(json.dumps(JsonRenderer().render(_ir(spec))))["entity"] == "Order"


def test_plantuml_ir_draws_the_composite(spec):
    out = PlantUMLRenderer().render(_ir(spec))
    assert 'state "Open" as open {' in out
    assert 'state "Pending" as pending' in out
    assert 'state "Done Inside" as done_inside' in out
    assert out.rindex("}") < out.index("open --> closed")  # el bloque cierra antes de las transiciones
    assert "open --> closed : finish / notify_customer" in out
    assert "pending --> done_inside : approve [paid] / send_receipt" in out
    assert "[*] --> open" in out


def test_mermaid_ir_draws_action_and_internal_initial():
    ir = StateIR(
        title="T",
        entity="Order",
        initial="open",
        states=[
            StateNode(id="open", label="Open", contains=["pending", "done_inside"]),
            StateNode(id="pending", label="Pending", initial=True),
            StateNode(id="done_inside", label="Done Inside"),
            StateNode(id="closed", label="Closed"),
        ],
        transitions=[Transition(from_="open", to="closed", event="finish", action="notify_customer")],
    )
    out = MermaidRenderer().render(ir)
    assert "finish / notify_customer" in out
    # la inicial interna va dentro del bloque del compuesto, y la del diagrama fuera
    block = out.split('state "Open" as open {')[1].split("}")[0]
    assert "[*] --> pending" in block
    assert out.count("[*] -->") == 2 and "    [*] --> open" in out
    assert lint_mermaid(out) == []


def test_plantuml_ir_draws_internal_initial():
    ir = StateIR(
        title="T",
        entity="Order",
        initial="open",
        states=[
            StateNode(id="open", label="Open", contains=["pending", "done_inside"]),
            StateNode(id="pending", label="Pending", initial=True),
            StateNode(id="done_inside", label="Done Inside"),
        ],
        transitions=[Transition(from_="pending", to="done_inside", event="approve")],
    )
    out = PlantUMLRenderer().render(ir)
    block = out.split('state "Open" as open {')[1].split("}")[0]
    assert "[*] --> pending" in block
    assert out.count("[*] -->") == 2


def _view_with_internal_initial() -> dict:
    def node(element, label, data=None, markers=None):
        return {
            "doc": f"SpecNodeDoc:state.synthetic40.{element}",
            "element": element,
            "title": label,
            "label": label,
            "data": data or {},
            "markers": markers or [],
        }

    nodes = [
        node("open", "Open", {"initial": True}, [{"id": "initial"}]),
        node("pending", "Pending", {"initial": True}, [{"id": "initial"}]),
        node("done_inside", "Done Inside"),
        node("closed", "Closed"),
    ]
    docs = {n["element"]: n["doc"] for n in nodes}

    def link(source, target, relation, draw="line", data=None, label=""):
        return {
            "source": docs[source], "target": docs[target], "relation": relation,
            "draw": draw, "data": data or {}, "label": label,
        }

    return {
        "diagram_type": "state",
        "nodes": nodes,
        "links": [
            link("open", "pending", "contains", draw="nest"),
            link("open", "done_inside", "contains", draw="nest"),
            link("pending", "done_inside", "transitions_to",
                 data={"event": "approve", "cond": "paid", "action": "send_receipt"}, label="approve"),
        ],
    }


def test_view_plantuml_and_mermaid_draw_the_internal_initial():
    view = _view_with_internal_initial()
    for out in (view_to_plantuml(view), view_to_mermaid(view)):
        block = out.split("as open {")[1].split("}")[0]
        assert "[*] --> pending" in block, out
        assert "send_receipt" in out  # la accion no se pierde camino a mermaid/plantuml
    assert lint_mermaid(view_to_mermaid(view)) == []


def test_view_without_on_guard_alias_reads_event_and_cond():
    # una vista solo con los nombres SCXML (`event`/`cond`), sin `on`/`guard` ni label compuesto:
    # los tres exportes de vista componen el rotulo desde `event`/`cond`/`action`.
    view = _view_with_internal_initial()
    link = view["links"][2]
    link["data"] = {"event": "approve", "cond": "paid", "action": "send_receipt"}
    link["label"] = ""
    for out in (view_to_plantuml(view), view_to_mermaid(view), view_to_d2(view)):
        assert "approve [paid]" in out, out
        assert "send_receipt" in out, out


def test_render_help_no_longer_warns_to_quote_the_on_key():
    r = CliRunner().invoke(main, ["diagram", "render", "--help"])
    assert r.exit_code == 0
    assert '"on":' not in r.output
