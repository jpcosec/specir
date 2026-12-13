"""Fixtures of the specIR tests: an isolated copy of this repo's real store, mounted with
SLDB's public CLI, and the real MCP server of sldb (`sldb mcp`) with specIR's extension
(`specir.mcp_extension:register`) over stdio, driven by the real MCP client.

Nothing is fabricated: the copy holds this repo's `.sldb/`, `sldb/` and `desk/` as they
are, plus every `runs/subagents/*/run.md` at its own relative path. The store linked as `deskops`
is not any real desk's: it is a synthetic store built once per session (`deskops_store`) in a
temporary directory, with the models of the installed `deskops` package declared in it by
`sldb.api` and the `board` view seeded from the package's own data, so no test reads a real
desk and the suite runs from any checkout, with no `../deskops` sibling; it is only read. The store linked as `spec2viz` is not spec2viz's: it is a new sldb store
in a temporary directory, built with `sldb.api` from a spec fixture of this repo
(`spec_store`), and also only read."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]


def workspace_root() -> Path:
    """The SLDB_1 workspace: `SPECIR_WORKSPACE` if set, else the parent of this repo."""
    env = os.environ.get("SPECIR_WORKSPACE")
    return Path(env) if env else REPO.parent


WORKSPACE = workspace_root()
COPIED = (".sldb", "sldb", "desk", "specir")
#: The store registers RunDocs, which live outside `.sldb/` and `desk/`.
RUN_DOCS = "runs/subagents/*/run.md"
#: The spec synced into the temporary specs store (`spec_store`), at the same relative path
#: under that store's project as under the fixture root.
SPEC_FIXTURES = REPO / "tests" / "visual" / "fixtures" / "spec2viz"
SPEC_FIXTURE = "docs/architecture/spec2viz/class-sldb-models.yml"
CACHE = ".sldb_cache"
TOOL_TIMEOUT = 300
#: specIR's tools on the server of sldb (`sldb mcp --extension`).
EXTENSION = "specir.mcp_extension:register"


def tree_digest(*roots: Path) -> dict[str, str]:
    """sha256 of every file under `roots` (caches left out: they are regenerable; so are SQLite's
    shared-memory and write-ahead files, which a reader of the index opens too). A `.sqlite` is
    hashed by its SQL dump: a checkpoint moves its bytes without changing what it holds."""
    digest: dict[str, str] = {}
    for root in roots:
        for path in sorted(root.rglob("*")):
            if path.is_file() and CACHE not in path.parts and not path.name.endswith(("-shm", "-wal")):
                digest[str(path)] = file_digest(path)
    return digest


def file_digest(path: Path) -> str:
    """sha256 of a file, or of the SQL dump of a SQLite database (`.sqlite`)."""
    if path.suffix != ".sqlite":
        return hashlib.sha256(path.read_bytes()).hexdigest()
    import sqlite3

    with sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True) as connection:
        return hashlib.sha256("\n".join(connection.iterdump()).encode()).hexdigest()


def linked_stores(root: Path) -> dict[str, Path]:
    """The stores the store of the project at `root` links, by name, resolved (`sldb.api.store_links`)."""
    from sldb.api import store_links

    return {link["name"]: Path(link["resolved"]).resolve() for link in store_links(root / ".sldb")}


def build_deskops_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A synthetic deskops store, made once, that leads nowhere: a new sldb store in a temporary
    directory (`init_store`) with every model of the installed `deskops` package declared by its
    `model_ref` (`MODEL_REFS` of the package, the same declaration `deskops init` writes when
    no owner store ships with the package), the builtin relations of sldb (`init_relations`), and
    the package's `board` view seeded as a `ViewDoc` document under `deskops/data/views/`, the
    path the real deskops store tracks it at. No desk on disk is read. Its `.sldb` path."""
    from sldb.api import DeclaredStore, build_store, init_relations, init_store

    from importlib.resources import files

    try:  # deskops has no public door for its model refs yet (asked by note); its layout moves.
        from deskops.core.models.registry import MODEL_REFS
    except ImportError:
        from deskops.bootstrap import MODEL_REFS

    root = tmp_path_factory.mktemp("deskops-synthetic").resolve() / "deskops"
    root.mkdir()
    init_store(root)
    store = root / ".sldb"
    init_relations(store)
    declared = DeclaredStore.at(store)
    exists = declared.declaration_path().is_file()
    declaration = declared.load_declaration() if exists else declared.declare()
    known = {model["name"] for model in declaration.models}
    wanted = [{"name": name, "model_ref": ref} for name, ref in MODEL_REFS.items() if name not in known]
    if "ViewDoc" not in known:
        wanted.append({"name": "ViewDoc", "model_ref": "sldb.models.notation_models:ViewDoc"})
    board_rule = {"model": "ViewDoc", "glob": "deskops/data/views/*.md"}
    declared.save_declaration(
        declaration.model_copy(
            update={
                "models": [*declaration.models, *wanted],
                "include": [*(declaration.include or []), board_rule],
            }
        )
    )
    board = root / "deskops" / "data" / "views" / "board.md"
    board.parent.mkdir(parents=True)
    shutil.copy2(files("deskops").joinpath("data", "views", "board.md"), board)
    report = build_store(store)
    if report.get("models_missing"):
        pytest.fail(f"the synthetic deskops store could not import its models: {report['models_missing']}")
    return store


@pytest.fixture(scope="session")
def deskops_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The `.sldb` of the session's synthetic deskops store (`build_deskops_store`)."""
    return build_deskops_store(tmp_path_factory)


@pytest.fixture(scope="session")
def federated(deskops_store: Path) -> dict[str, Path]:
    """The stores linked by alias in every mounted copy, besides the specs store: the synthetic deskops store."""
    return {"deskops": deskops_store}


def federated_digest(federated: dict[str, Path]) -> dict[str, str]:
    """The linked stores' `.sldb/` trees and the documents of their projects (every `.md` under
    each store's project root, outside the cache: the synthetic deskops store is not a git repo,
    so there is no tracked-file list to read)."""
    digest = tree_digest(*federated.values())
    for store in federated.values():
        for path in sorted(store.parent.rglob("*.md")):
            if path.is_file() and CACHE not in path.parts:
                digest[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest


def sldb(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    """Run the public `sldb` CLI of this environment; fail the test with its output on error."""
    command = [str(Path(sys.executable).with_name("sldb")), *args]
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        pytest.fail(f"{' '.join(args)} failed ({done.returncode}):\n{done.stdout}\n{done.stderr}")
    return done


def spec_store_digest(spec_store: Path) -> dict[str, str]:
    """The specs store's `.sldb/` tree and the documents of its project (not a git repo, so
    every `.md` under it, outside the cache)."""
    digest = tree_digest(spec_store)
    for path in sorted(spec_store.parent.rglob("*.md")):
        if path.is_file() and CACHE not in path.parts:
            digest[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest


def build_spec_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A new sldb store, outside any mounted copy, with the SpecDoc of this repo's spec fixture
    synced by `sldb.api` (as the notation tests of tests/visual do); its `.sldb` path."""
    from sldb.api import init_store
    from sldb.api.notations import SpecSync

    from specir.own_notations import default_notation_for_spec

    project = tmp_path_factory.mktemp("spec-store")
    spec = project / SPEC_FIXTURE
    spec.parent.mkdir(parents=True)
    shutil.copy2(SPEC_FIXTURES / SPEC_FIXTURE, spec)
    init_store(project)
    store = project / ".sldb"
    SpecSync(store).sync(spec, notation=default_notation_for_spec(spec))
    return store


@pytest.fixture(scope="session")
def spec_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The `.sldb` of the temporary specs store linked as `spec2viz` in every mounted copy."""
    return build_spec_store(tmp_path_factory)


@pytest.fixture(scope="session")
def original_digest() -> dict[str, str]:
    """This repo's `.sldb/` and `desk/` before any test ran."""
    return tree_digest(REPO / ".sldb", REPO / "desk")


#: The one rule whose errors the store of this repo carries by design: the capabilities without an
#: acceptance test are reported, not hidden (tests/test_capabilities_as_nodes.py).
EXPECTED_ERRORS = "[rules/rule-specir-capability-has-an-acceptance-test]"


def check_store(root: Path) -> None:
    """`sldb stores check` of a mounted copy: it passes, or its only errors are the capabilities
    that have no acceptance test yet (EXPECTED_ERRORS)."""
    done = subprocess.run([str(Path(sys.executable).with_name("sldb")), "stores", "check", "--store", ".sldb"], cwd=root, capture_output=True, text=True)
    errors = [line for line in done.stdout.splitlines() if line.startswith("error:")]
    if done.returncode != 0 and (not errors or any(EXPECTED_ERRORS not in line for line in errors)):
        pytest.fail(f"stores check --store .sldb failed ({done.returncode}):\n{done.stdout}\n{done.stderr}")


def mount_copy(tmp_path_factory: pytest.TempPathFactory, name: str, spec_store: Path, federated: dict[str, Path]) -> Path:
    """The project root of a new isolated copy of this repo's store, mounted and checked, with
    the `federated` stores (the synthetic deskops store) and the specs store `spec_store` (as `spec2viz`) linked."""
    for alias, store in federated.items():
        if not (store / "core").is_dir():
            pytest.fail(f"the {alias} store is missing: {store}")
    root = tmp_path_factory.mktemp(name) / "IR"
    root.mkdir()
    for name in COPIED:
        shutil.copytree(REPO / name, root / name, ignore=shutil.ignore_patterns(CACHE), symlinks=True)
    for run_doc in sorted(REPO.glob(RUN_DOCS)):
        target = root / run_doc.relative_to(REPO)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run_doc, target)
    # The copied index also describes the real deskops store's documents (its task reviews) that
    # the synthetic federation does not carry: drop the stale index (the sqlite and its readable
    # export under `core/`) so `stores update` rebuilds it from this copy's own files and the
    # linked stores, instead of failing on documents that are not here.
    stale_index = root / ".sldb" / "core"
    for stale in (stale_index / "index.sqlite", stale_index / "store_index.yaml"):
        stale.unlink(missing_ok=True)
    for stale in (stale_index / "documents", stale_index / "models"):
        shutil.rmtree(stale, ignore_errors=True)
    sldb("stores", "add", str(federated["deskops"]), "--name", "deskops", "--replace", "--store", ".sldb", cwd=root)
    sldb("stores", "add", str(spec_store), "--name", "spec2viz", "--store", ".sldb", cwd=root)
    sldb("stores", "update", "--store", ".sldb", cwd=root)
    sldb("edges", "rebuild", "--store", ".sldb", cwd=root)
    check_store(root)
    return root


def copy_digest(root: Path, spec_store: Path, federated: dict[str, Path]) -> dict[str, str]:
    """A mounted copy and the linked stores (the `federated` copies and the specs store), file by file."""
    return {**tree_digest(*(root / name for name in COPIED)), **federated_digest(federated), **spec_store_digest(spec_store)}


@pytest.fixture(scope="session")
def store_copy(tmp_path_factory: pytest.TempPathFactory, original_digest: dict[str, str], spec_store: Path, federated: dict[str, Path]) -> Path:
    """The copy the read tools are served from; nothing writes to it."""
    return mount_copy(tmp_path_factory, "specir-store", spec_store, federated)


class McpSession:
    """The real MCP client, connected over stdio to the real `sldb mcp` server, driven from sync tests."""

    def __init__(self, portal: Any, client: Any) -> None:
        self.portal = portal
        self.client = client

    def list_tools(self) -> list[Any]:
        return self.portal.call(self.client.list_tools).tools

    def call(self, tool: str, **arguments: Any) -> dict[str, Any]:
        """The tool's structured JSON answer; a tool error fails the test with its message."""
        result = self.portal.call(lambda: self.client.call_tool(tool, arguments))
        if result.is_error:
            pytest.fail(f"{tool}({arguments}) failed: {result.content}")
        return result.structured_content

    def error_of(self, tool: str, **arguments: Any) -> str:
        """The error text of a call that must fail."""
        result = self.portal.call(lambda: self.client.call_tool(tool, arguments))
        assert result.is_error, f"{tool}({arguments}) did not fail: {result.structured_content}"
        return " ".join(getattr(c, "text", "") for c in result.content)


@pytest.fixture(scope="session")
def copy_digest_before(store_copy: Path, spec_store: Path, federated: dict[str, Path]) -> dict[str, str]:
    """The mounted copy and the linked stores before the server reads them."""
    return copy_digest(store_copy, spec_store, federated)


@contextmanager
def served(root: Path, *options: str) -> Iterator[McpSession]:
    """A session with `python -m sldb mcp --store <root>/.sldb --extension specir.mcp_extension:register
    <options>`, launched by stdio."""
    from anyio.from_thread import start_blocking_portal
    from mcp import Client, StdioServerParameters

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "sldb", "mcp", "--store", str(root / ".sldb"), "--extension", EXTENSION, *options],
        cwd=str(root),
        # The server runs in the copy, so a relative PYTHONPATH (`src`) would point inside it:
        # specIR is put first on the path by its absolute location.
        env={**os.environ, "PYTHONPATH": os.pathsep.join(p for p in (str(REPO / "src"), os.environ.get("PYTHONPATH", "")) if p)},
    )
    with start_blocking_portal() as portal:
        with portal.wrap_async_context_manager(Client(params, read_timeout_seconds=TOOL_TIMEOUT)) as client:
            yield McpSession(portal, client)


@pytest.fixture(scope="session")
def mcp(store_copy: Path, copy_digest_before: dict[str, str]) -> Iterator[McpSession]:
    """The read-only server (level 0, the default) over the read copy."""
    with served(store_copy) as session:
        yield session


#: Who writes the blog chain (IR06); every node and edge of it must carry it.
BLOG_WRITER = "agent:specir-ir06-blog"


@pytest.fixture(scope="session")
def blog_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A new project with an SLDB store and specIR installed (tests/models/blog.py), empty."""
    from blog import new_blog_project

    return new_blog_project(tmp_path_factory.mktemp("specir-blog") / "blog")


@pytest.fixture(scope="session")
def blog(blog_root: Path) -> Iterator[McpSession]:
    """The server at write level 1 over the blog store, after it wrote the chain of
    tests/fixtures/blog_chain.yaml (its answers in `blog.populated`)."""
    from blog import populate

    with served(blog_root, "--level", "1", "--actor", BLOG_WRITER) as session:
        session.populated = populate(session)
        yield session
