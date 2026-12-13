"""El extract de Django usa el destino ya resuelto por sldb (`attrs.django_relation`) para armar
`relates_to`: `settings.AUTH_USER_MODEL` leído en el `settings.py` del árbol, un literal
`"app.Model"`, una referencia directa o importada y `self` producen su arista hacia la entidad
correcta; lo `unresolved` (o resuelto a una entidad no extraída) queda como advertencia con su
`via` y sin arista, nunca inventado. Proyecto Django sintético mínimo escaneado con los facts
de sldb, como el resto del extract."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.api.code import code_facts
from sldb.code.runtime import available

from specir.extract.django_drf import interpret
from specir.extract.facts import Facts

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

MODELS = '''\
from django.conf import settings
from django.db import models

from ..accounts.models import User as AccountUser


class Tag(models.Model):
    pass


class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    editor = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    reviewer = models.OneToOneField(to="accounts.User", on_delete=models.CASCADE)
    tags = models.ManyToManyField(Tag)
    parent = models.ForeignKey("self", on_delete=models.CASCADE)
    imported = models.ForeignKey(AccountUser, on_delete=models.CASCADE)
    ghost = models.ForeignKey(MysteryThing, on_delete=models.CASCADE)
    missing = models.ForeignKey("missing.Ghost", on_delete=models.CASCADE)
'''


def _plan(tmp_path: Path):
    files = {
        "proj/settings.py": "AUTH_USER_MODEL = 'accounts.User'\n",
        "blog/models.py": MODELS,
        "accounts/models.py": "from django.db import models\n\n\nclass User(models.Model):\n    pass\n",
    }
    for rel, text in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return interpret(Facts(code_facts(tmp_path)["facts"]))


@pytest.fixture(scope="module")
def plan(tmp_path_factory: pytest.TempPathFactory):
    return _plan(tmp_path_factory.mktemp("django-fk"))


def _related(plan) -> dict[str, tuple[str, str, str]]:
    titles = {n.export_id: n.fields["title"] for n in plan.nodes.values() if n.model == "DomainEntityDoc"}
    return {
        edge.attributes["field"]: (titles[edge.fields["source_id"]], titles[edge.fields["target_id"]], edge.attributes["cardinality"])
        for edge in plan.edges.values()
        if edge.fields["relation_type"] == "relates_to"
    }


def test_symbolic_destinations_produce_their_relates_to(plan) -> None:
    assert _related(plan) == {
        "Post.author": ("Post", "User", "many_to_one"),      # settings.AUTH_USER_MODEL (via settings)
        "Post.editor": ("Post", "User", "many_to_one"),      # literal "accounts.User"
        "Post.reviewer": ("Post", "User", "one_to_one"),     # literal to="accounts.User"
        "Post.tags": ("Post", "Tag", "many_to_many"),        # referencia directa en el mismo archivo
        "Post.parent": ("Post", "Post", "many_to_one"),      # "self"
        "Post.imported": ("Post", "User", "many_to_one"),    # referencia importada (alias)
    }


def test_unresolved_destination_is_a_warning_with_its_via_and_no_edge(plan) -> None:
    assert "Post.ghost" not in _related(plan)
    (note,) = [n for n in plan.not_derived if "Post.ghost" in n]
    assert "MysteryThing" in note and "unresolved" in note and "via=None" in note


def test_resolved_but_not_extracted_destination_is_a_warning_with_its_via_and_no_edge(plan) -> None:
    assert "Post.missing" not in _related(plan)
    (note,) = [n for n in plan.not_derived if "Post.missing" in n]
    assert "missing.Ghost" in note and "resolved" in note and "via=literal" in note
