"""`specir ux coverage`: cruza el diccionario de controles de un store sintético con los
localizadores que usa un archivo e2e sintético (Playwright Python), leídos de los facts de
`sldb.api.code_facts` — nunca leyendo el código de las pruebas en specIR — y marca por
vista cada control cubierto o no, con el porcentaje, en md y json deterministas."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import sldb.api as api
from click.testing import CliRunner

from extraction import new_project

from specir.cli import main
from specir.ux.coverage import build_coverage, render_coverage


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
    root = new_project(tmp_path_factory.mktemp("ux-coverage"))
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
                kind="button", component="ArchivePage", test_id="archive-button",
                accessible_name="Archivar", role="button",
            ),
            _node("InterfaceControlDoc", "loose-button", "LooseButton button", kind="button", role="button"),
        ],
    )
    api.apply_batch(
        app_store,
        [
            _edge("e-publish-belongs", "st/InterfaceControlDoc/publish-button", "st/InterfaceScreenDoc/posts-screen", "belongs_to"),
            _edge("e-search-belongs", "st/InterfaceControlDoc/search-input", "st/InterfaceScreenDoc/posts-screen", "belongs_to"),
            _edge("e-archive-belongs", "st/InterfaceControlDoc/archive-button", "st/InterfaceScreenDoc/archive-screen", "belongs_to"),
        ],
    )
    return app_store


@pytest.fixture(scope="module")
def tests_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("ux-coverage-tests") / "tests_e2e"
    root.mkdir()
    (root / "test_posts.py").write_text(
        "from playwright.sync_api import Page\n"
        "\n"
        "def test_posts(page: Page):\n"
        "    page.get_by_test_id('publish-button').click()\n"
        "    page.get_by_role('searchbox', name='Buscar').fill('hola')\n"
        "    page.locator('[data-testid=archive-button]').click()\n"
        "    page.get_by_role('button', name='Borrar').click()\n"
        "    page.get_by_role('button').click()\n"
        "    page.get_by_test_id('no-existe')\n"
        "    page.locator('button.publish')\n"
        "    page.get_by_test_id(some_name)\n",
        encoding="utf-8",
    )
    return root


def _invoke(*args: str):
    return CliRunner().invoke(main, ["ux", "coverage", *args])


def _controls(data: dict) -> dict[str, dict]:
    return {c["id"]: c for view in data["views"] for c in view["controls"]}


def test_json_marks_covered_by_each_locator_form_and_gives_the_percentage(store: Path, tests_dir: Path):
    result = _invoke("--store", str(store), "--tests", str(tests_dir), "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert (data["covered"], data["total"], data["percentage"]) == (3, 4, 75.0)
    assert data["skipped"] == []
    views = {v["id"]: v for v in data["views"]}
    assert [v["id"] for v in data["views"]] == [
        "st/InterfaceScreenDoc/archive-screen",
        "st/InterfaceScreenDoc/posts-screen",
        None,
    ]
    assert (views["st/InterfaceScreenDoc/archive-screen"]["covered"], views["st/InterfaceScreenDoc/archive-screen"]["percentage"]) == (1, 100.0)
    assert (views["st/InterfaceScreenDoc/posts-screen"]["covered"], views["st/InterfaceScreenDoc/posts-screen"]["percentage"]) == (2, 100.0)
    assert (views[None]["covered"], views[None]["percentage"]) == (0, 0.0)

    controls = _controls(data)
    publish = controls["st/InterfaceControlDoc/publish-button"]
    assert publish["covered"] is True
    assert publish["covered_by"] == ["test_posts.py:4 get_by_test_id('publish-button')"]
    assert publish["locator"]["test_id"] == "publish-button"

    # search is covered by rol+nombre aunque su test_id no aparece en la prueba
    search = controls["st/InterfaceControlDoc/search-input"]
    assert search["covered"] is True
    assert search["covered_by"] == ["test_posts.py:5 get_by_role('searchbox', name='Buscar')"]

    archive = controls["st/InterfaceControlDoc/archive-button"]
    assert archive["covered"] is True
    assert archive["covered_by"] == ["test_posts.py:6 locator('[data-testid=archive-button]')"]

    # un rol sin nombre no distingue un control: loose-button y la variable dinámica no cubren nada
    loose = controls["st/InterfaceControlDoc/loose-button"]
    assert loose["covered"] is False and loose["covered_by"] == []


def test_md_is_deterministic_and_shows_coverage_by_view(store: Path, tests_dir: Path):
    first = _invoke("--store", str(store), "--tests", str(tests_dir), "--format", "md")
    second = _invoke("--store", str(store), "--tests", str(tests_dir))
    assert first.exit_code == 0, first.output
    assert first.output == second.output, "md is the default format and must not vary between runs"
    out = first.output
    assert out.startswith("# Cobertura e2e de controles por vista")
    assert "Cobertura total: 3/4 (75.0%)" in out
    assert "## PostsPage — `/posts` (100.0%)" in out
    assert "`st/InterfaceControlDoc/publish-button`" in out
    assert "get_by_test_id('publish-button')" in out
    assert "## ArchivePage — `/archive` (100.0%)" in out
    assert "## (sin vista) (0.0%)" in out
    assert "`st/InterfaceControlDoc/loose-button`" in out


def test_the_projection_is_reusable_without_the_cli(store: Path, tests_dir: Path):
    data = build_coverage(store, tests_dir)
    assert build_coverage(store, tests_dir) == data
    assert json.loads(render_coverage(data, "json")) == data
    assert render_coverage(data, "md") == render_coverage(build_coverage(store, tests_dir), "md")
    with pytest.raises(ValueError, match="unknown format"):
        render_coverage(data, "yaml")


def test_missing_tests_dir_fails(store: Path, tmp_path: Path):
    result = _invoke("--store", str(store), "--tests", str(tmp_path / "no-such-dir"))
    assert result.exit_code == 2
    assert "--tests" in result.output


def test_ux_reads_no_code_itself() -> None:
    """Mismo criterio que `test_the_extractor_reads_no_code_itself`: ux/ lee facts de
    `sldb.api.code_facts`, nunca el código de las pruebas e2e con ast/re/tree-sitter."""
    repo = Path(__file__).resolve().parents[2]
    forbidden = re.compile(r"tree_sitter|import ast|from ast|import re\b|from re\b|sldb\.code\b|import pron|spec2viz")
    for path in sorted((repo / "src" / "specir" / "ux").glob("*.py")):
        assert not forbidden.search(path.read_text(encoding="utf-8")), path
