"""specIR imports SLDB only through its public API (`sldb.api`), and never pron or spec2viz.

`sldb.api` exports the diagram spec models of D3 and the notation-style names it
re-exports (`resolve_style`, `load_palette`, `NotationError`, ...), so no module imports
`sldb.models.notation.*` and no module reaches `sldb.notations`: since sldb 5850bd69b,
`sldb.api` re-exports every notation name specIR uses.

The one exception is specIR's extension of the MCP server of sldb (`specir.mcp_extension`): it
is the only module that reaches `sldb.api.mcp`, the public door of sldb (since sldb 8c7f0c407)
for the extension contract of `sldb mcp --extension`; nobody reaches `sldb.mcp` or the bare
`mcp` SDK. specIR implements no MCP server of its own.

SpecSync and the component spec generator (from a graph, a snapshot or the Python AST) are sldb's
(D1, D2): specIR calls them from `sldb.api` and defines none of them (IR13a).

The matching of atoms with diagram elements and the coverage per view are sldb's (D4,
`sldb.api`); the catalog's path rule, validation and sync too (D1). specIR's catalog
(IR13b) calls them and defines none of them, and runs no HTTP server: annotations are saved with
`sldb serve`."""

from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "specir"
FORBIDDEN = ("pron", "spec2viz")
#: The only module allowed to reach `sldb.api.mcp`, the public door to the MCP server of sldb.
EXTENSION = PACKAGE / "mcp_extension.py"
#: The diagram spec models (D3) are now exported by `sldb.api`: no module may reach
#: `sldb.models.notation.diagram_specs` directly any more.
SPEC_MODELS_PACKAGE = "sldb.models.notation.diagram_specs"
NOTATIONS_PACKAGE = "sldb.notations"
def is_spec_models(module: str) -> bool:
    return module == SPEC_MODELS_PACKAGE or module.startswith(SPEC_MODELS_PACKAGE + ".")


def is_notations(module: str) -> bool:
    return module == NOTATIONS_PACKAGE or module.startswith(NOTATIONS_PACKAGE + ".")


def is_mcp(module: str) -> bool:
    return module.split(".")[0] == "mcp" or module == "sldb.mcp" or module.startswith("sldb.mcp.")


def is_mcp_api(module: str) -> bool:
    return module == "sldb.api.mcp" or module.startswith("sldb.api.mcp.")


def imported_modules(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.append(node.module)
        elif isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) in ("__import__", "import_module"):
            names += [arg.value for arg in node.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)]
    return names


def test_package_imports_only_the_public_sldb_api() -> None:
    sources = sorted(PACKAGE.rglob("*.py"))
    assert sources, f"no source under {PACKAGE}"
    offending: list[str] = []
    for path in sources:
        for module in imported_modules(path):
            root = module.split(".")[0]
            if root in FORBIDDEN or is_mcp(module) or (root == "sldb" and module != "sldb.api" and not module.startswith("sldb.api.")):
                offending.append(f"{path.relative_to(PACKAGE.parent)}: {module}")
    assert not offending, offending


def test_sldb_is_reached_only_through_sldb_api() -> None:
    for path in sorted(PACKAGE.rglob("*.py")):
        assert "sldb" not in set(imported_modules(path)), f"{path}: bare `import sldb`"


def test_only_the_extension_reaches_mcp() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_mcp_api(m) for m in imported_modules(path))}
    assert reaching == {str(EXTENSION.relative_to(PACKAGE.parent))}, reaching
    internal = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_mcp(m) for m in imported_modules(path))}
    assert internal == set(), internal


def test_no_module_touches_the_private_tool_manager() -> None:
    for path in sorted(PACKAGE.rglob("*.py")):
        assert "_tool_manager" not in path.read_text(encoding="utf-8"), path


def test_specir_has_no_mcp_server_of_its_own() -> None:
    assert not (PACKAGE / "mcp").exists(), "src/specir/mcp was migrated to sldb (sldb.api.mcp)"
    for path in sorted(PACKAGE.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for server in ("MCPServer", "FastMCP", "build_server", ".run(\"stdio\")"):
            assert server not in text, f"{path}: {server}"
    pyproject = (PACKAGE.parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert "specir-mcp" not in pyproject and "specir.mcp." not in pyproject


def test_nothing_reaches_the_diagram_spec_models_directly() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_spec_models(m) for m in imported_modules(path))}
    assert reaching == set(), reaching


def test_no_parallel_ir_representation() -> None:
    # e8-113: no IR, no compilers, no spec_models of our own; the exports read sldb's resolved view.
    for gone in ("ir.py", "spec_models.py", "compilers"):
        assert not (PACKAGE / "visual" / gone).exists(), gone
    reaching = {
        str(path.relative_to(PACKAGE.parent))
        for path in sorted(PACKAGE.rglob("*.py"))
        if any(m == "specir.visual.ir" or m.startswith(("specir.visual.ir.", "specir.visual.compilers", "specir.visual.spec_models")) for m in imported_modules(path))
    }
    assert reaching == set(), reaching


def test_nothing_reaches_sldb_notations() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_notations(m) for m in imported_modules(path))}
    assert reaching == set(), reaching


#: What D1 and D2 migrated to `sldb.api` (IR13a): specIR calls it there and defines none of it.
MIGRATED_TO_SLDB = (
    "SpecSync", "sync_spec", "sync_catalog", "check_catalog", "catalog_entries", "spec_elements", "spec_edges",
    "format_report", "component_spec_from_graph", "component_spec_from_python", "write_component_spec",
    "load_node_link", "load_node_link_graph", "load_store_index", "index_graph", "generate_python_ast_spec",
)


def test_specir_defines_no_spec_sync_and_no_spec_generator() -> None:
    defined = []
    for path in sorted(PACKAGE.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Assign)):
                names = [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)] or [getattr(node, "name", "")]
                defined += [f"{path.relative_to(PACKAGE.parent)}: {name}" for name in names if name in MIGRATED_TO_SLDB]
    assert not defined, defined
    assert not (PACKAGE / "visual" / "generators").exists() and not (PACKAGE / "visual" / "sync.py").exists()


#: What D4 migrated to `sldb.api` and D1 to `sldb.api` for catalogs (IR13b).
MATCHING_IN_SLDB = (
    "SldbAtomResolver", "AtomBuildWarning", "CoverageBuildWarning", "UnknownAtomError", "SpecView", "StoreReader",
    "parse_atoms", "label_key", "filter_atoms_payload", "build_atoms_by_view", "raw_atoms_by_view", "build_explicit_atoms",
    "build_explicit_refs", "attach_atom_edges", "collect_explicit_atoms", "collect_explicit_refs", "build_coverage_by_view",
    "atom_index", "rank_atoms", "edges_of", "resolve_ref", "resolve_catalog_path", "repo_root", "candidates", "split_fragment",
    "resolve_view", "find_spec_store",
)


def test_specir_defines_no_atom_matching_and_no_catalog_path_rule() -> None:
    defined = []
    for path in sorted(PACKAGE.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        defined.extend(
            f"{path.relative_to(PACKAGE.parent)}: {node.name}"
            for node in ast.walk(tree)
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in MATCHING_IN_SLDB
        )
    assert not defined, defined


def test_the_catalog_runs_no_server_of_its_own() -> None:
    for path in sorted((PACKAGE / "visual").rglob("*.py")):
        modules = set(imported_modules(path))
        assert not modules & {"http.server", "socketserver", "aiohttp", "flask", "fastapi"}, path


#: Names verified in the root of `sldb.api` (sldb main): imported from there, never from a submodule.
ROOT_ONLY = (
    "check_doc_anchors",
    "code_facts",
    "evaluate_projection_view",
    "list_projection_views",
    "record_anchor",
    "resolve_view",
    "write_anchor",
)


def test_root_names_are_not_imported_from_sldb_api_submodules() -> None:
    repo = PACKAGE.parents[1]
    offending: list[str] = []
    for base in (PACKAGE, repo / "tests"):
        for path in sorted(base.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("sldb.api."):
                    offending += [
                        f"{path.relative_to(repo)}:{node.lineno}: {alias.name} from {node.module}"
                        for alias in node.names
                        if alias.name in ROOT_ONLY
                    ]
    assert not offending, offending
