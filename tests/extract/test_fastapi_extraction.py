"""The FastAPI extractor: routes with prefix, Pydantic fields, a handler that calls a service, a
security dependency, and the same project read once more through its OpenAPI document."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import REPO, sldb, tree_digest
from extraction import extracted, triples

from specir.extract import ExtractionReport, extract_fastapi
from sldb.api import code_facts
from specir.extract.facts import Facts
from specir.extract.fastapi import find_openapi, interpret_fastapi, read_openapi

FIXTURE = REPO / "tests" / "fixtures" / "fastapi_app"


def new_fastapi_project(base: Path) -> Path:
    root = base / "fastapi_app"
    shutil.copytree(FIXTURE, root, ignore=shutil.ignore_patterns("__pycache__"))
    sldb("stores", "init", "--path", str(root), cwd=root)
    done = subprocess.run([sys.executable, "-m", "specir.install", "--store", str(root / ".sldb")], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        pytest.fail(f"specir.install failed ({done.returncode}):\n{done.stdout}\n{done.stderr}")
    return root


@pytest.fixture(scope="module")
def static(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, ExtractionReport]:
    root = new_fastapi_project(tmp_path_factory.mktemp("fastapi"))
    return root, extract_fastapi(root, openapi=[])


@pytest.fixture(scope="module")
def merged(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, ExtractionReport]:
    root = new_fastapi_project(tmp_path_factory.mktemp("fastapi-openapi"))
    return root, extract_fastapi(root, openapi=root / "openapi.json")


def _planned_post(plan):
    return next(n for n in plan.nodes.values() if n.name == "api-post-api-v1-items")


def operations(root: Path) -> dict[str, dict]:
    return {k: d.payload for k, d in extracted(root).items() if d.model_name == "ApiOperationDoc"}


def test_routes_with_router_and_include_prefix(static) -> None:
    root, _ = static
    found = operations(root)
    assert set(found) == {"st/ApiOperationDoc/api-post-api-v1-items", "st/ApiOperationDoc/api-get-api-v1-items-item-id"}
    post = found["st/ApiOperationDoc/api-post-api-v1-items"]
    assert (post["method"], post["route"], post["origen"]) == ("POST", "/api/v1/items/", "derivado")
    planned = _planned_post(interpret_fastapi(Facts(code_facts(root)["facts"])))
    assert "fastapi-route-decorator" in planned.fields["description"] and "operationId: create_item" in planned.fields["description"]  # the plan words it; the store keeps the anchors (M2b)
    assert post["anchors"] and not post.get("description")
    assert found["st/ApiOperationDoc/api-get-api-v1-items-item-id"]["route"] == "/api/v1/items/{item_id}"


def test_handler_and_response_fields(static) -> None:
    root, _ = static
    docs = extracted(root)
    handlers = sorted(d.payload["title"] for d in docs.values() if d.model_name == "HandlerDoc")
    assert handlers == ["app.main.create_item", "app.main.read_item"]
    assert ("ApiOperationDoc", "handled_by", "HandlerDoc") in triples(root)
    fields = sorted(d.payload["title"] for d in docs.values() if d.model_name == "ApiFieldDoc")
    assert fields == ["ItemOut.id", "ItemOut.name", "ItemOut.qty"]
    assert ("ApiFieldDoc", "field_of", "ApiOperationDoc") in triples(root)


def test_handler_calls_the_service_and_the_policy_governs_it(static) -> None:
    root, report = static
    docs = extracted(root)
    operations_domain = sorted(d.payload["title"] for d in docs.values() if d.model_name == "DomainOperationDoc")
    assert operations_domain == ["app.services.ItemService.create", "app.services.ItemService.read"]
    assert ("HandlerDoc", "executes", "DomainOperationDoc") in triples(root)
    policies = [d.payload for d in docs.values() if d.model_name == "PolicyDoc"]
    assert [p["title"] for p in policies] == ["require_user"]
    assert ("DomainOperationDoc", "governed_by", "PolicyDoc") in triples(root)
    assert any("no traen la firma" in item for item in report.not_derived)


def test_openapi_merges_one_node_per_operation_and_brings_the_input_fields(merged) -> None:
    root, _ = merged
    found = operations(root)
    assert len(found) == 2, found
    post = found["st/ApiOperationDoc/api-post-api-v1-items"]
    planned = _planned_post(interpret_fastapi(Facts(code_facts(root)["facts"]), read_openapi(root / "openapi.json")))
    assert "openapi-operation" in planned.fields["description"] and "operationId: create_item" in planned.fields["description"]
    assert post["anchors"] and not post.get("description")
    fields = sorted(d.payload["title"] for d in extracted(root).values() if d.model_name == "ApiFieldDoc")
    assert "ItemIn.name" in fields and "ItemIn.qty" in fields
    assert "ItemOut.name" in fields and "parameter.item_id" in fields
    assert len(fields) == len(set(fields))
    assert ("ApiFieldDoc", "field_of", "ApiOperationDoc") in triples(root)


def test_every_node_and_edge_carries_its_provenance(static) -> None:
    root, _ = static
    for export_id, doc in extracted(root).items():
        fields = doc.payload["attributes"] if doc.model_name == "RelationDoc" else doc.payload
        assert fields["origen"] in ("observado", "derivado"), export_id
        assert fields["verificacion"] == "sin_verificar", export_id
        text = doc.payload.get("notes") or ""
        assert "regla" in text or doc.payload.get("title"), export_id


def test_a_second_run_leaves_the_store_identical(tmp_path) -> None:
    root = new_fastapi_project(tmp_path)
    first = extract_fastapi(root, openapi=root / "openapi.json")
    before = tree_digest(root / ".sldb", root / "specir")
    second = extract_fastapi(root, openapi=root / "openapi.json")
    assert tree_digest(root / ".sldb", root / "specir") == before
    assert second.created == [] and second.changed == [] and sorted(second.unchanged) == sorted(first.created)


def test_reads_a_snapshot_with_the_document_under_openapi(tmp_path) -> None:
    snapshot = tmp_path / "snapshot-v1.json"
    snapshot.write_text('{"version": 1, "openapi": ' + (FIXTURE / "openapi.json").read_text(encoding="utf-8") + "}", encoding="utf-8")
    ops = read_openapi(snapshot)
    assert {(o["method"], o["route"], o["operation_id"]) for o in ops} == {
        ("POST", "/api/v1/items/", "create_item"), ("GET", "/api/v1/items/{item_id}", "read_item")}


def test_finds_the_openapi_files_of_the_tree(static) -> None:
    root, _ = static
    assert [p.name for p in find_openapi(root)] == ["openapi.json"]


def test_the_cli_runs_it(tmp_path) -> None:
    from click.testing import CliRunner

    from specir.cli import main

    root = new_fastapi_project(tmp_path)
    result = CliRunner().invoke(main, ["extract", "fastapi", str(root), "--openapi", str(root / "openapi.json")])
    assert result.exit_code == 0, result.output
    assert "created:" in result.output
