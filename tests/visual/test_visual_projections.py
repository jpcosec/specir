"""Diagrams as projections of the graph (IR11), over the blog of IR06 (tests/models/blog.py) and
over a store with spec2viz's specs synced by sldb (D1).

- The blog's ViewDocs as graphs (`view_graph`) and as a component spec (`component_spec_of`, the
  same generator as `sldb notations from-graph`) show the entity Post, and the store still has
  one document for it: projecting writes nothing.
- The authored spec of the publish components (fixtures/blog/) and the projection of
  st/ViewDoc/publish-components give the same nodes and edges; so does a composed ViewDoc (with
  sections, run by `run_view`) and the same selection as a projection.
- A SpecDoc with its SpecNodeDoc, resolved by `resolve_view`, is a view of the diagram type its
  YAML declares.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
import sldb.api as api
from sldb.api import resolve_view
from sldb.api import ComponentDiagram, load_spec, validate_spec

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "models"))  # blog.py, for conftest's blog fixtures

from blog import apply  # noqa: E402
from conftest import sldb, tree_digest  # noqa: E402
from specir.own_notations import default_notation_for_spec  # noqa: E402
from specir.visual.projections import component_spec_of, view_graph  # noqa: E402
from specir.visual.renderers import render  # noqa: E402
from sldb.api import doc_node_id

HERE = Path(__file__).resolve().parent
AUTHORED = HERE / "fixtures" / "blog" / "component.publish-components.yml"
SPEC2VIZ = HERE / "fixtures" / "spec2viz"
SYNCED = [
    "tests/fixtures/component.quotation.yml", "tests/fixtures/component.kinds.yml", "tests/fixtures/component.styled.yml",
    "tests/fixtures/state.quotation.yml", "examples/state/example.yml",
]
POST = "st/DomainEntityDoc/post"
COMPOSED = "post-persistence"


def documents_named_post(root: Path) -> list[str]:
    """Every document of the store that is, or draws, the entity Post."""
    found = []
    for document in api.load_runtime_documents(root / ".sldb", None, include_linked=False):
        payload = document.payload or {}
        if payload.get("title") == "Post" or POST in (payload.get("refs") or []):
            found.append(f"st/{document.model_name}/{document.name}")
    return found


@pytest.fixture(scope="module")
def blog_store(blog, blog_root: Path) -> Path:
    """The blog's store, written by the MCP (conftest's `blog`), and checked to have one Post."""
    assert documents_named_post(blog_root) == [POST]
    return blog_root / ".sldb"


def test_component_projection_shows_post_and_writes_nothing(blog_store: Path, blog_root: Path) -> None:
    before = tree_digest(blog_root)
    spec = component_spec_of(view_graph(blog_store, "st/ViewDoc/publish-components"), "publish-components")
    diagram = ComponentDiagram.model_validate(spec)
    validate_spec(diagram)
    post_id = "document_DomainEntityDoc_post"
    node = diagram.data.nodes[post_id]
    assert (node.label, node.kind) == ("Post", "DomainEntityDoc")
    assert ("persisted_in", "document_TableDoc_posts") in {(e.relation, e.to) for e in diagram.data.edges if e.from_ == post_id}
    assert len(diagram.data.nodes) == 9 and len(diagram.data.edges) == 7
    assert tree_digest(blog_root) == before
    assert documents_named_post(blog_root) == [POST]


def test_state_projection_graph_shows_post_and_writes_nothing(blog_store: Path, blog_root: Path) -> None:
    before = tree_digest(blog_root)
    graph = view_graph(blog_store, "st/ViewDoc/post-states")
    states = {n["name"]: n for n in graph["nodes"].values() if n["model"] == "StateDoc"}
    assert states.keys() == {"post-draft", "post-published"}
    assert ("DomainEntityDoc", "post") in {(n["model"], n["name"]) for n in graph["nodes"].values()}
    assert (doc_node_id("DomainOperationDoc:publish-post"), doc_node_id("StateDoc:post-published"), "transitions") in set(graph["edges"])
    assert tree_digest(blog_root) == before
    assert documents_named_post(blog_root) == [POST]


def test_authored_spec_and_projection_give_the_same_nodes_and_edges(blog_store: Path) -> None:
    authored = load_spec(AUTHORED)
    validate_spec(authored)
    projected = ComponentDiagram.model_validate(
        component_spec_of(view_graph(blog_store, "st/ViewDoc/publish-components"), "publish-components")
    )
    assert authored.data.nodes.keys() == projected.data.nodes.keys()
    assert {(n.label, n.kind) for n in authored.data.nodes.values()} == {(n.label, n.kind) for n in projected.data.nodes.values()}
    assert {(e.from_, e.to, e.relation) for e in authored.data.edges} == {
        (e.from_, e.to, e.relation) for e in projected.data.edges
    }


def test_a_composed_view_projects_like_a_projection_view(blog, blog_store: Path, blog_root: Path) -> None:
    """A ViewDoc with sections (run by `run_view`) and a projection ViewDoc of the same documents
    and relation give the same component spec but for the title."""
    composed = {"action": "create", "model": "ViewDoc", "name": COMPOSED, "path": f"blog/views/{COMPOSED}.md", "payload": {
        "id": COMPOSED, "name": COMPOSED, "title": "Persistencia de Post",
        "sections": [
            {"key": "entities", "select": {"model": "DomainEntityDoc"}, "edges": [{"relation": "persisted_in", "direction": "out"}]},
            {"key": "tables", "select": {"model": "TableDoc"}},
        ],
        "description": "Where the entities of the blog are persisted.",
    }}
    plain = {"action": "create", "model": "ViewDoc", "name": f"{COMPOSED}-projection", "path": f"blog/views/{COMPOSED}-projection.md", "payload": {
        "id": f"{COMPOSED}-projection", "name": f"{COMPOSED}-projection", "title": "Persistencia de Post",
        "nodes": [{"model": "DomainEntityDoc"}, {"model": "TableDoc"}], "relations": ["persisted_in"],
        "description": "Where the entities of the blog are persisted.",
    }}
    written = apply(blog, [composed, plain])
    assert written["applied"] is True, written
    try:
        from_sections = ComponentDiagram.model_validate(
            component_spec_of(view_graph(blog_store, f"st/ViewDoc/{COMPOSED}"), COMPOSED)
        )
        from_projection = ComponentDiagram.model_validate(
            component_spec_of(view_graph(blog_store, f"st/ViewDoc/{COMPOSED}-projection"), f"{COMPOSED}-projection")
        )
        assert {n.label for n in from_sections.data.nodes.values()} == {"Post", "posts", "Comment", "comments"}
        assert {(e.from_, e.to, e.relation) for e in from_sections.data.edges} == {("document_DomainEntityDoc_post", "document_TableDoc_posts", "persisted_in"), ("document_DomainEntityDoc_comment", "document_TableDoc_comments", "persisted_in")}
        assert {(n.label, n.kind) for n in from_sections.data.nodes.values()} == {
            (n.label, n.kind) for n in from_projection.data.nodes.values()
        }
        assert {(e.from_, e.to, e.relation) for e in from_sections.data.edges} == {
            (e.from_, e.to, e.relation) for e in from_projection.data.edges
        }
    finally:
        removed = apply(blog, [{"action": "delete", "model": "ViewDoc", "name": name} for name in (COMPOSED, f"{COMPOSED}-projection")])
        assert removed["applied"] is True, removed
    assert documents_named_post(blog_root) == [POST]


@pytest.fixture(scope="module")
def spec_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A new store with spec2viz's component and state specs synced by `sldb notations sync --spec`."""
    root = tmp_path_factory.mktemp("specir-specdoc") / "project"
    (root / "specs").mkdir(parents=True)
    sldb("stores", "init", "--path", str(root), cwd=root)
    for rel in SYNCED:
        target = root / "specs" / rel.replace("/", "__")
        shutil.copy2(SPEC2VIZ / rel, target)
        # sldb ya no trae notaciones builtin: cada spec se sincroniza con la notación propia
        # de specIR para su tipo, pasada por ruta (una invocación por spec: `--notation` es único)
        notation = default_notation_for_spec(target)
        assert notation is not None, rel
        sldb("notations", "sync", "--spec", str(target.relative_to(root)), "--notation", str(notation),
             "--store", ".sldb", cwd=root)
    return root


@pytest.mark.parametrize("rel", SYNCED)
def test_a_spec_doc_resolves_to_a_view_of_its_yaml_type(spec_store: Path, rel: str) -> None:
    diagram = load_spec(SPEC2VIZ / rel)
    view = resolve_view(spec_store / ".sldb", f"st/SpecDoc/{diagram.id}")
    expected_type = str(getattr(diagram.type, "value", diagram.type))
    assert view["diagram_type"] == expected_type
    assert view["nodes"]
    assert render(view)
