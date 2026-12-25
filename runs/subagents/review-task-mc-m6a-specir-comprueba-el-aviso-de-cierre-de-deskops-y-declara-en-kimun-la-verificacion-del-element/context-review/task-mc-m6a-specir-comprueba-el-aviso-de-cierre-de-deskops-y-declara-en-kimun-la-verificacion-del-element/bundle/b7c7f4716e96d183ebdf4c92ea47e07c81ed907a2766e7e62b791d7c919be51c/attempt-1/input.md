FILE:desk/tasks/task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element.md
---
sldb:
  by: agent
  at: '2026-12-18T12:25:29Z'
  authority: generated
  via: create_document
id: task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m6-aviso-de-deskops-a-specir
- desk/drawer/plans/modelo-coherente/decisiones.md
- scripts/migrate.sh
- tests/test_migrate.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/closeout_notice.py
- src/specir/cli.py
- docs/modelo/aviso-de-cierre.md
- tests/test_closeout_notice.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6a specIR comprueba el aviso de cierre de deskops y declara en kimun la verificación del elemento

## Rationale

_Explain why this task exists or the business driver behind it._

M6 (task-mc-m6-aviso-de-deskops-a-specir): cerrar una tarea actualiza el estado del elemento del spec que implementa (JP, 2026-12-17). El contrato está acordado con deskops (decisiones.md del plan, sección "2026-12-18: el contrato del aviso de cierre"), y deskops implementa su lado: manda una nota con task, commit, tests, materializations e implements. Del lado de specIR falta quien la reciba. Hoy verified-at "se escribe a mano" (onto.clj del plugin, relación verified-at). Ninguna pieza existente recibe una nota de cierre: specir impact va en la dirección contraria (de un cambio de archivo a las tareas). La escritura en kimun roba la forma de scripts/migrate.sh (kimun declare add, con KIMUN_BIN).

## Goal

_Describe the concrete result this task must produce._

specir closeout-notice <nota> --project <proyecto kimun> lee la nota de cierre y comprueba commit y tests. Por cada elemento de implements declara en kimun verified-at, la evidencia y el cierre con PROV, e imprime el resultado. Lo que no pudo hacer sale con su motivo. Con ese texto se hace a mano deskops message ack.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/closeout_notice.py (nuevo), el comando en src/specir/cli.py, docs/modelo/aviso-de-cierre.md (nuevo) y tests/test_closeout_notice.py (nuevo). Fuera: deskops (implementa su lado), hacer el ack (lo hace quien corre el comando, con el CLI de deskops) y la prueba de punta a punta con el deskops real (M6b, cuando deskops lo integre).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. src/specir/closeout_notice.py, con read_notice(path) -> dict.
   - Lee el frontmatter de la nota de inbox y su cuerpo YAML.
   - Exige exactamente las cinco claves del contrato: task, commit, tests, materializations e implements. Si falta alguna o sobra otra, ValueError con el nombre.
2. check_and_declare(notice, *, project, repos) -> Report.
   - repos mapea un nombre a su checkout. Lo da el llamador; por defecto se resuelve con desk/registry/repo-*.md de deskops, como hace closeout, o con un --repo nombre=ruta repetible.
   - commit puede ser un sha local del repo de la tarea o repo-<name>:<sha>. Se comprueba con git cat-file -e <sha>^{commit} en el checkout.
   - Cada test, local o repo-<name>:<ruta>, se comprueba con git cat-file -e <sha>:<ruta>.
   - Cada elemento de implements tiene que existir en el proyecto kimun como sujeto de alguna proposición del contexto specir.spec. Se comprueba con kimun declare read --format json, como hace migrate.sh --spec.
   - Por cada elemento que existe, con commit y tests ok, declara con kimun declare add --to kimun/specir/spec.clj --context specir.spec:
     - (specir.onto/verified-at <el> "<sha>");
     - por cada test, (rdf/type <ev> prov/Entity), (dcterms/identifier <ev> "<repo>:<ruta>@<sha>"), (specir.onto/evidenced-by <el> <ev>) y (prov/wasGeneratedBy <ev> <cierre>);
     - (rdf/type <cierre> prov/Activity) y (dcterms/identifier <cierre> "<task>").
     - Los ids son <ev> = evidence-<hash corto de la ruta y el sha> y <cierre> = closeout-<task>.
     - Se usa (do ...) para agrupar, como permite declare add.
   - Report: declarados (elemento, sha), rechazados (elemento o test, motivo).
3. cli.py: specir closeout-notice <nota> --project <dir> [--repo nombre=ruta ...]. Imprime el Report en texto: una línea por elemento declarado y una por rechazo con su motivo. Sale con 0 si declaró al menos uno y no hubo rechazos, 1 si hubo rechazos y 2 si la nota está mal formada.
4. docs/modelo/aviso-de-cierre.md: el contrato (citando decisiones.md), el comando y cómo se hace el ack con su salida.
5. tests/test_closeout_notice.py, sin mocks, con kimun real (KIMUN_BIN o el de <SPECIR_WORKSPACE>/../kimun/bin/kimun, como _kimun_bin en tests/test_migrate.py), y skip si no está.
   - Un proyecto kimun temporal bajo git, con kimun/specir/spec.clj que declara capability-x (rdf/type specir.onto/Capability) en specir.spec.
   - Un repo temporal con un commit que trae tests/test_x.py.
   - Nota buena: declara verified-at y la evidencia, y declare read las muestra.
   - Nota con un test que no está en el commit: rechazo con motivo, y sin declaración para ese elemento.
   - Nota con un elemento inexistente: rechazo "no existe en specir.spec".
   - Nota con una clave de más: sale con 2.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación. El comando declara en kimun verified-at y la evidencia de un elemento con commit y tests válidos, rechaza con motivo los casos malos, y docs/modelo/aviso-de-cierre.md lo explica.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-12-18T08:44:45Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- system:specir
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Guardrail: sin mocks ni datos fabricados; detenerse ante un bloqueo

## What

_Define the context or guardrail this pill carries._

El entregable no contiene mocks, stubs, constantes falsas, no-ops, datos fabricados ni atajos TODO. Las pruebas validan la salida real contra un store, fixture o golden real, no contra literales que duplican la respuesta esperada.

## Why

_Explain why this context matters for safe execution._

Un cierre verde con datos falsos oculta que la capacidad no existe; el valor de specIR es que el grafo refleje el sistema real.

## When

_Describe when an agent should apply this pill._

En toda tarea de código, durante la implementación y la validación.

## Where

_Name the files, surfaces, or scope this pill applies to._

src/specir/, tests/ y tests/fixtures/.

## How

_Describe the correct way to apply this guidance._

Las pruebas corren contra un store SLDB de prueba real y contra fixtures que son aplicaciones o specs reales. Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo.

## How Not

_Describe the shortcut or failure mode to avoid._

No simular SLDB, el SDK de MCP ni una aplicación de fixture; no escribir pruebas que solo comparan con un literal inline; no marcar como hecho algo que solo está esbozado.

FILE:src/specir/cli.py
"""The `specir` command: the visual layer's CLI, with the taxonomy of spec2viz's (IR13d).

- `diagram` (render, lint, schema) and `catalog` (schema) are IR12's groups
  (`specir.visual.commands`); this module mounts them and adds `catalog compose` and
  `catalog export` (the catalog as data: its composition in the store, which surface
  mounts, and that composition published as a static HTML site), the top-level aliases
  `render`, `lint` and `schema`, and `about`.
- What spec2viz's CLI did that is sldb's has no command here, by design (JP: no wrapper over sldb's
  CLI or API): syncing a spec, a notation, a palette or a catalog (`sldb notations sync --spec`,
  `--notation`, `--palette`, `--catalog [--check]`), generating a spec from a graph or from Python
  (`sldb notations from-graph`), listing notations and palettes (`sldb notations list`) and resolving a
  view (`sldb notations view`). The table is
  `docs/spec2viz/correspondencia-cli.md`.
- Validating a spec, a notation or a palette is `sldb notations validate <name|path> [--json]`
  (SV-K16, SV-K21, SV-K26, SV-K29): specIR does not define `diagram validate` or `validate`."""

from __future__ import annotations

import sys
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
#: There is no `build` alias: `catalog build` (the catalog HTML page) was retired; the catalog
#: is seen in surface (which mounts the composition `catalog compose` writes) and published
#: as a static site with `catalog export`.
ALIASES = {"render": "diagram render", "lint": "diagram lint", "schema": "diagram schema"}


@click.group(
    help=(
        "specIR CLI: semantic diagram specs -> diagrams; the catalog is seen in surface.\n\n"
        "\b\nTaxonomy:\n"
        "- diagram: semantic diagram specs (render, lint, schema)\n"
        "- catalog: the catalog's composition in a store (compose) and as a static site (export), plus schema\n\n"
        "Top-level aliases (render, lint, schema) remain available for compatibility. "
        "The catalog is seen in surface, which mounts the composition `specir catalog compose` writes "
        "into the store; `specir catalog export` publishes that composition as a static HTML site.\n\n"
        "Syncing specs, notations, palettes and catalogs into a store, generating specs from a graph "
        "or from Python and resolving views are sldb's: use `sldb notations ...` directly."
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
    """Serve sldb's MCP server on a store with specIR's tools (specir_types, specir_nodes, specir_controls, specir_rules, specir_impact) already loaded."""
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
    from sldb.api import find_spec_store

    cwd = Path.cwd()
    store = find_spec_store(cwd)
    click.echo("specir — semantic specs -> diagrams; the catalog is seen in surface (specIR's visual layer over sldb)\n")

    click.echo("Where the diagrams live:")
    click.echo("  spec files       : YAML specs (`type:` one of the eight diagram types) next to their vistas.yml")
    click.echo(f"  store            : {store if store else f'no .sldb store above {cwd}'}")
    click.echo("  specs in a store : SpecDoc documents (`sldb notations list --store <.sldb>`)")
    click.echo("  catalog config   : a vistas.yml registry or a project.yml / diagram-store config\n")

    click.echo("Flow to HTML:")
    click.echo("  1. sldb notations validate <spec.yml>")
    click.echo("  2. specir diagram render   <spec.yml> --out <dir>")
    click.echo("  3. specir diagram lint     <rendered.mmd>")
    click.echo("  4. specir catalog compose  --config <vistas.yml> --store <.sldb>  (the catalog is seen in surface, which mounts this composition)")
    click.echo("  5. specir catalog export   --config <vistas.yml> --store <.sldb> --out <dir>  (the composition as a static HTML site)\n")

    click.echo("Into the store (sldb, used directly):")
    click.echo("  sldb notations sync --spec <spec.yml> --store <.sldb>")
    click.echo("  sldb notations sync --catalog <vistas.yml> [--check] --store <.sldb>")
    click.echo("  sldb notations from-graph --python <src_dir> | --store <.sldb> | --snapshot <graph.json>")
    click.echo("  sldb notations view <SpecDoc id> --store <.sldb>\n")

    click.echo("Where the catalog is seen:")
    click.echo("  surface mounts the CatalogCompositionDoc that `specir catalog compose` writes into the store;")
    click.echo("  `specir catalog export` publishes that composition as a static HTML site. There is no catalog page in specIR.")


# ── catalog compose and export ───────────────────────────────────────────────────────────────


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


@catalog.command("export", short_help="Publish the catalog's composition as a static HTML site.")
@click.option("--config", required=True, type=click.Path(exists=True, path_type=Path), help="Path to a legacy vistas.yml registry or a hierarchical diagram store config.")
@click.option("--store", required=True, type=click.Path(path_type=Path), help="The sldb store (.sldb directory or its project) that keeps the composition.")
@click.option("--out", required=True, type=click.Path(path_type=Path), help="Directory of the static site to write.")
def catalog_export(config: Path, store: Path, out: Path):
    """Compose the catalog into the store and export that composition as a static site.

    Runs `catalog compose`, then `sldb.api.export_static_site` with the composition as
    cover (one page per SpecDoc, with graph_ui's reader diagram embedded when available).
    The catalog is seen in surface, which mounts the same composition; this publishes it."""
    from specir.catalog.static_site import export_catalog

    try:
        result = export_catalog(config, store, out)
    except Exception as exc:
        click.echo(f"Error exporting catalog: {exc}", err=True)
        sys.exit(1)
    click.echo(f"Exported catalog -> {out} ({result.pages} pages, cover CatalogCompositionDoc/{result.compose.name})")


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


@ux.command("dictionary", short_help="Project the store's controls by view, with locator, action and invokes, as md or json.")
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <.sldb> found from the current directory (via sldb.api.find_spec_store).")
@click.option("--view", default=None, help="Only this view: a screen's export id, name, title, route or component.")
@click.option("--format", "fmt", type=click.Choice(["md", "json"]), default="md", show_default=True, help="Output format.")
def ux_dictionary(store: Path | None, view: str | None, fmt: str):
    """Print the dictionary of controls of a store, grouped by view (screen): each control with
    its locator, the action it triggers and the API operations that action invokes. Read-only:
    nothing is written. The same projection (`specir.ux.dictionary.build_dictionary`) serves the
    command and a future MCP tool."""
    from sldb.api import find_spec_store

    from specir.ux.dictionary import build_dictionary, render_dictionary

    store_path = store or find_spec_store(Path.cwd())
    if not store_path:
        click.echo("Error: no store found; pass --store.", err=True)
        sys.exit(1)
    try:
        data = build_dictionary(store_path, view=view)
    except ValueError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)
    click.echo(render_dictionary(data, fmt))


@ux.command("coverage", short_help="Cross the controls dictionary with the locators the e2e tests use, by view, with the covered percentage, as md or json.")
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <.sldb> found from the current directory (via sldb.api.find_spec_store).")
@click.option("--tests", type=click.Path(exists=True, path_type=Path), required=True, help="Directory of the Playwright (Python) e2e tests whose locators count as coverage.")
@click.option("--format", "fmt", type=click.Choice(["md", "json"]), default="md", show_default=True, help="Output format.")
def ux_coverage(store: Path | None, tests: Path, fmt: str):
    """Print, per view, each control of the store with its locator and whether an e2e test under
    --tests uses it (`get_by_test_id`, `get_by_role` with name, or `data-testid` in a `locator`),
    plus the covered percentage. The locators come from the facts of `sldb.api.code_facts`,
    never from reading the test code here. Read-only: nothing is written."""
    from sldb.api import find_spec_store

    from specir.ux.coverage import build_coverage, render_coverage

    store_path = store or find_spec_store(Path.cwd())
    if not store_path:
        click.echo("Error: no store found; pass --store.", err=True)
        sys.exit(1)
    try:
        data = build_coverage(store_path, tests)
    except ValueError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)
    click.echo(render_coverage(data, fmt))


@ux.command("check-controls", short_help="Check the controls with a locator against a page with Playwright.")
@click.argument("url")
@click.option("--store", type=click.Path(path_type=Path), default=None, help="Store path. Default: <.sldb> found from the current directory (via sldb.api.find_spec_store).")
@click.option("--timeout-ms", type=int, default=2000, show_default=True, help="How long to wait for each control to appear.")
def ux_check_controls(url: str, store: Path | None, timeout_ms: int):
    """Open URL in headless Chromium and mark each control of the store that has a locator as
    verificado or refutado in its verification fields; controls without a locator are reported and untouched."""
    from sldb.api import find_spec_store

    from specir.extract.control_check import check_controls

    store_path = store or find_spec_store(Path.cwd())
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

FILE:instruccion
Cold-bundle de la tarea task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
