"""specIR imports SLDB only through its public API (`sldb.api`), and never pron or spec2viz.

`sldb.api.notations` exports the diagram spec models of D3 and the notation-style names it
re-exports (`resolve_style`, `load_palette`, `NotationError`, ...), so no module imports
`sldb.models.notation.*` and `specir.visual.notation_style` takes everything sldb re-exports
from `sldb.api.notations`. The names `sldb.api.notations` does not re-export yet
(`load_notation`, `NotationSpec`, `PaletteSpec`, `check_palette`, `contrast`, `resolve_color`,
`notation_palette`, `SHAPES` and the typed notation errors other than `NotationError` /
`AmbiguousPathError` / `UnknownNotationError` / `UnknownReferenceError`) still come from
`sldb.notations`, and `notation_style` is the one module allowed to reach them (and only there).

The one exception is specIR's extension of the MCP server of sldb (`specir.mcp_extension`): it
is the only module that reaches `sldb.mcp` (the extension contract of `sldb mcp --extension`)
or `mcp`. specIR implements no MCP server of its own.

SpecSync and the component spec generator (from a graph, a snapshot or the Python AST) are sldb's
(D1, D2): specIR calls them from `sldb.api.notations` and defines none of them (IR13a).

The matching of atoms with diagram elements and the coverage per view are sldb's (D4,
`sldb.api.matching`); the catalog's path rule, validation and sync too (D1). specIR's catalog
(IR13b) calls them and defines none of them, and runs no HTTP server: annotations are saved with
`sldb serve`."""

from __future__ import annotations

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "specir"
FORBIDDEN = ("pron", "spec2viz")
#: The only module allowed to reach the MCP server of sldb and the MCP SDK.
EXTENSION = PACKAGE / "mcp_extension.py"
#: The diagram spec models (D3) are now exported by `sldb.api.notations`: no module may reach
#: `sldb.models.notation.diagram_specs` directly any more.
SPEC_MODELS_PACKAGE = "sldb.models.notation.diagram_specs"
#: The only module allowed to reach sldb's notations package, and only for the names
#: `sldb.api.notations` does not re-export yet (see the module docstring).
NOTATION_STYLE = PACKAGE / "visual" / "notation_style.py"
NOTATIONS_PACKAGE = "sldb.notations"
#: Names `sldb.api.notations` already re-exports: `notation_style` must take them from there,
#: never from `sldb.notations`.
NOTATIONS_EXPORTED_BY_API = {
    "DEFAULT_NOTATIONS", "AmbiguousPathError", "DiagramType", "NotationError",
    "UnknownNotationError", "UnknownReferenceError", "builtin_notations", "load_palette",
    "resolve_style",
}


def is_spec_models(module: str) -> bool:
    return module == SPEC_MODELS_PACKAGE or module.startswith(SPEC_MODELS_PACKAGE + ".")


def is_notations(module: str) -> bool:
    return module == NOTATIONS_PACKAGE or module.startswith(NOTATIONS_PACKAGE + ".")


def is_mcp(module: str) -> bool:
    return module.split(".")[0] == "mcp" or module == "sldb.mcp" or module.startswith("sldb.mcp.")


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
            if path == EXTENSION and is_mcp(module):
                continue
            if path == NOTATION_STYLE and module == NOTATIONS_PACKAGE:
                continue
            if root in FORBIDDEN or (root == "sldb" and module != "sldb.api" and not module.startswith("sldb.api.")):
                offending.append(f"{path.relative_to(PACKAGE.parent)}: {module}")
    assert not offending, offending


def test_sldb_is_reached_only_through_sldb_api() -> None:
    for path in sorted(PACKAGE.rglob("*.py")):
        assert "sldb" not in {m for m in imported_modules(path)}, f"{path}: bare `import sldb`"


def test_only_the_extension_reaches_mcp() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_mcp(m) for m in imported_modules(path))}
    assert reaching == {str(EXTENSION.relative_to(PACKAGE.parent))}, reaching


def test_specir_has_no_mcp_server_of_its_own() -> None:
    assert not (PACKAGE / "mcp").exists(), "src/specir/mcp was migrated to sldb (sldb.mcp)"
    for path in sorted(PACKAGE.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for server in ("MCPServer", "FastMCP", "build_server", ".run(\"stdio\")"):
            assert server not in text, f"{path}: {server}"
    pyproject = (PACKAGE.parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert "specir-mcp" not in pyproject and "specir.mcp." not in pyproject


def test_nothing_reaches_the_diagram_spec_models_directly() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_spec_models(m) for m in imported_modules(path))}
    assert reaching == set(), reaching


def test_notation_style_takes_api_exported_names_from_the_api() -> None:
    tree = ast.parse(NOTATION_STYLE.read_text(encoding="utf-8"), filename=str(NOTATION_STYLE))
    from_notations = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == NOTATIONS_PACKAGE
        for alias in node.names
    }
    assert from_notations.isdisjoint(NOTATIONS_EXPORTED_BY_API), from_notations & NOTATIONS_EXPORTED_BY_API


def test_only_notation_style_reaches_sldb_notations() -> None:
    reaching = {str(path.relative_to(PACKAGE.parent)) for path in sorted(PACKAGE.rglob("*.py")) if any(is_notations(m) for m in imported_modules(path))}
    assert reaching == {str(NOTATION_STYLE.relative_to(PACKAGE.parent))}, reaching


#: What D1 and D2 migrated to `sldb.api.notations` (IR13a): specIR calls it there and defines none of it.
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


#: What D4 migrated to `sldb.api.matching` and D1 to `sldb.api.notations` for catalogs (IR13b).
MATCHING_IN_SLDB = (
    "SldbAtomResolver", "AtomBuildWarning", "CoverageBuildWarning", "UnknownAtomError", "SpecView", "StoreReader",
    "parse_atoms", "label_key", "filter_atoms_payload", "build_atoms_by_view", "raw_atoms_by_view", "build_explicit_atoms",
    "build_explicit_refs", "attach_atom_edges", "collect_explicit_atoms", "collect_explicit_refs", "build_coverage_by_view",
    "atom_index", "rank_atoms", "edges_of", "resolve_ref", "resolve_catalog_path", "repo_root", "candidates", "split_fragment",
    "resolve_view", "find_store",
)


def test_specir_defines_no_atom_matching_and_no_catalog_path_rule() -> None:
    defined = []
    for path in sorted(PACKAGE.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in MATCHING_IN_SLDB:
                defined.append(f"{path.relative_to(PACKAGE.parent)}: {node.name}")
    assert not defined, defined


def test_the_catalog_runs_no_server_of_its_own() -> None:
    for path in sorted((PACKAGE / "visual").rglob("*.py")):
        modules = set(imported_modules(path))
        assert not modules & {"http.server", "socketserver", "aiohttp", "flask", "fastapi"}, path
