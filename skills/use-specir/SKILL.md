---
name: use-specir
description: Use when declaring and extracting diagram content with specIR (spec classes, notations, specs from code or text), exporting a spec to PlantUML, Mermaid, D2 or BPMN XML, linting or exporting the schema of specs, listing a store's interface controls by view or checking which of them the e2e tests cover, or choosing an exporter, with specIR's `specir` command and its Python API (`specir.visual`). specIR declares and extracts; it does not draw and has no interface of its own: a diagram is seen and edited in graph_ui's notation view. What is generic (syncing specs, notations, palettes and catalogs into a store, generating specs from a graph or from Python, resolving views, serving) is sldb's and is used with the `sldb` command directly.
---

# Use specIR (declares and extracts)

specIR declares and extracts: it owns the diagram content (notations, spec classes) and the extraction
from code and text exports. It does not draw and it has no interface of its own (decided 2026-11-25, see
`docs/decisiones/paridad-por-capacidades.md`). It replaces spec2viz by capabilities, not by code: each
capability is proved by an acceptance test of what it does, never by identical output. sldb owns
everything generic; specIR never wraps it.

## Where a diagram is seen or edited

A diagram is a `SpecDoc` or a `ViewDoc` in an sldb store with its notation. To see it or edit it, go to
graph_ui's notation view (`UIs/graph_ui`, view `specs/notation`). Do not build a renderer, a page or a
viewer in specIR. Static HTML or SVG is only for embedding inline.

Capability state, from that decision (2026-11-25):

- Seeing any of the 8 diagram types with its notation: met in graph_ui's notation view.
- Validating a spec and syncing it to the store: met, in sldb.
- Exporting to PlantUML, Mermaid, D2 or BPMN XML: met, in specIR (`specir diagram render`).
- Opening a node to see its document, atoms and references; annotating a diagram or a node; editing from
  the diagram: missing (decided 2026-11-25, not executed). Do not describe them as done.

Use this skill when the task touches:

- exporting a diagram spec to a text format (plantuml, mermaid, vega, d2, bpmn, json; HTML only from graph_ui's reader)
- validating a spec, linting exported mermaid, or exporting the JSON Schema of specs or diagram stores
- publishing the catalog from a `vistas.yml` registry as a static site (`specir catalog export`), or seeing it in surface (which mounts its composition)
- the controls of a store by view — locator, triggered action, invoked API operations (`specir ux dictionary`, MCP `specir_controls`) — or which of them the Playwright e2e tests cover (`specir ux coverage`)
- the Python API `specir.visual` (compile, render, render to file, schema, lint)

## Fast orientation

Run `about` first: it shows the store above the current directory and the whole flow to HTML,
including the sldb commands for the store.

```bash
specir about
specir --help
specir diagram --help
specir catalog --help
```

`python -m specir.cli` is the same command when the script is not on `PATH`.

## Who owns what

| Need | Use | Not |
|---|---|---|
| Export (render to a text format), lint, schema of a spec | `specir diagram render`, `specir diagram lint`, `specir diagram schema` | |
| Validate a spec, a notation or a palette | `sldb notations validate <name\|path> [--json]` (specIR has no validate command) | |
| Catalog composition in a store (seen in surface) | `specir catalog compose` | |
| Catalog as a static HTML site | `specir catalog export` | |
| Legacy catalog HTML page | — retired (no catalog build command exists) | |
| Catalog schema | `specir catalog schema` | |
| Controls of a store by view (locator, action, invoked operations) | `specir ux dictionary`, or the MCP tool `specir_controls` | |
| E2e coverage of those controls | `specir ux coverage --tests <e2e-tests-dir>` | |
| Sync a spec into a store | `sldb notations sync --spec` | a specIR command |
| Sync a notation or a palette | `sldb notations sync --notation`, `sldb notations sync --palette` | a specIR command |
| Sync or check a catalog | `sldb notations sync --catalog`, `sldb notations sync --catalog --check` | a specIR command |
| Spec from a graph, a store or Python | `sldb notations from-graph` (`--snapshot`, `--store`, `--python`) | a specIR command |
| List notations, palettes, views | `sldb notations list` | a specIR command |
| Resolve a spec's view | `sldb notations view` | a specIR command |
| Serve a store over HTTP | `sldb serve` (the store has one door: sldb's API; the move to fastmcp is decided 2026-11-25, not executed) | a specIR server |
| See or edit a diagram | graph_ui notation view (`UIs/graph_ui`, `specs/notation`) | a specIR page or renderer |
| Load and validate a spec in Python | `sldb.api.notations.load_spec`, `validate_spec` | a specIR re-export |

If sldb lacks something generic, write it to sldb's inbox (`deskops message send --to sldb`); do not
add it to specIR.

## Mandatory read route

1. `docs/spec2viz/correspondencia-cli.md`: every spec2viz command and its equivalent.
2. `src/specir/cli.py`: the command, the aliases and `about`.
3. `src/specir/visual/__init__.py`: the public Python API.
4. `src/specir/visual/renderers/__init__.py`: `RENDERER_MAP`, `EXT_MAP`, `DEFAULT_RENDERER`.
5. `src/specir/catalog/compose.py` and `src/specir/catalog/static_site.py` when the task involves the catalog.

## CLI taxonomy

- `diagram`: `render`, `lint`, `schema`
- `catalog`: `compose`, `export`, `schema`
- `ux`: `dictionary`, `coverage` (plus `extract` and `check-controls`)
- top level: `about`, and the aliases `render`, `lint`, `schema`
- MCP: `specir mcp --store <project store>` starts sldb's MCP server with specIR's tools loaded (same as `sldb mcp --extension specir.mcp_extension:register`). Mounting specIR's tools on sldb's own server once its API is on fastmcp is decided 2026-11-25, not executed.

Core commands (canonical form):

```bash
sldb notations validate <spec.yml>
specir diagram render <spec.yml> --out <dir>
specir diagram render <spec.yml> --out <dir> --renderer mermaid
specir diagram lint <rendered.mmd>
specir diagram schema --type sequence --out <schema.json>
specir catalog schema --out <store.schema.json>
specir catalog compose --config <vistas.yml> --store <.sldb>
specir catalog export --config <vistas.yml> --store <.sldb> --out <site-dir>
```

`--backend` is an alias of `--renderer`. A rendered text projection starts with a provenance header
that names its spec and `sldb notations validate`: never edit it by hand, re-render it.

## Interface controls: dictionary, coverage and `specir_controls`

All three are read-only projections of the same dictionary (`specir.ux.dictionary.build_dictionary`);
nothing is written. Use the dictionary to inspect what a screen offers and where each control leads,
coverage to find the controls no e2e test exercises yet, and the MCP tool from an agent session over
the store (same content, paged).

```bash
specir ux dictionary --store <.sldb> --view /posts
specir ux dictionary --store <.sldb> --format json
specir ux coverage --store <.sldb> --tests <e2e-tests-dir>
specir mcp --store <.sldb>
```

- `specir ux dictionary` (md by default, `--format json` for machine reading): one section per view
  (title and route as heading) listing each control with its locator description
  (e.g. `data-testid='publish-button', get_by_role('button', name='Publicar')`), the action it
  triggers and the API operations that action invokes (`—` when there is none). Controls with no
  screen appear under `## (sin vista)`, never dropped. `--view` filters to one screen by export id,
  bare name, title, route or component; an unknown view exits 1 naming the available views.
- `specir ux coverage --tests <dir>` (`--tests`, required: the Playwright Python e2e tests):
  the same views with `Cobertura total: 3/4 (75.0%)` on top and the percentage per view. A control
  counts as covered when a test uses its `test_id`, its role with accessible name, or its
  `data-testid` in a `locator`; the evidence column names the file and line
  (`test_posts.py:4 get_by_test_id('publish-button')`). A bare role without a name distinguishes no
  control and covers nothing. The locators come from the facts of `sldb.api.code.code_facts`,
  never from reading the test code in specIR.
- `specir_controls` (MCP, every level, read-only; serve with `specir mcp --store <.sldb>`):
  call it with `view="/posts"` to keep one screen, and page with `offset`/`limit`. Each item is one
  control — the dictionary fields plus its `view` (`id`, `title`, `route`, `component`) — in a page
  (`items`, `total`, `next_offset`). An unknown view answers an empty page whose `explanation` and
  `signal.class: unknown_view` name the available views, instead of failing.

## Interface model: matrix, lab sheet, screen tasks, contract and OpenAPI

Another repo declares its interface in its own store (`InterfaceScreenDoc`, `InterfaceViewDoc`,
`InterfaceActionDoc`, `PolicyDoc`, `EnvironmentDoc`…; install the models with
`python -m specir.install --store <.sldb>`) and reads it with these functions. There is no CLI command for
them. `store` is the `.sldb` directory; they return plain data and only `extract_openapi` writes. The
examples ran on 2026-12-17 over the shop of `tests/ux/shop.py`.

**Action matrix and enablement.** One row per action, and whether a user can use it in an environment.

```python
from specir.ux.matrix import build_matrix, build_enablement

build_matrix(store)["resumen"]
# {"acciones": 5, "existe": 2, "falta_operacion": 1, "falta_paquete": 1, "falta_servicio": 1}
build_enablement(store, "env-lab", level="editor")
```

`build_matrix` gives `{resumen, filas}`; each row has its action key (`hoja`), its view (`celda`), its minimum
level (`nivel`), its operation, its tests and `estado_destino`: `existe` or what is missing. `build_enablement`
takes an `EnvironmentDoc` and, if given, a level; per action it gives `existe`, `disponible`, `permitida` (null
without a level), `habilitada` and `motivo`, the first reason that fails. An unknown environment raises
`ValueError` naming the declared ones.

**Lab sheet.** What a component lab needs to mount each screen.

```python
from specir.ux.lab import build_lab

sheet = build_lab(store)  # {"screens": [...], "components": [...]}
```

Each screen carries its views, and each view its question, states with transitions, instances, operations
and actions.

**Screen tasks.** The payloads `deskops add task --from-yaml` takes: one task per screen (split above
`max_views`) and, last, a final one that depends on all of them.

```python
from specir.ux.screen_tasks import build_screen_tasks

*screens, final = build_screen_tasks(
    store, ["npx vitest run src/screens/{key}"], ["npm run e2e", "npm run check"])
screens[0]["validation"]  # ["npx vitest run src/screens/shop.orders"]
```

`{key}` becomes the screen key. A screen task that repeats a command of the final one raises `ValueError`: the
heavy checks run once.

**Contract of the demo data.** Each `InterfaceExampleDoc` against the response schema of its operations, and
each field an instance shows against those schemas.

```python
from specir.ux.contract import check_contract

check_contract(store)
# {"ok": True, "checked": {"examples": 1, "views": 3}, "failures": [],
#  "without_example": ["InterfaceViewDoc:view-detail"]}
```

`root` is the product holding the schema files; by default, the store's parent. A view without an example is
reported and does not make `ok` false.

**Operations from OpenAPI.** Writes one `ApiOperationDoc` per operation of a JSON snapshot, owned by its service.

```python
from specir.extract.openapi import extract_openapi

extract_openapi(root, "schemas.json", service="orders", version="v1")
# {"created": ["ApiOperationDoc:api-orders-orders-cancel", ...], "updated": [], "unchanged": []}
```

`file` is relative to `root`, the project that holds the store. Running it again over the same file changes
nothing and keeps what the product verified. `permission_key` is the key of an operation that holds its
permission (`x-permission` by default).

## Renderer contract

The six renderer names (`RENDERER_MAP` in `src/specir/visual/renderers/__init__.py`):

- `plantuml`, `mermaid`, `vega`, `d2`, `bpmn`, `json`

HTML of a diagram comes only from graph_ui's reader (notation view `specs/notation`); specIR
does not offer an HTML renderer.

The default per type: class and component `mermaid`; sequence, state, activity and deployment
`plantuml`; matrix `vega`; reflection `json`. `bpmn` writes only `<stem>.bpmn`.
Do not document a renderer list that disagrees with `RENDERER_MAP`.

In a `state` spec, quote the transition event key in YAML: `"on": finish`. A bare `on:` is read
as the YAML 1.1 boolean `true`, and the transition then loses its event (`data.on`).

## Flow to the catalog

```
sldb notations validate -> specir diagram render -> specir diagram lint -> specir catalog compose (surface mounts the composition) -> specir catalog export (static site)
```

### Real mermaid engine (mmdc)

`specir diagram lint` (and `lint_mermaid`/`assert_mermaid_ok`) adds a pass with the real mermaid parser
when mermaid-cli is available; without it only the regex heuristics run, and the tests that need the
engine skip. The binary is `mmdc` on the PATH, or the one `SPECIR_MMDC` points to (`SPEC2VIZ_MMDC`
still works); `SPECIR_MMDC=0` turns the engine pass off.

On this machine mermaid-cli lives outside any repo, in `/mnt/ssd/herramientas/mermaid-cli` (npm install
with `PUPPETEER_SKIP_DOWNLOAD=1`, no bundled Chromium). Its `mmdc` there is a wrapper that runs the system
Chrome (`/usr/bin/google-chrome`, `PUPPETEER_EXECUTABLE_PATH`) headless with `puppeteer-config.json`,
puts the Chrome profile in a temporary `/dev/shm/irjp-mmdc.*` directory that it deletes on exit, and caps
each render with `timeout` (`MMDC_TIMEOUT`, 55 s by default):

```bash
export SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc
specir diagram lint <rendered.mmd>
```

And into a store, with sldb:

```bash
sldb notations sync --spec <spec.yml> --store <.sldb>
sldb notations sync --catalog <vistas.yml> --check --store <.sldb>
sldb notations sync --catalog <vistas.yml> --store <.sldb>
sldb notations from-graph --python <src_dir> --output <spec.yml>
sldb notations view <spec_id> --store <.sldb>
```

`specir catalog export`:

- input: a `vistas.yml` registry or a hierarchical diagram-store config (`project.yml`), and its store
- output: a static HTML site in `--out` (the composition as cover: `index.html` by category, one page per `SpecDoc`)
- it runs `specir catalog compose` first, then `sldb.api.export_static_site`, embedding graph_ui's reader
  diagram per `SpecDoc` when graph_ui is available

## Catalog page and its annotations (retired)

The legacy catalog HTML page (the `catalog build` command and its `build` alias), the annotations
document and the former the former catalog page package package are retired: the catalog is seen in surface, which mounts the composition, and
published by `specir catalog export`. No stored annotations had to be migrated (none were registered in
any store, checked 2026-12-14). Annotating a diagram or a node belongs to graph_ui and the text editor.

## Python API

```python
from sldb.api.notations import load_spec, validate_spec
from specir.visual import compile_ir, render, render_to_file, json_schema, lint_mermaid

diagram = load_spec("spec.yml")
validate_spec(diagram)
text = render(compile_ir(diagram), "mermaid")
path = render_to_file("spec.yml", out="build", renderer="plantuml")
```

`specir.visual` also exports the IR dataclasses, the compilers, `RENDERER_MAP`, `EXT_MAP`,
`DEFAULT_RENDERER`, `with_provenance`, `provenance_header`, `provenance_text`, `write_json_schema`,
`assert_mermaid_ok` and the errors `Spec2VizError`, `CompileError` and `RenderError`. The catalog as
static site is `specir.catalog.static_site.export_catalog`, not a `specir.visual` export.

## Validation

For CLI, help or skill changes, run:

```bash
specir --help
specir about
specir diagram render --help
specir catalog export --help
```

and the tests of the files you touched, one file at a time, for example
`tests/visual/test_cli.py`, `tests/visual/test_api.py` and `tests/visual/test_packaging.py`.

## Anti-drift rule

Keep these aligned:

- `docs/spec2viz/correspondencia-cli.md`
- command help in `src/specir/cli.py` and `src/specir/visual/commands.py`
- renderers in `src/specir/visual/renderers/__init__.py`
- this skill: every command it names must exist (checked by `tests/visual/test_cli.py`)
