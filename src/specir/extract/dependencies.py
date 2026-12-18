"""The dependencies between the pieces of a tree: a piece is a top-level package of a repo, and a piece
depends on another when a module of it imports the other's top-level package.

The imports come from the generic facts of sldb: `attrs.import_sites` (`{module, line}` per statement,
top-level and nested) when present, else `attrs.imports`/`attrs.nested_imports` with the line unknown.
An import resolves against the importing module: a relative one (`from ..core import ...`) may cross
into another piece, and an absolute one may carry the scanned root's own package name as prefix
(`from deskops.core import ...` when the root *is* the `deskops` package directory, whose modules are
named `core...` because the facts name modules from their path under the root). A conditional or nested
import counts. A module with no name (the root's own `__init__.py`) is no piece: its subpackages are.
A `depends_on` edge is `observado` (the facts show it as it is) and lists in `attributes.sitios` the
file and line of every import, so a rule over the edge can name them."""

from __future__ import annotations

from pathlib import Path

from sldb.api import doc_node_id
from sldb.api import code_facts

from specir.extract.facts import Fact, Facts
from specir.extract.plan import Planned, edge_name, node_name, sentence
from specir.extract.python_cli import _is_test
from specir.extract.write import ExtractionReport, WritePlanParams, write_plan
from specir.install import package_pythonpath

RULE = "module-imports-top-level-package-of-another-piece"
PIECE_RULE = "top-level-package-of-the-tree"
RELATION = "depends_on"


def top(module: str) -> str:
    return module.split(".", 1)[0]


def _piece_nodes(modules: list[Fact], pieces: set[str]) -> dict[str, Planned]:
    anchors: dict[str, Fact] = {}
    for module in modules:
        if module["path"].endswith("__init__.py") and "." not in module["attrs"]["module"]:
            anchors[top(module["attrs"]["module"])] = module
    nodes: dict[str, Planned] = {}
    for name in sorted(pieces):
        anchor = anchors.get(name)
        text = sentence(PIECE_RULE, [anchor], derived=False) if anchor else f"Observado por la regla {PIECE_RULE}: paquete de primer nivel {name} del árbol."
        planned = Planned("PieceDoc", node_name("PieceDoc", name), {"title": name, "description": text}, "observado", PIECE_RULE, [anchor] if anchor else [])
        nodes[planned.export_id] = planned
    return nodes


def _import_sites_of(module: Fact) -> list[tuple[str, int | None]]:
    """`(module, line)` of every import of a module fact: from `import_sites` when sldb carries it,
    else from the older `imports`/`nested_imports` strings (line unknown). One `import a, b` statement
    reaches the facts as a single comma-joined entry, so each name is an import of its own."""
    sites = module["attrs"].get("import_sites")
    if sites is not None:
        return [(name, site.get("line")) for site in sites for name in str(site.get("module", "")).split(",")]
    return [(name, None) for name in [*module["attrs"].get("imports", []), *module["attrs"].get("nested_imports", [])] for name in str(name).split(",")]


def _resolve(source_module: str, is_package: bool, imported: str) -> str | None:
    """The absolute module an import names: a relative one against the importing module's package
    (itself, for an `__init__`), `None` when it climbs above the scanned tree."""
    if not imported.startswith("."):
        return imported or None
    dots = len(imported) - len(imported.lstrip("."))
    package = source_module.split(".") if is_package else source_module.split(".")[:-1]
    if dots - 1 > len(package):
        return None
    base = package[: len(package) - (dots - 1)] if dots > 1 else package
    rest = imported[dots:]
    return ".".join([*base, *rest.split(".")]) if rest else ".".join(base) or None


def _piece_of(resolved: str, pieces: set[str], root_name: str | None) -> str | None:
    parts = [p for p in resolved.split(".") if p]
    if not parts or parts[0] not in pieces:
        # `from <root-package>.core import ...` scanned at that package's own directory: the facts
        # name its modules `core...`, so the piece is the component after the root's name.
        if not (root_name and len(parts) > 1 and parts[0] == root_name and parts[1] in pieces):
            return None
        return parts[1]
    return parts[0]


def _imports_between_pieces(modules: list[Fact], pieces: set[str], root_name: str | None = None) -> tuple[dict[tuple[str, str], list[tuple[Fact, str, int | None]]], list[str]]:
    uses: dict[tuple[str, str], list[tuple[Fact, str, int | None]]] = {}
    not_derived: list[str] = []
    for module in modules:
        name = module["attrs"]["module"]
        if not name:
            continue  # the root's own `__init__.py`: no piece, and its imports are the root package's
        source = top(name)
        is_package = module["path"].endswith("__init__.py")
        for imported, line in _import_sites_of(module):
            resolved = _resolve(name, is_package, imported.strip())
            target = _piece_of(resolved, pieces, root_name) if resolved else None
            if target is None or target == source:
                continue
            site = f"{module['path']}:{line}" if line is not None else f"{module['path']} (línea desconocida)"
            if line is None:
                not_derived.append(f"desconocido: la línea del import de {target} en {module['path']}; los hechos de sldb traen el módulo que importa pero no la línea (pedido a sldb en su inbox)")
            uses.setdefault((source, target), []).append((module, site, line))
    return uses, not_derived


def _dependency_edges(nodes: dict[str, Planned], uses: dict[tuple[str, str], list[tuple[Fact, str, int | None]]]) -> dict[str, Planned]:
    edges: dict[str, Planned] = {}
    for (source, target), sites in sorted(uses.items()):
        src, dst = nodes[doc_node_id(f"PieceDoc:{node_name('PieceDoc', source)}")], nodes[doc_node_id(f"PieceDoc:{node_name('PieceDoc', target)}")]
        used = list({m["id"]: m for m, _, _ in sites}.values())
        by_site = {site: (m["path"], line) for m, site, line in sites}
        listed = [site for site, _ in sorted(by_site.items(), key=lambda kv: (kv[1][1] is None, kv[1][0], kv[1][1] or 0, kv[0]))]
        name = edge_name(src, RELATION, dst)
        fields = {
            "title": f"{source} {RELATION} {target}", "source_id": src.export_id, "target_id": dst.export_id, "relation_type": RELATION, "condition": "",
            "notes": f"{sentence(RULE, used, derived=False)} Importa en: {'; '.join(listed)}.",
        }
        edges[doc_node_id(f"RelationDoc:{name}")] = Planned("RelationDoc", name, fields, "observado", RULE, used, {"sitios": listed})
    return edges


def interpret_dependencies(facts: Facts, root_name: str | None = None) -> tuple[dict[str, Planned], dict[str, Planned], list[str]]:
    modules = [m for m in facts.of_kind("module") if m["path"].endswith(".py") and not _is_test(m["path"])]
    pieces = {top(m["attrs"]["module"]) for m in modules if m["attrs"]["module"]}
    nodes = _piece_nodes(modules, pieces)
    uses, not_derived = _imports_between_pieces(modules, pieces, root_name)
    return nodes, _dependency_edges(nodes, uses), not_derived


def extract_dependencies(root: str | Path, store: str | Path | None = None, paths: list[str] | None = None) -> ExtractionReport:
    """Extract the pieces (top-level Python packages) under `root` and the `depends_on` edges between
    them into `store` (default `<root>/.sldb`); idempotent. An edge whose import was removed is
    deleted if nobody verified it.

    Raises:
        ValueError: A fact's anchor does not match the fact; nothing is written.
    """
    root = Path(root).resolve()
    store_path = Path(store).resolve() if store is not None else root / ".sldb"
    result = code_facts(root, paths)
    nodes, edges, not_derived = interpret_dependencies(Facts(result["facts"]), root.name or None)
    report = write_plan(WritePlanParams(store_path, root, package_pythonpath(), list(nodes.values()), list(edges.values()), list(dict.fromkeys(not_derived)), retire=RELATION))
    report.skipped = [s for s in result.get("skipped", []) if s.endswith(".py")]
    return report
