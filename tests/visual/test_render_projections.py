"""How specIR's renderers draw the resolved view: the kind scale of `vega` and the selector of
renderers.

- `vega` lists the kinds in order of first appearance.
- The selector has nine renderers (HTML comes from graph_ui's reader: `reader-html`).
- A resolved state view draws its initial state and no `*` pseudostate: a transition without a
  named source state only exists in the graph projection, not in a SpecDoc's view.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "models"))  # blog.py, for conftest's blog fixtures

import pytest  # noqa: E402

from specir.visual.lint_mermaid import lint_mermaid  # noqa: E402
from specir.visual.render_file import _resolved_view  # noqa: E402
from specir.visual.renderers import EXT_MAP, RENDERER_MAP, render  # noqa: E402
from specir.visual.renderers.mermaid import ANY_STATE_ID  # noqa: E402

MATRIX = HERE / "fixtures" / "spec2viz" / "examples" / "matrix" / "example.yml"
STATE = HERE / "fixtures" / "spec2viz" / "tests" / "fixtures" / "state.quotation.yml"


def test_vega_lists_the_kinds_in_order_of_first_appearance():
    payload = render(_resolved_view(MATRIX), "vega")
    scale = next(s for s in payload["scales"] if s["name"] == "kindColor")
    spans = next(d for d in payload["data"] if d["name"] == "spans")["values"]
    assert scale["domain"] == list(dict.fromkeys(span["kind"] for span in spans))


def test_the_selector_has_the_nine_renderers():
    from specir.visual.commands import DIAGRAM_RENDERERS
    from specir.visual.exceptions import RenderError

    nine = ("plantuml", "mermaid", "vega", "d2", "bpmn", "reader-html", "json", "scxml", "python-statemachine")
    assert tuple(DIAGRAM_RENDERERS) == nine
    assert set(RENDERER_MAP) == set(EXT_MAP) == set(nine)
    for removed in ("antonia-html", "tree", "graph"):
        with pytest.raises(RenderError):
            render({"diagram_type": "state"}, removed)


def test_a_resolved_state_view_draws_no_any_state_pseudostate():
    view = _resolved_view(STATE)
    for name in ("mermaid", "plantuml", "d2"):
        out = render(view, name)
        assert ANY_STATE_ID not in out, name
    mermaid = render(view, "mermaid")
    assert "stateDiagram-v2" in mermaid and "[*] -->" in mermaid
    assert lint_mermaid(mermaid, check_html=False) == []
