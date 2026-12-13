"""Atributos y relaciones entre entidades (nodo N5): `EntityAttributeDoc` es el atributo de una
entidad con la procedencia de los demás; `has_attribute` lo enlaza a su entidad y `relates_to`
enlaza entidades entre sí llevando en la arista el campo y su cardinalidad; y el extract llena
ambos desde los campos de los modelos de Django de `tests/fixtures/blog_app`. La tabla sigue
siendo la vista de SQL (`TableDoc.columns` + `persisted_in`), no el atributo de la entidad."""

from __future__ import annotations

from pathlib import Path

import yaml

import specir.models as models
from conftest import REPO
from sldb.api.code import code_facts
from specir.extract.django_drf import RELATIONAL, interpret
from specir.extract.facts import Facts

DATA = REPO / "src" / "specir" / "data"
BLOG_APP = REPO / "tests" / "fixtures" / "blog_app"


def test_the_attribute_is_a_domain_type_with_provenance() -> None:
    attribute = models.EntityAttributeDoc(title="Post.title", origen="observado", entity="DomainEntityDoc:entity-post", field_type="CharField")
    assert attribute.__semantics__["layer"] == ["domain"]
    assert "entity_attribute" in attribute.__semantics__["type"]
    assert attribute.verificacion == "sin_verificar" and not attribute.verificado_por and not attribute.evidencia
    unknown = models.EntityAttributeDoc(title="Post.title", origen="observado", entity="DomainEntityDoc:entity-post",
                                        field_type=None, desconocidos={"field_type": "los facts no dan el campo"})
    assert unknown.field_type is None


def test_has_attribute_and_relates_to_are_declared_with_their_types() -> None:
    declared = {d["name"]: d for d in yaml.safe_load((DATA / "relation_types.yaml").read_text(encoding="utf-8"))}
    assert declared["has_attribute"]["source_types"] == ["DomainEntityDoc"]
    assert declared["has_attribute"]["target_types"] == ["EntityAttributeDoc"]
    assert declared["has_attribute"]["cardinality"] == "one_to_many"
    assert declared["relates_to"]["source_types"] == ["DomainEntityDoc"]
    assert declared["relates_to"]["target_types"] == ["DomainEntityDoc"]
    # The cardinality belongs to the declaring field, so the type allows any multiplicity.
    assert declared["relates_to"]["cardinality"] == "many_to_many"


def test_an_entity_without_attributes_is_reported_and_the_edges_carry_provenance() -> None:
    rules = {d["name"]: d for d in yaml.safe_load((DATA / "rules.yaml").read_text(encoding="utf-8"))}
    rule = rules["rule-specir-entity-has-attributes"]
    assert rule["subject"] == "model <= DomainEntityDoc"
    assert "rel:has_attribute" in rule["condition"] and "EntityAttributeDoc" in rule["condition"]
    provenance = rules["rule-specir-edges-carry-their-provenance"]["where"]
    assert "has_attribute" in provenance and "relates_to" in provenance


def test_every_relational_field_class_declares_its_cardinality() -> None:
    assert RELATIONAL == {"ForeignKey": "many_to_one", "OneToOneField": "one_to_one", "ManyToManyField": "many_to_many"}


def blog_plan():
    return interpret(Facts(code_facts(BLOG_APP)["facts"]))


def test_each_entity_of_the_blog_app_comes_out_with_its_attributes() -> None:
    plan = blog_plan()
    entities = {n.fields["title"]: n for n in plan.nodes.values() if n.model == "DomainEntityDoc"}
    assert set(entities) == {"Post", "Comment"}
    attributes = {(n.fields["entity"], n.fields["title"]): n.fields["field_type"] for n in plan.nodes.values() if n.model == "EntityAttributeDoc"}
    post = entities["Post"].export_id
    comment = entities["Comment"].export_id
    assert {title: kind for (entity, title), kind in attributes.items() if entity == post} == {
        "Post.title": "CharField", "Post.body": "TextField", "Post.status": "CharField",
        "Post.published_at": "DateTimeField", "Post.author": "ForeignKey",
    }
    assert {title: kind for (entity, title), kind in attributes.items() if entity == comment} == {
        "Comment.post": "ForeignKey", "Comment.body": "TextField",
    }
    linked = {(e.fields["source_id"], e.fields["target_id"]) for e in plan.edges.values() if e.fields["relation_type"] == "has_attribute"}
    assert linked == {(n.fields["entity"], n.export_id) for n in plan.nodes.values() if n.model == "EntityAttributeDoc"}
    for node in plan.nodes.values():
        if node.model == "EntityAttributeDoc":
            assert node.payload()["origen"] == "observado" and node.payload()["verificacion"] == "sin_verificar", node.export_id


def test_the_entities_of_the_blog_app_come_out_related_with_cardinality() -> None:
    plan = blog_plan()
    (relates,) = [e for e in plan.edges.values() if e.fields["relation_type"] == "relates_to"]
    assert relates.fields["source_id"] == "DomainEntityDoc:entity-comment"
    assert relates.fields["target_id"] == "DomainEntityDoc:entity-post"
    assert relates.attributes == {"field": "Comment.post", "cardinality": "many_to_one"}
    edge = relates.payload()["attributes"]
    assert edge["origen"] == "derivado" and edge["verificacion"] == "sin_verificar" and not edge["verificado_por"]
    # Post.author points at the swappable user model, and this settings.py assigns no literal to
    # AUTH_USER_MODEL, so sldb marks it unresolved: no relates_to is invented for it and the gap
    # is reported as a warning carrying that status and via.
    assert not [e for e in plan.edges.values() if e.fields["relation_type"] == "relates_to" and e.fields["source_id"] == "DomainEntityDoc:entity-post"]
    assert any("Post.author" in note and "settings.AUTH_USER_MODEL" in note and "unresolved" in note and "via=None" in note for note in plan.not_derived), plan.not_derived


def test_the_attribute_is_not_the_table_column() -> None:
    """`TableDoc.columns` keeps the SQL names (`author_id`); the entity attribute keeps the
    model's (`Post.author`, `ForeignKey`). Both coexist: columns in the table, attributes here."""
    plan = blog_plan()
    tables = {n.fields["title"]: n.fields["columns"] for n in plan.nodes.values() if n.model == "TableDoc"}
    assert "author_id" in tables["posts"] and "title" in tables["posts"]
    assert "post_id" in tables["comments"] and "body" in tables["comments"]
    assert "Post.author" in {n.fields["title"] for n in plan.nodes.values() if n.model == "EntityAttributeDoc"}
