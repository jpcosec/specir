"""The BPMN notation specIR distributes (`bpmn`, seeded by `specir.install` like the UML ones):
it declares the BPMN 2.0 standard, draws an activity spec with BPMN events, tasks and gateways,
and puts each step's partition in a lane. The same activity keeps resolving with the UML
activity notation."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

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
    from sldb.api.notations import SpecSync, resolve_view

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
    assert [glyph.id for glyph in notation.glyphs] == ["start-event", "end-event", "decision-gateway", "merge-gateway", "task"]
    assert notation.relations == ["next", "branch"]


def test_activity_with_partitions_resolves_with_bpmn_and_no_gaps(tmp_path: Path) -> None:
    root = tmp_path / "scratch"
    import sldb.api as api

    api.init_store(root)
    report = install(root / ".sldb")
    assert "bpmn" in report.notations
    seeded = root / "sldb" / "notations" / "bpmn"
    assert (seeded / "notation.md").is_file()
    assert len(list((seeded / "glyphs").glob("*.md"))) == 5
    assert len(list((seeded / "links").glob("*.md"))) == 2
    assert "standard:" in (seeded / "notation.md").read_text(encoding="utf-8")

    (root / "docs").mkdir()
    copy = Path(shutil.copy(ACTIVITY, root / "docs" / ACTIVITY.name))
    from sldb.api.notations import SpecSync, resolve_view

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
