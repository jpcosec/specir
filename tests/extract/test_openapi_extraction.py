"""The operations of an OpenAPI snapshot into a store, twice: the second time nothing changes and
the product's verification is kept."""

from __future__ import annotations

import shutil
from pathlib import Path

import sldb.api as api

from specir.extract.openapi import extract_openapi
from specir.install import install, package_pythonpath

SCHEMAS = Path(__file__).resolve().parents[1] / "fixtures" / "shop_ui" / "schemas.json"
CANCEL = "st/ApiOperationDoc/api-orders-orders-cancel"


def payloads(root: Path) -> dict[str, dict]:
    return {f"st/{d.model_name}/{d.name}": d.payload for d in api.load_runtime_documents(root / ".sldb", package_pythonpath())}


def test_extracting_openapi_twice(tmp_path: Path) -> None:
    shutil.copy(SCHEMAS, tmp_path / "schemas.json")
    api.init_store(tmp_path)
    install(tmp_path / ".sldb")
    first = extract_openapi(tmp_path, "schemas.json", "orders", "v1")
    assert first["created"] == [CANCEL, "st/ApiOperationDoc/api-orders-orders-list"]
    cancel = payloads(tmp_path)[CANCEL]
    assert cancel["permission"] == "orders:cancel" and cancel["origen"] == "derivado" and cancel["operation"] == "orders_cancel"
    assert cancel["request_schema"] == "schemas.json#/openapi/components/schemas/CancelInput"
    verified = {**cancel, "verificacion": "verificado", "verificado_por": "check:contract", "evidencia": "tests/test_orders.py"}
    api.apply_batch(tmp_path / ".sldb", [{"action": "update", "id": CANCEL, "payload": verified}], pythonpath=package_pythonpath())
    second = extract_openapi(tmp_path, "schemas.json", "orders", "v1")
    assert second["created"] == [] and second["updated"] == [] and len(second["unchanged"]) == 2
    assert payloads(tmp_path)[CANCEL]["verificacion"] == "verificado"
    edges = [p for k, p in payloads(tmp_path).items() if k.startswith("st/RelationDoc/") and p["relation_type"] == "owned_by"]
    assert len(edges) == 2 and {e["target_id"] for e in edges} == {"st/PieceDoc/piece-orders"}
