"""The `specir` command: the visual layer's CLI, with the taxonomy of spec2viz's (IR13d).

- `diagram` (render, lint, schema) and `catalog` (schema) are IR12's groups
  (`specir.visual.commands`); this module mounts them and adds `catalog build` (IR13b's page, with
  the option to save its annotations through `sldb serve`), the top-level aliases `render`,
  `lint`, `schema` and `build`, and `about`.
- What spec2viz's CLI did that is sldb's has no command here, by design (JP: no wrapper over sldb's
  CLI or API): syncing a spec, a notation, a palette or a catalog (`sldb notations sync --spec`,
  `--notation`, `--palette`, `--catalog [--check]`), generating a spec from a graph or from Python
  (`sldb notations from-graph`), listing notations and palettes (`sldb notations list`), resolving a
  view (`sldb notations view`) and serving the catalog's annotations (`sldb serve`). The table is
  `docs/spec2viz/correspondencia-cli.md`.
- Validating a spec, a notation or a palette is `sldb notations validate <name|path> [--json]`
  (SV-K16, SV-K21, SV-K26, SV-K29): specIR does not define `diagram validate` or `validate`."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import click

from specir.visual.commands import (
    DIAGRAM_RENDERERS,
    _lint_paths,
    _render_paths,
    _write_schema,
    catalog,
    diagram,
)

#: The top-level aliases, each with the group command it stands for (spec2viz's legacy commands).
ALIASES = {"render": "diagram render", "lint": "diagram lint", "schema": "diagram schema",
           "build": "catalog build"}


@click.group(
    help=(
        "specIR CLI: semantic diagram specs -> diagrams -> catalog HTML.\n\n"
        "\b\nTaxonomy:\n"
        "- diagram: semantic diagram specs (render, lint, schema)\n"
        "- catalog: HTML bundles and hierarchical diagram stores (build, schema)\n\n"
        "Top-level aliases (render, lint, schema, build) remain available for compatibility.\n\n"
        "Syncing specs, notations, palettes and catalogs into a store, generating specs from a graph "
        "or from Python, resolving views and serving annotations are sldb's: use `sldb notations ...` "
        "and `sldb serve` directly."
    )
)
@click.version_option(package_name="specir", prog_name="specir")
def main():
    pass


main.add_command(diagram)
main.add_command(catalog)


@main.command("mcp", short_help="Serve sldb's MCP server with specIR's tools loaded.")
@click.option("--store", required=True, type=click.Path(path_type=Path), help="The sldb store to serve.")
@click.option("--level", default=None, type=int, help="Mutability level (default: read-only).")
@click.option("--actor", default=None, help="Actor recorded on writes.")
def mcp(store: Path, level: int | None, actor: str | None):
    """Serve sldb's MCP server on a store with specIR's tools (specir_types, specir_nodes, specir_rules, specir_impact) already loaded."""
    from specir.mcp_extension import serve

    serve(store, level=level, actor=actor)


@main.command("impact", short_help="Work documents pointing at the nodes a file change reaches.")
@click.argument("files", nargs=-1, required=True)
@click.option("--store", "stores", multiple=True, required=True, type=click.Path(path_type=Path), help="The specIR store (first) and any other stores to consult (repeatable); the desks' .sldb stores next to specIR's project are consulted by default too.")
@click.option("--other-store", "other_stores", multiple=True, type=click.Path(path_type=Path), help="An other store to consult, in addition to --store and the defaults.")
@click.option("--pythonpath", default=None, help="Path added when sldb loads the other stores' models (anchors_resolve).")
def impact(files: tuple[str, ...], stores: tuple[Path, ...], other_stores: tuple[Path, ...], pythonpath: str | None):
    """For each file, the specIR nodes anchored to it and the work documents (decisions, pills,
    tasks) of the other stores that point at one of those nodes or at its layer, each as
    {doc, model, via, node} sorted by doc; via is direct or tag:<tag>. A file without nodes
    yields an empty answer, not an error. Changes nothing."""
    import json

    from specir.impact import work_documents_for_files

    answer = work_documents_for_files(stores[0], list(files), stores=[*stores[1:], *other_stores], pythonpath=pythonpath)
    click.echo(json.dumps({"files": answer["files"], "nodes": answer["nodes"], "documents": answer["documents"]}, indent=2, ensure_ascii=False))


@main.command("about", short_help="Where diagrams live and how the flow reaches HTML.")
def about():
    """Point to where the diagrams live and the full spec -> HTML flow, with sldb's commands for the store."""
    from sldb.api.notations import find_store

    cwd = Path.cwd()
    store = find_store(cwd)
    click.echo("specir — semantic specs -> diagrams -> catalog HTML (specIR's visual layer over sldb)\n")

    click.echo("Where the diagrams live:")
    click.echo("  spec files       : YAML specs (`type:` one of the eight diagram types) next to their vistas.yml")
    click.echo(f"  store            : {store if store else f'no .sldb store above {cwd}'}")
    click.echo("  specs in a store : SpecDoc documents (`sldb notations list --store <.sldb>`)")
    click.echo("  catalog config   : a vistas.yml registry or a project.yml / diagram-store config\n")

    click.echo("Flow to HTML:")
    click.echo("  1. sldb notations validate <spec.yml>")
    click.echo("  2. specir diagram render   <spec.yml> --out <dir>")
    click.echo("  3. specir diagram lint     <rendered.mmd>")
    click.echo("  4. specir catalog build    --config <vistas.yml> --out <out.html>")
    click.echo("     (build alias = catalog build; --atoms-dir injects window.ATOMS_DB)\n")

    click.echo("Into the store (sldb, used directly):")
    click.echo("  sldb notations sync --spec <spec.yml> --store <.sldb>")
    click.echo("  sldb notations sync --catalog <vistas.yml> [--check] --store <.sldb>")
    click.echo("  sldb notations from-graph --python <src_dir> | --store <.sldb> | --snapshot <graph.json>")
    click.echo("  sldb notations view <SpecDoc id> --store <.sldb>\n")

    click.echo("Save a built catalog's annotations (replaces spec2viz's `catalog serve`):")
    click.echo("  sldb models add specir.visual.catalog.annotations:CatalogAnnotationsDoc --store <.sldb>")
    click.echo("  sldb serve --store <.sldb> --cors --port 8765")
    click.echo("  specir catalog build --config <vistas.yml> --out <out.html> --sldb-url http://127.0.0.1:8765")


# ── catalog build and its alias ─────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class _CatalogBuildParams:
    """Las opciones de `catalog build` (y su alias `build`) que viajan juntas hasta el catálogo."""

    config: Path
    out: Path
    base_dir: Path | None
    atoms_dir: Path | None
    atoms_tags: tuple[str, ...]
    strict_atoms: bool
    annotations: bool
    sldb_url: str | None
    annotations_doc: str | None


def _build_catalog(params: _CatalogBuildParams):
    from specir.visual.catalog import (
        AnnotationsTarget,
        CatalogBuildParams,
        CatalogParams,
        build_catalog,
    )

    target = AnnotationsTarget(server=params.sldb_url or "", doc=params.annotations_doc or "") if (params.annotations or params.sldb_url or params.annotations_doc) else None
    catalog = CatalogParams(params.config, params.base_dir, params.atoms_dir, list(params.atoms_tags) or None, params.strict_atoms, target)
    try:
        build_catalog(CatalogBuildParams(catalog, params.out))
        click.echo(f"Rendered catalog -> {params.out}")
    except Exception as exc:
        click.echo(f"Error building catalog: {exc}", err=True)
        sys.exit(1)


def _catalog_build_options(function):
    options = [
        click.option("--config", required=True, type=click.Path(exists=True, path_type=Path), help="Path to a legacy vistas.yml registry or a hierarchical diagram store config."),
        click.option("--out", required=True, type=click.Path(path_type=Path), help="HTML file to write."),
        click.option("--base-dir", type=click.Path(exists=True, path_type=Path), help="Base directory for template and vista source paths. Defaults to the config file directory."),
        click.option("--atoms-dir", type=click.Path(exists=True, path_type=Path), help="Directory with W5H1 atom markdown files to inject as window.ATOMS_DB."),
        click.option("--atoms-tag", "atoms_tags", multiple=True, help="Embed only atoms carrying this tag (full `ns:value` or just `value`); repeatable. Default: all atoms."),
        click.option("--strict-atoms", is_flag=True, help="Fail the build if a spec `atoms:` id does not exist among the loaded atoms (default: warning)."),
        click.option("--annotations", is_flag=True, help="Save the page's annotations in an sldb store through `sldb serve`; the server and the document can also come from the page URL (`?sldb=<url>&annotations=<id>`)."),
        click.option("--sldb-url", default=None, help="Base URL of `sldb serve --cors` that keeps the annotations (implies --annotations)."),
        click.option("--annotations-doc", default=None, help="Id of the CatalogAnnotationsDoc that holds them (implies --annotations). Default: derived from the catalog's name."),
    ]
    for option in reversed(options):
        function = option(function)
    return function


@catalog.command("build", short_help="Build catalog HTML from a vistas registry or diagram store.")
@_catalog_build_options
def catalog_build(config: Path, out: Path, base_dir: Path | None, atoms_dir: Path | None, atoms_tags: tuple[str, ...], strict_atoms: bool,  # noqa: PLR0913 - firma pública de click: un parámetro por opción de la CLI
                  annotations: bool, sldb_url: str | None, annotations_doc: str | None):
    """Build a diagram catalog HTML bundle from a vistas registry or diagram store."""
    _build_catalog(_CatalogBuildParams(config, out, base_dir, atoms_dir, atoms_tags, strict_atoms, annotations, sldb_url, annotations_doc))


@catalog.command("compose", short_help="Write the catalog's composition document into a store.")
@click.option("--config", required=True, type=click.Path(exists=True, path_type=Path), help="Path to a legacy vistas.yml registry or a hierarchical diagram store config.")
@click.option("--store", required=True, type=click.Path(path_type=Path), help="The sldb store (.sldb directory or its project) that keeps the composition.")
def catalog_compose(config: Path, store: Path):
    """Create or update the project's CatalogCompositionDoc from the catalog's vistas.

    The document takes the catalog's categories and diagrams (in loader order), its
    title and surface's diagram/source panels; running it twice changes nothing."""
    from specir.catalog.compose import compose_catalog

    try:
        result = compose_catalog(config, store)
    except Exception as exc:
        click.echo(f"Error composing catalog: {exc}", err=True)
        sys.exit(1)
    click.echo(f"{result.action}: CatalogCompositionDoc/{result.name} ({result.categories} categories, {result.diagrams} diagrams) -> {store}")


@main.command("build", short_help="Build catalog HTML from a vistas registry or diagram store.")
@_catalog_build_options
def build(config: Path, out: Path, base_dir: Path | None, atoms_dir: Path | None, atoms_tags: tuple[str, ...], strict_atoms: bool,  # noqa: PLR0913 - firma pública de click: un parámetro por opción de la CLI
          annotations: bool, sldb_url: str | None, annotations_doc: str | None):
    """Legacy alias for `catalog build`."""
    _build_catalog(_CatalogBuildParams(config, out, base_dir, atoms_dir, atoms_tags, strict_atoms, annotations, sldb_url, annotations_doc))


# ── the other top-level aliases ─────────────────────────────────────────────────────────────────


@main.command("render", short_help="Render diagram specs to output files.")
@click.argument("paths", nargs=-1, type=click.Path(exists=True, path_type=Path), metavar="SPEC ...")
@click.option("--out", default=".", show_default=True, type=click.Path(path_type=Path), help="Output directory for rendered files.")
@click.option("--renderer", "--backend", type=click.Choice(DIAGRAM_RENDERERS), default=None, help="Force a renderer instead of using the spec type default.")
def render(paths: list[Path], out: Path, renderer: str | None):
    """Legacy alias for `diagram render`."""
    _render_paths(paths, out, renderer)


@main.command("lint", short_help="Lint rendered mermaid for browser-breaking syntax.")
@click.argument("paths", nargs=-1, type=click.Path(exists=True, path_type=Path), metavar="SPEC_OR_MMD ...")
def lint_cmd(paths: list[Path]):
    """Legacy alias for `diagram lint`."""
    _lint_paths(paths)


@main.command("schema", short_help="Export JSON Schema for semantic specs.")
@click.option(
    "--type",
    "diagram_type",
    default=None,
    help="Limit the schema to one type: class, sequence, state, component, activity, deployment, component_view_matrix, or diagram-store.",
)
@click.option("--out", type=click.Path(path_type=Path), help="Write the schema to this file instead of stdout.")
def schema(diagram_type: str | None, out: Path | None):
    """Legacy schema entrypoint for diagram specs and diagram stores."""
    _write_schema(diagram_type, out)


@main.group("ux", short_help="Extract the interface of a tree (graph_ui).")
def ux():
    """The interface extraction of a tree into a store."""


@ux.command("extract", short_help="Extract the interface nodes of a tree and warn of the skipped files.")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <ROOT>/.sldb.")
@click.option("--path", "paths", multiple=True, help="Only extract this path relative to ROOT (repeatable).")
@click.option("--strict", is_flag=True, help="Exit 1 if code_facts skipped any file.")
def ux_extract(root: Path, store: Path | None, paths: tuple[str, ...], strict: bool):
    """Run the frontend extraction over ROOT and print a summary. Files `code_facts` skipped (no
    installed grammar) are warned on stderr; with --strict they make the exit code 1."""
    from specir.extract import extract_frontend

    try:
        report = extract_frontend(root, store, list(paths) or None)
    except ValueError as exc:
        click.echo(f"Error extracting: {exc}", err=True)
        sys.exit(1)
    click.echo(f"created: {len(report.created)}, updated: {len(report.changed)}, unchanged: {len(report.unchanged)}, not derived: {len(report.not_derived)}")
    for item in report.not_derived:
        click.echo(f"  not derived: {item}")
    from specir.extract.control_check import store_locator_counts

    with_locator, without_locator = store_locator_counts(store or (root / ".sldb"))
    click.echo(f"controls with locator: {with_locator}, without locator: {without_locator}")
    if report.skipped:
        shown = report.skipped[:10]
        more = f" (+{len(report.skipped) - 10} more)" if len(report.skipped) > 10 else ""
        click.echo(f"warning: code_facts skipped {len(report.skipped)} file(s) (no installed grammar or unreadable){more}:", err=True)
        for item in shown:
            click.echo(f"  {item}", err=True)
        if strict:
            sys.exit(1)


@ux.command("check-controls", short_help="Check the controls with a locator against a page with Playwright.")
@click.argument("url")
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <.sldb> found from the current directory (via sldb.api.notations.find_store).")
@click.option("--timeout-ms", type=int, default=2000, show_default=True, help="How long to wait for each control to appear.")
def ux_check_controls(url: str, store: Path | None, timeout_ms: int):
    """Open URL in headless Chromium and mark each control of the store that has a locator as
    verificado or refutado in its verification fields; controls without a locator are reported and untouched."""
    from sldb.api.notations import find_store

    from specir.extract.control_check import check_controls

    store_path = store or find_store(Path.cwd())
    if not store_path:
        click.echo("Error: no store found; pass --store.", err=True)
        sys.exit(1)
    try:
        report = check_controls(store_path, url, timeout_ms=timeout_ms)
    except ImportError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)
    click.echo(f"verified: {len(report.verified)}, refuted: {len(report.refuted)}, without locator: {len(report.without_locator)}")
    for item in report.verified:
        click.echo(f"  verified: {item}")
    for item in report.refuted:
        click.echo(f"  refuted: {item}")
    for item in report.without_locator:
        click.echo(f"  without locator: {item}")


@main.group("extract", short_help="Extract nodes from a tree into a store.")
def extract_group():
    """Extractions of code into the nodes of specIR's types."""


@extract_group.command("python-cli", short_help="Extract the CLI, public API, handlers, operations and models of a Python library.")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <ROOT>/.sldb.")
@click.option("--path", "paths", multiple=True, help="Only extract this path relative to ROOT (repeatable).")
def extract_python_cli_cmd(root: Path, store: Path | None, paths: tuple[str, ...]):
    """Run the Python CLI extraction over ROOT and print a summary. What the facts did not let a rule
    classify is printed as `desconocido` with its reason and counted."""
    from specir.extract import extract_python_cli

    try:
        report = extract_python_cli(root, store, list(paths) or None)
    except ValueError as exc:
        click.echo(f"Error extracting: {exc}", err=True)
        sys.exit(1)
    click.echo(f"created: {len(report.created)}, updated: {len(report.changed)}, unchanged: {len(report.unchanged)}, desconocidos: {len(report.not_derived)}")
    for item in report.not_derived:
        click.echo(f"  {item}")


@extract_group.command("fastapi", short_help="Extract the routes, handlers, Pydantic fields, domain operations and policies of a FastAPI tree.")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <ROOT>/.sldb.")
@click.option("--path", "paths", multiple=True, help="Only extract this path relative to ROOT (repeatable).")
@click.option("--openapi", type=click.Path(exists=True, dir_okay=False, path_type=Path), default=None,
              help="OpenAPI document, or a snapshot with it under 'openapi'. Default: the openapi*.json and *snapshot*.json under ROOT.")
def extract_fastapi_cmd(root: Path, store: Path | None, paths: tuple[str, ...], openapi: Path | None):
    """Run the FastAPI extraction over ROOT and print a summary. What the facts did not let a rule
    derive is printed as `desconocido` with its reason and counted."""
    from specir.extract import extract_fastapi

    try:
        report = extract_fastapi(root, store, list(paths) or None, openapi)
    except ValueError as exc:
        click.echo(f"Error extracting: {exc}", err=True)
        sys.exit(1)
    click.echo(f"created: {len(report.created)}, updated: {len(report.changed)}, unchanged: {len(report.unchanged)}, desconocidos: {len(report.not_derived)}")
    for item in report.not_derived:
        click.echo(f"  {item}")


@extract_group.command("dependencies", short_help="Extract the pieces of a Python tree and the dependencies between them.")
@click.argument("root", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <ROOT>/.sldb.")
@click.option("--path", "paths", multiple=True, help="Only extract this path relative to ROOT (repeatable).")
def extract_dependencies_cmd(root: Path, store: Path | None, paths: tuple[str, ...]):
    """Write a PieceDoc per top-level package under ROOT and a `depends_on` edge for each piece whose
    modules import another (file and line of every import in the edge). An edge whose import is gone is removed."""
    from specir.extract import extract_dependencies

    try:
        report = extract_dependencies(root, store, list(paths) or None)
    except ValueError as exc:
        click.echo(f"Error extracting: {exc}", err=True)
        sys.exit(1)
    click.echo(f"created: {len(report.created)}, updated: {len(report.changed)}, unchanged: {len(report.unchanged)}, retired: {len(report.retired)}, desconocidos: {len(report.not_derived)}")
    for item in report.not_derived:
        click.echo(f"  {item}")


__all__ = ["ALIASES", "main"]


if __name__ == "__main__":
    main()
