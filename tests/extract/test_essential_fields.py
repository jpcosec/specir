"""M2a: the extractors write of each element only what ESENCIAL says (m2-lo-esencial.md)."""

from __future__ import annotations

from pathlib import Path

import pytest
from extraction import extracted, new_project

from specir.extract import ExtractionReport, extract
from specir.extract.plan import ESENCIAL, PROVENANCE

#: Fields of a document that are not the model's own (storage and edge envelope).
ENVELOPE = {"attributes"}
REMOVED = {"framework", "serializer", "component", "kind", "event", "statement"}


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, ExtractionReport]:
    root = new_project(tmp_path_factory.mktemp("essential"))
    return root, extract(root)


def test_no_extracted_node_carries_a_field_outside_the_essential_table(project) -> None:
    root, _ = project
    nodes = [d for d in extracted(root).values() if d.model_name != "RelationDoc"]
    assert nodes
    for doc in nodes:
        allowed = set(ESENCIAL[doc.model_name]) | set(PROVENANCE)
        # the store reads back the model's defaults, so "not written" means empty
        written = {k for k, v in doc.payload.items() if v not in ("", [], {}, None)}
        assert written <= allowed, (doc.name, sorted(written - allowed))
        assert not {k for k in REMOVED if doc.payload.get(k)}, doc.name
        assert doc.payload["title"], doc.name


def test_the_api_operation_keeps_method_and_route(project) -> None:
    root, _ = project
    operations = [d for d in extracted(root).values() if d.model_name == "ApiOperationDoc"]
    assert operations
    for doc in operations:
        assert doc.payload["method"] and doc.payload["route"], doc.name


def test_no_relation_carries_sitios(project) -> None:
    root, _ = project
    relations = [d for d in extracted(root).values() if d.model_name == "RelationDoc"]
    assert relations
    for doc in relations:
        assert not doc.payload["attributes"].get("sitios"), doc.name


def test_a_planned_relation_drops_sitios_and_a_planned_node_drops_the_rest() -> None:
    from specir.extract.plan import Planned

    edge = Planned("RelationDoc", "e", {"title": "t"}, "observado", "rule", [], {"sitios": ["a.py:1"], "field": "x"})
    assert "sitios" not in edge.payload()["attributes"] and edge.payload()["attributes"]["field"] == "x"
    node = Planned("HandlerDoc", "h", {"title": "t", "description": "d", "framework": "drf", "symbol": "A.b"}, "observado", "rule")
    assert "framework" not in node.payload() and node.payload()["symbol"] == "A.b"
    assert node.payload()["description"] == "d"  # it carries the anchor names until M2b
