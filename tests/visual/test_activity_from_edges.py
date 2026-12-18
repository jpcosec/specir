"""`activity_from_edges` and `render_to_file` with an in-memory spec: real renders, no mocks."""

from __future__ import annotations

import pytest

from specir.visual import activity_from_edges, render_to_file

EDGES = [
    {"source_id": "lc/ritual-a", "target_id": "lc/ritual-b", "relation_type": "advance"},
    {"source_id": "lc/ritual-b", "target_id": "lc/ritual-c", "relation_type": "advance",
     "condition": "tests pass", "attributes": {"manual": True}},
    {"source_id": "lc/ritual-c", "target_id": "lc/cerrada", "relation_type": "close",
     "attributes": {"terminal": True}},
]


def _spec():
    return activity_from_edges(EDGES, spec_id="flujo", title="Flujo", partition="Ciclo",
                               step_label=lambda n: "Ritual " + n.removeprefix("ritual-"))


def test_one_step_per_node_one_branch_per_edge():
    spec = _spec()
    steps = spec["data"]["steps"]
    assert spec["type"] == "activity" and spec["id"] == "flujo"
    assert set(steps) == {"ritual-a", "ritual-b", "ritual-c", "cerrada", "fin-close"}
    assert steps["ritual-a"]["label"] == "Ritual a" and steps["ritual-a"]["partition"] == "Ciclo"
    assert steps["ritual-a"]["branches"] == {"advance": "ritual-b"}
    assert steps["ritual-b"]["branches"] == {"advance [tests pass] (manual)": "ritual-c"}
    assert steps["ritual-c"]["branches"] == {"close": "fin-close"}
    assert steps["fin-close"]["next"] == "fin"
    assert spec["data"]["start"] == "ritual-a" and spec["data"]["end"] == "fin"


def test_long_condition_is_left_out_and_repeated_key_is_numbered():
    edges = [
        {"source_id": "a", "target_id": "b", "relation_type": "go", "condition": "x" * 41},
        {"source_id": "a", "target_id": "c", "relation_type": "go"},
    ]
    spec = activity_from_edges(edges, spec_id="s", title="S")
    assert spec["data"]["steps"]["a"]["branches"] == {"go": "b", "go (2)": "c"}


def test_same_name_for_two_nodes_is_an_error():
    edges = [{"source_id": "x/a", "target_id": "y/a", "relation_type": "go"}]
    with pytest.raises(ValueError, match="x/a.*y/a"):
        activity_from_edges(edges, spec_id="s", title="S")


def test_render_to_file_with_a_dict_names_the_output_by_id(tmp_path):
    out = render_to_file(_spec(), tmp_path, renderer="bpmn")
    assert out.name == "flujo.bpmn"
    xml = out.read_text(encoding="utf-8")
    assert "spec en memoria flujo" in xml
    for step in _spec()["data"]["steps"]:
        assert f'id="Task_{step}"' in xml, step


def test_bpmn_ids_are_stable_and_ncnames(tmp_path):
    edges = [{"source_id": "a b", "target_id": "c", "relation_type": "go"}]
    spec = activity_from_edges(edges, spec_id="estable", title="E")
    first = render_to_file(spec, tmp_path / "1", renderer="bpmn").read_text(encoding="utf-8")
    second = render_to_file(spec, tmp_path / "2", renderer="bpmn").read_text(encoding="utf-8")
    assert 'id="Task_a_b"' in first and 'id="StartEvent_a_b"' in first
    assert 'id="EndEvent_fin"' in first
    assert first == second


def test_addresses_old_and_canonical_name_the_same_step_and_start_can_be_given():
    """deskops' edges use `RitualDoc:ritual-x` (old) or `st/RitualDoc/ritual-x`; both are the step
    `ritual-x`. In a cycle every step is reached, so `start` is given."""
    edges = [
        {"source_id": "RitualDoc:ritual-closeout", "target_id": "st/RitualDoc/ritual-execution", "relation_type": "reopens"},
        {"source_id": "st/RitualDoc/ritual-execution", "target_id": "RitualDoc:ritual-closeout", "relation_type": "closes"},
    ]
    spec = activity_from_edges(edges, spec_id="ciclo", title="Ciclo", start="RitualDoc:ritual-execution")
    assert set(spec["data"]["steps"]) == {"ritual-closeout", "ritual-execution"}
    assert spec["data"]["start"] == "ritual-execution"
    assert activity_from_edges(edges, spec_id="ciclo", title="Ciclo")["data"]["start"] == "ritual-closeout"
    with pytest.raises(ValueError):
        activity_from_edges(edges, spec_id="ciclo", title="Ciclo", start="ritual-otro")
