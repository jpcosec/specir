"""The BPMN notation specIR distributes (`bpmn`, seeded by `specir.install` like the UML ones):
it declares the BPMN 2.0 standard, draws an activity spec with BPMN events, tasks and gateways,
and puts each step's partition in a lane. The same activity keeps resolving with the UML
activity notation."""

from __future__ import annotations

import shutil
from pathlib import Path

from specir.install import install, notations_dir
from specir.visual.notation_style import load_notation

ACTIVITY = Path(__file__).resolve().parent.parent / "visual" / "fixtures" / "spec2viz" / "tests" / "fixtures" / "activity.lanes.yml"

#: element id -> BPMN glyph id, per class of step in `activity.lanes.yml`
EXPECTED_GLYPHS = {
    "__initial": "start-event",
    "end": "end-event",
    "review": "decision-gateway",
    "joined": "merge-gateway",
    "open_pr": "task",
    "rework": "task",
    "deploy": "task",
    "verify": "task",
}


def _resolved_view(root: Path, notation) -> dict:
    """Sync `activity.lanes.yml` into the store at `root` with `notation` and resolve its view."""
    import sldb.api as api
    from sldb.api import resolve_view
    from sldb.api import SpecSync

    api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(ACTIVITY, root / "docs" / ACTIVITY.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=notation)
    return resolve_view(root / ".sldb", report.spec_id, strict=True)


def test_bpmn_notation_declares_standard_and_partition_lanes() -> None:
    notation = load_notation(notations_dir() / "bpmn.yml")
    assert notation.name == "bpmn"
    assert notation.diagram_type == "activity"
    assert notation.standard is not None
    assert notation.standard.name == "BPMN"
    assert notation.standard.version == "2.0"
    assert notation.layout == {"kind": "partition-lanes", "by": "partition", "direction": "LR"}
    assert [glyph.id for glyph in notation.glyphs] == [
        "start-event", "end-event", "timer-event", "message-event", "decision-gateway", "merge-gateway",
        "user-task", "service-task", "manual-task", "send-task", "receive-task", "script-task", "task",
    ]
    assert notation.relations == ["next", "branch"]
    # BPMN 2.0: el evento de inicio es un circulo hueco (shape `circle`), no relleno
    assert notation.glyphs[0].shape == "circle"


def test_activity_with_partitions_resolves_with_bpmn_and_no_gaps(tmp_path: Path) -> None:
    root = tmp_path / "scratch"
    import sldb.api as api

    api.init_store(root)
    report = install(root / ".sldb")
    assert "bpmn" in report.notations
    seeded = root / "sldb" / "notations" / "bpmn"
    assert (seeded / "notation.md").is_file()
    assert len(list((seeded / "glyphs").glob("*.md"))) == 13
    assert len(list((seeded / "links").glob("*.md"))) == 2
    assert "standard:" in (seeded / "notation.md").read_text(encoding="utf-8")

    (root / "docs").mkdir()
    copy = Path(shutil.copy(ACTIVITY, root / "docs" / ACTIVITY.name))
    from sldb.api import resolve_view
    from sldb.api import SpecSync

    synced = SpecSync(root / ".sldb").sync(copy, notation="bpmn")
    view = resolve_view(root / ".sldb", synced.spec_id, strict=True)

    assert view["notation"] == "NotationDoc:bpmn"
    assert view["gaps"] == []
    assert view["layout"]["kind"] == "partition-lanes"
    assert view["layout"]["by"] == "partition"

    glyph_by_element = {node["element"]: node["glyph"] for node in view["nodes"]}
    assert glyph_by_element == {element: f"GlyphDoc:bpmn.{glyph}" for element, glyph in EXPECTED_GLYPHS.items()}
    # every class of step gets its own glyph: start and end events, both gateways and the task
    assert len({glyph.split(".", 1)[1] for glyph in glyph_by_element.values()}) == 5

    partitions = {node["data"]["partition"] for node in view["nodes"] if node["data"].get("partition")}
    assert {"Dev", "Approver"} <= partitions


#: step `kind` (el campo que distingue tipos el exporte BPMN, `renderers/bpmn.py`)
#: -> (glifo BPMN, forma, icono) para eventos intermedios y tareas tipadas
TYPED_STEPS = {
    "wait": ("timer", "timer-event", "circle", "inbox"),
    "notify": ("message", "message-event", "circle", "mail"),
    "review": ("user", "user-task", "rounded-box", "user"),
    "deploy": ("service", "service-task", "rounded-box", "server"),
    "handle": ("manual", "manual-task", "rounded-box", "laptop"),
    "send_out": ("send", "send-task", "rounded-box", "message-square"),
    "receive_in": ("receive", "receive-task", "rounded-box", "inbox"),
    "run_script": ("script", "script-task", "rounded-box", "file-text"),
}


def _typed_activity_spec() -> str:
    steps = list(TYPED_STEPS)
    lines = [
        "id: typed.flow",
        "title: Typed flow",
        "type: activity",
        'version: "0.1"',
        "data:",
        f"  start: {steps[0]}",
        "  steps:",
    ]
    for index, element in enumerate(steps):
        kind = TYPED_STEPS[element][0]
        lines.append(f"    {element}:")
        lines.append(f"      label: {element.replace('_', ' ').title()}")
        lines.append(f"      kind: {kind}")
        if index + 1 < len(steps):
            lines.append(f"      next: {steps[index + 1]}")
    lines.append("  end: done")
    return "\n".join(lines) + "\n"


def test_typed_events_and_tasks_each_get_their_glyph_by_kind(tmp_path: Path) -> None:
    """Una actividad con un evento timer, uno message y tareas tipadas (user, service,
    manual, send, receive, script) se resuelve strict y sin huecos con la notacion bpmn,
    y cada paso cae en su glifo por su `kind`; el inicio usa el circulo hueco."""
    root = tmp_path / "scratch"
    import sldb.api as api
    from sldb.api import resolve_view
    from sldb.api import SpecSync

    api.init_store(root)
    report = install(root / ".sldb")
    assert "bpmn" in report.notations
    (root / "docs").mkdir()
    spec = root / "docs" / "typed.flow.yml"
    spec.write_text(_typed_activity_spec(), encoding="utf-8")
    synced = SpecSync(root / ".sldb").sync(spec, notation="bpmn")
    view = resolve_view(root / ".sldb", synced.spec_id, strict=True)

    assert view["gaps"] == []
    nodes = {node["element"]: node for node in view["nodes"]}
    assert nodes["__initial"]["glyph"] == "GlyphDoc:bpmn.start-event"
    assert nodes["__initial"]["shape"] == "circle"
    assert nodes["done"]["glyph"] == "GlyphDoc:bpmn.end-event"
    for element, (_kind, glyph_id, shape, icon) in TYPED_STEPS.items():
        node = nodes[element]
        assert node["glyph"] == f"GlyphDoc:bpmn.{glyph_id}", element
        assert node["shape"] == shape, element
        assert node["style"]["icon"] == icon, element
    expected_glyphs = {glyph_id for _kind, glyph_id, _shape, _icon in TYPED_STEPS.values()}
    assert len(expected_glyphs) == len(TYPED_STEPS)


def test_same_activity_still_resolves_with_the_uml_activity_notation(tmp_path: Path) -> None:
    view = _resolved_view(tmp_path / "scratch", notations_dir() / "activity.yml")

    assert view["notation"] == "NotationDoc:activity"
    assert view["gaps"] == []
    glyph_by_element = {node["element"]: node["glyph"] for node in view["nodes"]}
    assert glyph_by_element["__initial"] == "GlyphDoc:activity.start"
    assert glyph_by_element["end"] == "GlyphDoc:activity.end"
    assert glyph_by_element["review"] == "GlyphDoc:activity.decision"
    assert glyph_by_element["joined"] == "GlyphDoc:activity.merge"
    assert glyph_by_element["open_pr"] == "GlyphDoc:activity.action"
