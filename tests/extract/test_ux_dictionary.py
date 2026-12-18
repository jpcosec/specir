"""`specir ux dictionary`: the projection of the store's controls grouped by view (screen),
each with its locator, the action it triggers and the API operations that action invokes,
in deterministic md and json over a synthetic store."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import sldb.api as api
from click.testing import CliRunner

from extraction import new_project

from specir.cli import main
from specir.ux.dictionary import build_dictionary, render_dictionary


def _node(model: str, name: str, title: str, **fields) -> dict:
    return {
        "action": "create",
        "model": model,
        "id": name,
        "path": f"blog/{name}.md",
        "payload": {"title": title, "origen": "declarado", "description": name, **fields},
    }


def _edge(name: str, source: str, target: str, relation: str) -> dict:
    return {
        "action": "create",
        "model": "RelationDoc",
        "id": name,
        "path": f"blog/{name}.md",
        "payload": {
            "title": name,
            "source_id": source,
            "target_id": target,
            "relation_type": relation,
            "attributes": {"origen": "declarado", "verificacion": "sin_verificar"},
            "description": name,
            "notes": "",
        },
    }


@pytest.fixture(scope="module")
def store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = new_project(tmp_path_factory.mktemp("ux-dictionary"))
    app_store = root / ".sldb"
    api.apply_batch(
        app_store,
        [
            _node("InterfaceScreenDoc", "posts-screen", "PostsPage", route="/posts", component="PostsPage"),
            _node("InterfaceScreenDoc", "archive-screen", "ArchivePage", route="/archive", component="ArchivePage"),
            _node(
                "InterfaceControlDoc", "publish-button", "PublishButton button",
                kind="button", component="PostsPage", test_id="publish-button",
                accessible_name="Publicar", role="button",
            ),
            _node(
                "InterfaceControlDoc", "search-input", "SearchInput input",
                kind="input", component="PostsPage", test_id="search-input",
                accessible_name="Buscar", role="searchbox",
            ),
            _node(
                "InterfaceControlDoc", "archive-button", "ArchiveButton button",
                kind="button", component="ArchivePage", role="button",
            ),
            _node("InterfaceControlDoc", "loose-button", "LooseButton button", kind="button", role="button"),
            _node("InterfaceActionDoc", "publish-action", "handlePublish", event="click"),
            _node("InterfaceActionDoc", "search-action", "handleSearch", event="change"),
            _node("InterfaceActionDoc", "archive-action", "handleArchive", event="click"),
            _node("ApiOperationDoc", "publish-op", "POST /posts/{id}/publish", method="POST", route="/posts/{id}/publish"),
            _node("ApiOperationDoc", "search-op", "GET /posts", method="GET", route="/posts"),
        ],
    )
    api.apply_batch(
        app_store,
        [
            _edge("e-publish-belongs", "st/InterfaceControlDoc/publish-button", "st/InterfaceScreenDoc/posts-screen", "belongs_to"),
            _edge("e-publish-triggers", "st/InterfaceControlDoc/publish-button", "st/InterfaceActionDoc/publish-action", "triggers"),
            _edge("e-publish-invokes", "st/InterfaceActionDoc/publish-action", "st/ApiOperationDoc/publish-op", "invokes"),
            _edge("e-search-belongs", "st/InterfaceControlDoc/search-input", "st/InterfaceScreenDoc/posts-screen", "belongs_to"),
            _edge("e-search-triggers", "st/InterfaceControlDoc/search-input", "st/InterfaceActionDoc/search-action", "triggers"),
            _edge("e-search-invokes", "st/InterfaceActionDoc/search-action", "st/ApiOperationDoc/search-op", "invokes"),
            _edge("e-archive-belongs", "st/InterfaceControlDoc/archive-button", "st/InterfaceScreenDoc/archive-screen", "belongs_to"),
            _edge("e-archive-triggers", "st/InterfaceControlDoc/archive-button", "st/InterfaceActionDoc/archive-action", "triggers"),
        ],
    )
    return app_store


def _invoke(*args: str):
    return CliRunner().invoke(main, ["ux", "dictionary", *args])


def test_json_groups_controls_by_view_with_locator_action_and_invokes(store: Path):
    result = _invoke("--store", str(store), "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    views = {v["id"]: v for v in data["views"]}
    assert [v["id"] for v in data["views"]] == [
        "st/InterfaceScreenDoc/archive-screen",
        "st/InterfaceScreenDoc/posts-screen",
        None,
    ]
    posts = views["st/InterfaceScreenDoc/posts-screen"]
    assert (posts["title"], posts["route"], posts["component"]) == ("PostsPage", "/posts", "PostsPage")
    assert [c["id"] for c in posts["controls"]] == [
        "st/InterfaceControlDoc/publish-button",
        "st/InterfaceControlDoc/search-input",
    ]
    publish = posts["controls"][0]
    assert publish["kind"] == "button"
    assert publish["locator"] == {
        "test_id": "publish-button",
        "accessible_name": "Publicar",
        "role": "button",
        "description": "data-testid='publish-button', get_by_role('button', name='Publicar')",
    }
    assert publish["actions"] == [
        {
            "id": "st/InterfaceActionDoc/publish-action",
            "title": "handlePublish",
            "event": "click",
            "invokes": [
                {
                    "id": "st/ApiOperationDoc/publish-op",
                    "title": "POST /posts/{id}/publish",
                    "method": "POST",
                    "route": "/posts/{id}/publish",
                }
            ],
        }
    ]
    # the control with no screen is listed, under no view, never dropped
    loose = views[None]["controls"]
    assert [c["id"] for c in loose] == ["st/InterfaceControlDoc/loose-button"]
    assert loose[0]["actions"] == []
    # the action that invokes nothing says so with an empty invokes list
    archive = views["st/InterfaceScreenDoc/archive-screen"]["controls"][0]
    assert archive["actions"][0]["invokes"] == []
    assert archive["locator"]["test_id"] is None and archive["locator"]["accessible_name"] is None


def test_md_is_deterministic_and_shows_the_chain(store: Path):
    first = _invoke("--store", str(store), "--format", "md")
    second = _invoke("--store", str(store))
    assert first.exit_code == 0, first.output
    assert first.output == second.output, "md is the default format and must not vary between runs"
    out = first.output
    assert out.startswith("# Diccionario de controles por vista")
    assert "## PostsPage — `/posts`" in out
    assert "`st/InterfaceControlDoc/publish-button`" in out
    assert "data-testid='publish-button'" in out
    assert "`st/InterfaceActionDoc/publish-action` (click)" in out
    assert "`st/ApiOperationDoc/publish-op` (POST /posts/{id}/publish)" in out
    assert "## (sin vista)" in out and "`st/InterfaceControlDoc/loose-button`" in out


def test_view_filter_accepts_route_name_and_export_id(store: Path):
    for view in ("/posts", "posts-screen", "st/InterfaceScreenDoc/posts-screen", "PostsPage"):
        result = _invoke("--store", str(store), "--view", view, "--format", "json")
        assert result.exit_code == 0, (view, result.output)
        data = json.loads(result.output)
        assert [v["id"] for v in data["views"]] == ["st/InterfaceScreenDoc/posts-screen"], view


def test_unknown_view_fails_naming_it(store: Path):
    result = _invoke("--store", str(store), "--view", "no-such-view")
    assert result.exit_code == 1
    assert "no-such-view" in result.output
    assert "posts-screen" in result.output


def test_the_projection_is_reusable_without_the_cli(store: Path):
    data = build_dictionary(store)
    assert build_dictionary(store) == data
    assert json.loads(render_dictionary(data, "json")) == data
    assert render_dictionary(data, "md") == render_dictionary(build_dictionary(store), "md")
    with pytest.raises(ValueError, match="no-such-view"):
        build_dictionary(store, view="no-such-view")
