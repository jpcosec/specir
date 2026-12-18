"""Example data against the contract: a complete example passes, an incomplete one fails, and a
field the response does not carry is reported."""

from __future__ import annotations

import json

import sldb.api as api

from shop import build, shop  # noqa: F401  (a fixture)

from specir.install import package_pythonpath
from specir.ux.contract import check_contract, has_field, validate

PAGE = "schemas.json#/openapi/components/schemas/OrderPage"


def test_the_complete_example_passes(shop) -> None:
    report = check_contract(shop / ".sldb")
    assert report["ok"] is True and report["checked"]["examples"] == 1, report
    assert "st/InterfaceViewDoc/view-detail" in report["without_example"]


def test_an_incomplete_example_fails_through_the_references_of_the_schema(shop) -> None:
    assert validate(shop, PAGE, {"items": [{"order_id": "1", "customer": "Ada"}]}) == []
    errors = validate(shop, PAGE, {"items": [{"order_id": "1"}]})
    assert errors == ["items/0: 'customer' is a required property"]


def test_fields_are_looked_up_in_the_schema(shop) -> None:
    assert has_field(shop, PAGE, "items[].note") and not has_field(shop, PAGE, "items[].total")


def test_the_report_names_the_bad_example_and_the_missing_field(tmp_path) -> None:
    root = build(tmp_path)
    bad = {"st/ApiOperationDoc/op-orders-list": json.dumps({"items": [{"customer": "Ada"}]})}
    current = {f"st/{d.model_name}/{d.name}": d.payload for d in api.load_runtime_documents(root / ".sldb", package_pythonpath())}
    changes = {"st/InterfaceExampleDoc/example-list": {"data": bad}, "st/InterfaceInstanceDoc/list-table": {"fields": ["items[].total"]}}
    api.apply_batch(root / ".sldb", [{"action": "update", "id": key.rsplit("/", 1)[1], "payload": {**current[key], **new}} for key, new in changes.items()],
                    pythonpath=package_pythonpath())
    report = check_contract(root / ".sldb")
    assert report["ok"] is False
    errors = sorted(f["error"] for f in report["failures"])
    assert errors == ["field items[].total is in no response of the view's operations", "items/0: 'order_id' is a required property"]
