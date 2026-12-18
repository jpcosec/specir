"""`specir impact <files...>`: for the files of a change, the decisions, pills and tasks of the
other stores that point at the specIR nodes anchored to those files (or at their layer).

Synthetic stores in tmp, never the real desks: a specIR store with a TableDoc anchored to
`src/models.py`, and a work store (stub deskops-shaped models) where an AtomAdrDoc points at the
node (`doc:st/TableDoc/posts`), a task points at the node's layer (`tag:layer.data`), a pill points
at the code and another pill carries the category the other store's anchor carries."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import sldb.api as api
from click.testing import CliRunner
from sldb.api import code_runtime_available, record_anchor, write_anchor

from specir.cli import main
from specir.impact import work_documents_for_files
from specir.mcp_extension import DomainTools

pytestmark = pytest.mark.skipif(not code_runtime_available(), reason="tree-sitter runtime not installed (extra [code])")

CODE = 'class Post:\n    """A post."""\n\n    title: str\n'
ANCHOR = "anchor-0123456789abcdef"
FILE = "src/models.py"
NODE = "st/TableDoc/posts"

WORK_MODELS = '''from pydantic import Field
from sldb.api import StructuredNLDoc


class _Work(StructuredNLDoc):
    __template__ = "---\\npointers: ⸢optrev,list•pointers⸥\\ntags: ⸢optrev,list•tags⸥\\nreferences: ⸢optrev,list•references⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    pointers: list[str] = Field(default_factory=list, description="Pointers.")
    tags: list[str] = Field(default_factory=list, description="Categories.")
    references: list[str] = Field(default_factory=list, description="References.")


class AtomAdrDoc(_Work):
    pass


class PillDoc(_Work):
    pass


class TaskDoc(_Work):
    pass


class TaskCodeDoc(TaskDoc):
    pass
'''


@pytest.fixture
def stores(tmp_path):
    sys.modules.pop("work_models", None)
    (tmp_path / "work_models.py").write_text(WORK_MODELS, encoding="utf-8")
    py = str(tmp_path)

    specir_root = tmp_path / "specir-proj"
    (specir_root / "src").mkdir(parents=True)
    (specir_root / "src" / "models.py").write_text(CODE, encoding="utf-8")
    specir_store = api.init_store(specir_root).store_path
    specir_py = str(Path(sys.modules["specir"].__file__).resolve().parent.parent)
    api.add_model(specir_store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    api.add_model(specir_store, "specir.models.domain:TableDoc", specir_py)
    block = {**record_anchor(specir_root, f"code:{FILE}::Post"), "tags": ["layer.data.posts"]}
    write_anchor(specir_store, py, specir_root / "specir" / "anchors" / f"{ANCHOR}.md", block, "Post is the posts table", ANCHOR)
    api.create_document(specir_store, "TableDoc", specir_root / "specir" / "posts.md",
                        {"title": "Posts", "origen": "observado", "columns": ["title"],
                         "description": f"Observado sobre los facts de código {FILE}:3 Post [{ANCHOR}]."},
                        "posts", specir_py)

    work_root = tmp_path / "work-proj"
    (work_root / "src").mkdir(parents=True)
    (work_root / "src" / "models.py").write_text(CODE, encoding="utf-8")
    work_store = api.init_store(work_root).store_path
    api.add_model(work_store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    for model in ("AtomAdrDoc", "PillDoc", "TaskDoc", "TaskCodeDoc"):
        api.add_model(work_store, f"work_models:{model}", py)
    api.create_document(work_store, "AtomAdrDoc", work_root / "decision.md",
                        {"title": "Decision", "pointers": [f"doc:{NODE}"]}, "atom-decision", py)
    api.create_document(work_store, "TaskCodeDoc", work_root / "task.md",
                        {"title": "Task", "pointers": ["tag:layer.data"]}, "task-capa", py)
    api.create_document(work_store, "PillDoc", work_root / "pill.md",
                        {"title": "Pill", "pointers": [f"code:{FILE}::Post"]}, "pill-codigo", py)
    api.create_document(work_store, "PillDoc", work_root / "pill-tag.md",
                        {"title": "Pill tag", "tags": ["layer.data"]}, "pill-etiqueta", py)
    api.create_document(work_store, "TaskDoc", work_root / "far.md",
                        {"title": "Far", "pointers": ["doc:st/TableDoc/otra"]}, "task-lejos", py)
    work_block = {**record_anchor(work_root, f"code:{FILE}::Post"), "tags": ["layer.data.posts"]}
    write_anchor(work_store, py, work_root / "anchors" / "post.md", work_block, "Post anchor", "post")
    yield SimpleNamespace(specir=specir_store, work=work_store, pythonpath=py)
    sys.modules.pop("work_models", None)


def by_doc(documents):
    return {d["doc"]: d for d in documents}


def test_the_file_delivers_the_node_the_decision_and_the_task_by_layer(stores):
    answer = work_documents_for_files(stores.specir, [FILE], stores=[stores.work], pythonpath=stores.pythonpath)
    assert answer["nodes"] == [NODE]
    docs = by_doc(answer["documents"])
    assert docs["st/AtomAdrDoc/atom-decision"] == {"doc": "st/AtomAdrDoc/atom-decision", "model": "AtomAdrDoc", "via": "direct", "node": NODE}
    assert docs["st/TaskCodeDoc/task-capa"] == {"doc": "st/TaskCodeDoc/task-capa", "model": "TaskCodeDoc", "via": "tag:layer.data", "node": NODE}
    assert docs["st/PillDoc/pill-codigo"]["via"] == "direct"
    assert docs["st/PillDoc/pill-etiqueta"] == {"doc": "st/PillDoc/pill-etiqueta", "model": "PillDoc", "via": "tag:layer.data", "node": NODE}
    assert "st/TaskDoc/task-lejos" not in docs
    assert [d["doc"] for d in answer["documents"]] == sorted(d["doc"] for d in answer["documents"])


def test_a_file_without_nodes_is_empty_without_error(stores):
    answer = work_documents_for_files(stores.specir, ["src/nope.py"], stores=[stores.work], pythonpath=stores.pythonpath)
    assert answer["nodes"] == []
    assert answer["documents"] == []


def test_the_cli_and_the_mcp_tool_answer_the_same(stores):
    result = CliRunner().invoke(main, ["impact", FILE, "--store", str(stores.specir), "--store", str(stores.work), "--pythonpath", stores.pythonpath])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["nodes"] == [NODE]
    assert by_doc(payload["documents"])["st/TaskCodeDoc/task-capa"]["via"] == "tag:layer.data"

    tools = DomainTools(SimpleNamespace(store_path=stores.specir))
    answer = tools.specir_impact(files=[FILE], stores=[str(stores.work)], pythonpath=stores.pythonpath)
    assert answer["nodes"] == [NODE]
    assert by_doc(answer["items"])["st/AtomAdrDoc/atom-decision"]["via"] == "direct"
    assert tools.specir_impact(files=["src/nope.py"], stores=[str(stores.work)], pythonpath=stores.pythonpath)["total"] == 0
