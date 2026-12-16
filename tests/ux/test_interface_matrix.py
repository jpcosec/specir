"""The action matrix, the three questions of enablement and the screen lab's data, over the shop."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest
import sldb.api as api

from shop import shop  # noqa: F401  (a fixture)

from specir.install import package_pythonpath
from specir.ux.lab import build_lab
from specir.ux.matrix import build_enablement, build_matrix

SCHEMA = Path(__file__).resolve().parents[2] / "src" / "specir" / "data" / "schemas" / "action-matrix.schema.json"


@pytest.fixture(scope="module")
def rows(shop) -> dict[str, dict]:
    matrix = build_matrix(shop / ".sldb")
    jsonschema.validate(matrix, json.loads(SCHEMA.read_text(encoding="utf-8")))
    return {row["hoja"]: row for row in matrix["filas"]}


def test_one_row_per_action_without_the_events_of_the_states(rows) -> None:
    assert sorted(rows) == ["shop.order.cancel", "shop.order.export", "shop.order.notify", "shop.order.open", "shop.order.refund"]


def test_each_destination_is_derived(rows) -> None:
    assert {k: r["estado_destino"] for k, r in rows.items()} == {
        "shop.order.cancel": "existe", "shop.order.open": "existe", "shop.order.export": "falta_operacion",
        "shop.order.notify": "falta_servicio", "shop.order.refund": "falta_paquete"}


def test_the_row_says_where_it_is_what_it_calls_and_who_may(rows) -> None:
    cancel = rows["shop.order.cancel"]
    assert cancel["celda"] == "shop.orders/list/detail"
    assert cancel["camino"] == ["Home", "list", "detail"] and cancel["clics"] == 2
    assert cancel["operacion"] == "orders_cancel" and cancel["destino"]["nombre"] == "orders"
    assert cancel["nivel"] == "admin" and cancel["nivel_provisorio"] is False
    assert cancel["qa"] == {"declarada": {"archivo": "legacy/index.html", "linea": 12, "texto": "Cancel"}, "verificada": True, "motivo": ""}
    export = rows["shop.order.export"]
    assert export["nivel"] == "editor" and export["nivel_provisorio"] is True


def test_exists_available_and_allowed_are_three_answers(shop) -> None:
    store = shop / ".sldb"
    editor = build_enablement(store, "env-lab", "editor")["actions"]
    assert editor["shop.order.cancel"] == {"existe": True, "disponible": True, "permitida": False, "habilitada": False, "motivo": "forbidden"}
    assert editor["shop.order.refund"]["motivo"] == "falta_paquete"
    assert editor["shop.order.open"]["habilitada"] is True
    api.apply_batch(store, [{"action": "create", "model": "EnvironmentDoc", "id": "env-empty", "path": "ui/env-empty.md",
                             "payload": {"title": "Empty", "origen": "declarado", "description": ""}}], pythonpath=package_pythonpath())
    empty = build_enablement(store, "env-empty", "admin")["actions"]["shop.order.cancel"]
    assert empty["existe"] is True and empty["disponible"] is False and empty["motivo"] == "not_deployed"
    with pytest.raises(ValueError, match="level"):
        build_enablement(store, "env-lab", "nobody")


def test_the_lab_has_the_tree_the_cards_and_the_reuse(shop) -> None:
    lab = build_lab(shop / ".sldb")
    screen = lab["screens"][0]
    assert screen["key"] == "shop.orders" and screen["question"]
    view = screen["views"][0]
    assert [s["key"] for s in view["states"]] == ["empty", "loading", "ready"]
    loading = next(s for s in view["states"] if s["key"] == "loading")
    assert [(t["guard"], t["to"]) for t in loading["transitions"]] == [("items empty", "empty"), ("items not empty", "ready")]
    assert view["instances"][0]["component"] == "comp-table" and view["instances"][0]["states"] == ["ready"]
    assert view["entities"] == ["Order"] and view["views"][0]["address"] == "shop.orders/list/detail"
    assert lab["components"][0]["reuse"] == {"instances": 1, "views": 1, "screens": 1}
