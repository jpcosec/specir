"""The interface types beyond screens, controls and actions: written to a store, checked by its rules."""

from __future__ import annotations

from sldb.api import normalize_address
import sys
from pathlib import Path

import pytest
import sldb.api as api

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extract"))
from extraction import rules_findings  # noqa: E402
from shop import build, operations, shop  # noqa: E402, F401  (shop is a fixture)

from specir.install import package_pythonpath  # noqa: E402
from specir.models import InterfaceComponentDoc, InterfaceExampleDoc, InterfaceScreenDoc  # noqa: E402


def test_the_shop_spec_is_accepted_and_reads_back(shop) -> None:
    docs = {f"st/{d.model_name}/{d.name}": d.payload for d in api.load_runtime_documents(shop / ".sldb", package_pythonpath())}
    assert docs["st/InterfaceInstanceDoc/list-table"]["fields"] == ["items[].order_id", "items[].customer"]
    assert docs["st/PolicyDoc/level-admin"]["order"] == 3
    assert len([k for k in docs if k.startswith("st/RelationDoc/")]) == len([o for o in operations() if o["model"] == "RelationDoc"])


def test_the_new_fields_are_optional_for_documents_written_before() -> None:
    screen = InterfaceScreenDoc(title="Posts", origen="observado", route="/posts", component="PostsPage")
    assert screen.key is None and screen.terms is None


def test_a_duplicate_piece_says_so_and_an_example_is_json() -> None:
    with pytest.raises(ValueError, match="availability"):
        InterfaceComponentDoc(title="Grid", origen="declarado", duplicate_of="st/InterfaceComponentDoc/table")
    with pytest.raises(ValueError, match="not JSON"):
        InterfaceExampleDoc(title="x", origen="declarado", view="st/InterfaceViewDoc/v", data={"op": "{"})


def errors_of(root) -> list[dict]:
    """The error findings, but the capability one: a capability asks for its acceptance test, which is the product's to give."""
    return [f for f in rules_findings(root) if f["level"] == "error" and "capability-has-an-acceptance-test" not in f["code"]]


def test_the_rules_accept_the_interface_spec(shop) -> None:
    assert errors_of(shop) == []
    reported = {str(f) for f in rules_findings(shop)}
    assert not [f for f in reported if "policy-reaches" in f]


def test_a_piece_less_instance_is_an_error(tmp_path) -> None:
    root = build(tmp_path)
    edge = next(o["id"] for o in operations() if o["model"] == "RelationDoc" and o["payload"]["relation_type"] == "instance_of")
    api.apply_batch(root / ".sldb", [{"action": "delete", "id": f"st/RelationDoc/{edge}"}], pythonpath=package_pythonpath())
    errors = errors_of(root)
    assert [normalize_address(f["subject"]).document for f in errors] == ["list-table"], errors
