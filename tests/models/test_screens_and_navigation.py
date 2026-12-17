"""Pantallas y navegación (nodo N4): `InterfaceScreenDoc` es un tipo de la capa de interfaz con
la procedencia de los demás; `belongs_to` y `navigates_to` son las relaciones de pertenencia y
de navegación (ninguna de las anteriores las decía); y un control sin pantalla lo informa la
regla `rule-specir-control-belongs-to-a-screen`."""

from __future__ import annotations

import yaml

import specir.models as models
from conftest import REPO
from specir.extract.react_tsx import navigation_route

DATA = REPO / "src" / "specir" / "data"


def test_the_screen_is_an_interface_domain_type_with_provenance() -> None:
    screen = models.InterfaceScreenDoc(title="Posts", origen="declarado", route="/posts", component="PostsPage")
    assert screen.__semantics__["layer"] == ["interface"]
    assert "interface_screen" in screen.__semantics__["type"]
    assert screen.verificacion == "sin_verificar"
    unknown = models.InterfaceScreenDoc(title="Posts", origen="observado", route=None, component="PostsPage",
                                        desconocidos={"route": "los facts no dan la ruta"})
    assert unknown.route is None


def test_belongs_to_and_navigates_to_are_declared_with_their_types() -> None:
    declared = {d["name"]: d for d in yaml.safe_load((DATA / "relation_types.yaml").read_text(encoding="utf-8"))}
    assert declared["belongs_to"]["source_types"] == ["InterfaceControlDoc", "InterfaceActionDoc", "InterfaceViewDoc", "InterfaceStateDoc", "InterfaceInstanceDoc"]
    assert declared["belongs_to"]["target_types"] == ["InterfaceScreenDoc", "InterfaceInstanceDoc", "InterfaceMachineDoc"]
    assert declared["navigates_to"]["source_types"] == ["InterfaceActionDoc"]
    assert declared["navigates_to"]["target_types"] == ["InterfaceScreenDoc", "InterfaceStateDoc"]


def test_a_control_without_a_screen_is_reported_by_the_rule() -> None:
    rules = {d["name"]: d for d in yaml.safe_load((DATA / "rules.yaml").read_text(encoding="utf-8"))}
    rule = rules["rule-specir-control-belongs-to-a-screen"]
    assert rule["subject"] == "model <= InterfaceControlDoc"
    assert "rel:belongs_to" in rule["condition"] and "InterfaceScreenDoc" in rule["condition"]
    provenance = rules["rule-specir-edges-carry-their-provenance"]["where"]
    assert "belongs_to" in provenance and "navigates_to" in provenance
    # an action that only navigates (a Link) does not invoke an API operation and is not a breach
    invokes = rules["rule-specir-action-invokes-an-api-operation"]
    assert "rel:invokes" in invokes["condition"] and "rel:navigates_to" in invokes["condition"]


def test_navigation_route_reads_only_literal_routing_calls() -> None:
    assert navigation_route({"name": "navigate", "first_arg": "/posts", "canonical": True}) == "/posts"
    assert navigation_route({"name": "router.push", "first_arg": "/posts/new", "canonical": True}) == "/posts/new"
    assert navigation_route({"name": "history.replace", "first_arg": "/posts", "canonical": True}) == "/posts"
    assert navigation_route({"name": "window.location.assign", "first_arg": "/posts", "canonical": True}) == "/posts"
    assert navigation_route({"name": "navigate", "first_arg": None, "canonical": True}) is None
    assert navigation_route({"name": "navigate", "first_arg": "/posts", "canonical": False}) is None
    assert navigation_route({"name": "items.push", "first_arg": "/posts", "canonical": True}) is None
    assert navigation_route({"name": "client.POST", "first_arg": "/posts", "canonical": True}) is None
