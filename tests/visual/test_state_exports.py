"""Exportes de un diagrama `state` (tarea e8-40): un spec sintetico con compuesto, accion en una
transicion e inicial interna sale sin error en json, plantuml y mermaid, desde la vista resuelta.

- `json`: sale del spec cargado (la vista no trae `entity`); su payload conserva la forma de
  siempre y `render_to_file` no lo concatena con la cabecera de procedencia.
- inicial interna: un hijo de un compuesto marcado `initial` (en la vista resuelta,
  `data.initial`; el YAML de sldb solo declara la inicial del diagrama, que debe ser de primer
  nivel) sale como `[*] --> hijo` dentro del bloque del compuesto.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

import pytest
from click.testing import CliRunner

from specir.cli import main
from specir.visual.lint_mermaid import lint_mermaid
from specir.visual.render_file import _resolved_view, render_to_file
from specir.visual.renderers.json_out import JsonRenderer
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


def test_json_export_of_a_state_spec_does_not_fail(spec, tmp_path):
    out = render_to_file(spec, out=tmp_path / "out", renderer="json")
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["initial"] == "open"
    states = {s["id"]: s for s in payload["states"]}
    assert states["open"]["contains"] == ["pending", "done_inside"]
    transitions = payload["transitions"]
    assert transitions[0]["event"] == "finish" and transitions[0]["action"] == "notify_customer" and transitions[0]["type"] == "external"
    assert transitions[1]["action"] == "send_receipt" and transitions[1]["cond"] == "paid"
    # el renderer `json`, directo sobre un dict (la vista), lo devuelve tal cual
    assert JsonRenderer().render({"ok": True}) == {"ok": True}


def test_plantuml_view_draws_the_composite(spec):
    out = view_to_plantuml(_resolved_view(spec))
    assert 'state "Open" as open {' in out
    assert 'state "Pending" as pending' in out
    assert 'state "Done Inside" as done_inside' in out
    assert "open --> closed : finish / notify_customer" in out
    assert "pending --> done_inside : approve [paid] / send_receipt" in out
    assert "[*] --> open" in out


def test_mermaid_view_draws_action_and_initial(spec):
    out = view_to_mermaid(_resolved_view(spec))
    assert "finish / notify_customer" in out
    assert "approve [paid] / send_receipt" in out
    assert "[*] --> open" in out
    assert lint_mermaid(out, check_html=False) == []


def _view_with_internal_initial() -> dict:
    def node(element, label, data=None, markers=None):
        return {
            "doc": f"st/SpecNodeDoc/state.synthetic40.{element}",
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
