FILE:desk/tasks/task-specir-usa-la-direccion-canonica-de-sldb.md
---
sldb:
  by: agent
  at: '2026-12-17T22:42:45Z'
  authority: generated
  via: save_document_payload
id: task-specir-usa-la-direccion-canonica-de-sldb
status: draft
summary: ''
tags:
- system:sldb
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/decisiones.md
- 'sldb main 94ac26165: AD07 trae address en toda salida JSON con export_id (docs
  select, MCP, /document, store_changes, views run); AD08 sldb edges canonicalize
  [--apply] reescribe source_id/target_id. AD09 retira export_id cuando specIR y deskops
  migren.'
- 'deskops be37e55ca: task-deskops2-lee-y-escribe-direcciones-canonicas-de-sldb-ad08-para-que-sldb-pueda-integrar-ad09;
  cierran juntas y deskops avisa a sldb'
depends_on: []
pills:
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
files:
- src/specir/impact.py
- src/specir/extract/plan.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specir usa la direccion canonica de sldb

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 0.1.17 cambia la forma de nombrar un documento de Modelo:nombre a st/Modelo/nombre, y en su paso AD09 la forma vieja pasa a ser un error. specIR deja sldb recién en M7, después de AD09, así que necesita este mantenimiento para no romperse antes. No agrega nada nuevo a sldb. sldb confirmó que no integra AD09 hasta que cierren las migraciones de sus consumidores, así que no es urgente.

## Goal

_Describe the concrete result this task must produce._

specIR funciona igual con un sldb que escribe solo la dirección canónica, y ningún documento suyo se escribe con la forma vieja.

## Scope

_State what is in scope and what is out of scope._

src/specir, los datos que instala (src/specir/data y el spec de ejemplo en specir/), skills/use-specir y los tests que comparan esas direcciones. Fuera: las otras tres escrituras viejas, que specIR no usa, y mudar los documentos ya escritos en otros repos. También la función element de packages/specir/readers en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir), que es de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Medido el 2026-12-17 con grep de "[A-Z][A-Za-z]+Doc:": 22 líneas en src, 271 en tests, 6 en specir y 2 en skills. 1. Correr la suite de los tests citados en Validation con el sldb 0.1.17 o posterior del checkout ../sldb, sin cambiar nada, y guardar la salida en runs/repro/ad08-antes.log: dice qué se rompe ya hoy. 2. Usar las funciones públicas de sldb.api que sldb confirmó el 2026-12-17: format_address arma el texto, parse_address lo lee, normalize_address lo lee aceptando también las formas viejas, y resolve_address lo resuelve contra un store. Leer sus docstrings antes de usarlas. 3. Reemplazar cada f"{modelo}:{nombre}" y cada comparación por prefijo, como row["doc"].startswith("CodeAnchorDoc:") en src/specir/impact.py, por esa función. Los módulos son impact.py, install.py, extract/routes.py, extract/django_drf.py, extract/plan.py, extract/control_check.py, extract/openapi.py, extract/dependencies.py, ux/dictionary.py, ux/matrix.py y mcp_extension.py. Cuidado: en install.py, _declaration_for usa modulo:Clase, que es una referencia de Python y no una dirección; esa no se toca. 4. Actualizar los datos y los tests. Un argumento que escribe una persona (por ejemplo el filtro view de ux/dictionary.py) se sigue aceptando en la forma que acepte sldb. 5. En kimun-plugin-specir, element de readers.clj solo le quita el prefijo a Modelo:nombre. sldb ya acepta source_id y target_id canónicos, con la forma [store:]st/Modelo/nombre y opcionalmente /campo, #seccion o @campo al final. element debe dar el mismo término, nombre, para las dos formas. Agregar a tests/test_plugin.py una relación escrita en la forma canónica que dé el mismo hecho que la escrita en la vieja, y correr python3 scripts/refresh_manifests.py. 6. No reescribir los source_id y target_id de los RelationDoc que ya están en un store: lo hará un comando de sldb.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py
- en robocop2, el comando integrate.suite de desk/config.json

## Done When

_Name the observable condition that makes the task complete._

Los tests pasan con el sldb que trae la dirección canónica, y buscar "[A-Z][A-Za-z]+Doc:[a-z{]" en src no encuentra direcciones armadas a mano. Evidencia de cierre: los tests, el commit y una materialización hacia src/specir/impact.py.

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

FILE:desk/contexts/pill-guardrail-primero-el-estandar-y-lo-que-ya-existe.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:38Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
status: active
summary: Antes de inventar un término se busca en los estándares que kimun compila;
  de otras herramientas se toma lo bueno.
# e.g., language:python, library:pydantic
tags:
- system:specir
- topic:estandares
pointers: []
---

# Guardrail: primero el estándar y lo que ya existe

## What

_Define the context or guardrail this pill carries._

Cada término nuevo sale de un estándar si hay uno. De una herramienta externa se toman sus contratos y formatos, sin depender de ella entera.

## Why

_Explain why this context matters for safe execution._

Decisiones de JP: ontología primero con estándares W3C (2026-12-14), robar y no imitar (2026-12-17), Hydra para describir APIs (2026-12-17).

## When

_Describe when an agent should apply this pill._

Al nombrar una clase, una relación o un estado.

## Where

_Name the files, surfaces, or scope this pill applies to._

kimun docs/v2/17-estandares.md (qué estándar cumple cada rol) y resources/kimun/vocab (compilados); docs/modelo/README.md §4 de specIR (estándar por aspecto).

## How

_Describe the correct way to apply this guidance._

Buscar el rol en el manual de kimun; si el estándar está compilado, usar su término o declarar una correspondencia skos. Si falta, pedirlo por el inbox de kimun.

## How Not

_Describe the shortcut or failure mode to avoid._

No inventar un término que PROV-O, SHACL, SKOS, SCXML, ODRL, Web Annotation o Hydra ya tienen. No compilar una copia propia de un vocabulario.

FILE:desk/contexts/pill-guardrail-pruebas-por-nivel.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-pruebas-por-nivel
status: active
summary: La micro corre solo su test; la suite completa corre una vez al cerrar la
  fase.
# e.g., language:python, library:pydantic
tags:
- topic:pruebas
pointers: []
---

# Guardrail: pruebas por nivel

## What

_Define the context or guardrail this pill carries._

Una microtarea valida con el archivo de test que toca. La suite completa corre una sola vez, en la integración de la fase.

## Why

_Explain why this context matters for safe execution._

El 2026-12-16 en antonia-lab cada micro corrió todo y en cinco horas se integraron 2 de 16 pantallas.

## When

_Describe when an agent should apply this pill._

Al redactar la Validation y al ejecutar una micro.

## Where

_Name the files, surfaces, or scope this pill applies to._

El campo Validation de las tareas y las fases del Board.

## How

_Describe the correct way to apply this guidance._

Correr el comando de Validation tal cual. Los tests de Python de specIR usan el Python de anaconda y PYTHONHASHSEED=0.

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar en una micro el Done When de su macro. No correr la suite completa en una micro. No usar el .venv del repo: tiene un sldb viejo.

FILE:src/specir/impact.py
"""Domain impact analysis (IR10): which nodes of the other layers a change to one node reaches, and why.

Nothing here walks the graph: the chains are sldb's explained paths (`sldb.api.graph_path`,
B3), asked once per candidate node over specIR's relation types. specIR adds only the domain
mapping: which nodes count as affected (every specIR node that depends on the changed one, or
that it depends on), what they are called (their type, layer and title), and the provenance of
each hop (`origen`, `verificacion` of the relation's `RelationDoc`, which is specIR's data), with
a path that crosses an `inferido` relation flagged as such.

Read-only, and it proposes no change: the answer says what is affected and the chain that
justifies it, never what to edit."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any, Literal

import sldb.api as api
from sldb.api import bare, doc_node_id, graph_path, kind
import yaml

from specir.models import DOMAIN_MODELS
from specir.models.domain import PROVENANCE_FIELDS, SpecIRNodeDoc

Direction = Literal["dependents", "dependencies"]


def relation_names() -> list[str]:
    """The relation types specIR distributes (`data/relation_types.yaml`): the only edges followed."""
    text = resources.files("specir").joinpath("data", "relation_types.yaml").read_text(encoding="utf-8")
    return [spec["name"] for spec in yaml.safe_load(text)]


def layer_of(model: type[SpecIRNodeDoc]) -> str:
    return model.__semantics__["layer"][0]


def export_id(node: str) -> str:
    """`Model:name` of a node given as `Model:name` or as the node id of the document."""
    return bare(node) if kind(node) == "document" else node


def _edge(store_path: Any, edge: dict[str, Any]) -> dict[str, Any]:
    """One edge of an explained step with the provenance specIR keeps on its RelationDoc."""
    out = {"relation": edge["relation"], "direction": edge["direction"], "sldb_provenance": edge.get("provenance")}
    name = (edge.get("provenance") or {}).get("relation_doc")
    attributes: dict[str, Any] = {}
    if name:
        try:
            payload = api.serialize_document(api.runtime_document(store_path, None, f"RelationDoc/{name}"))["payload"]
            attributes = payload.get("attributes") or {}
        except Exception:  # an edge whose document cannot be read keeps sldb's provenance only
            attributes = {}
    out["relation_doc"] = name
    out.update({field: attributes.get(field) for field in PROVENANCE_FIELDS})
    return out


def _explained(store_path: Any, found: dict[str, Any]) -> dict[str, Any]:
    steps = [{"source": s["source"], "target": s["target"], "edges": [_edge(store_path, e) for e in s["edges"]]} for s in found["steps"]]
    inferred = any(e.get("origen") == "inferido" for s in steps for e in s["edges"])
    return {"nodes": found["path"], "steps": steps, "inferred": inferred}


def affected(store_path: Any, node: str, direction: Direction = "dependents", kinds: list[str] | None = None) -> list[dict[str, Any]]:
    """The specIR nodes affected by a change to `node`, each with the shortest explained path.

    `dependents`: nodes with a chain of relations leading to `node` (the interface above a table);
    `dependencies`: nodes `node` leads to. Ordered by layer of the domain types, then export id."""
    target = doc_node_id(export_id(node))
    relations = relation_names()
    rows = []
    for model in DOMAIN_MODELS:
        if kinds is not None and model.__name__ not in kinds or not api.is_model_registered(store_path, model.__name__):
            continue
        for row in api.select_documents(store_path, {"model": model.__name__}):
            candidate = doc_node_id(row["export_id"])
            if candidate == target:
                continue
            source, goal = (candidate, target) if direction == "dependents" else (target, candidate)
            found = graph_path(store_path, source, goal, relations=relations, directed=True, explain=True)
            if not found:
                continue
            payload = api.serialize_document(api.runtime_document(store_path, None, f"{row['model']}/{row['name']}"))["payload"]
            rows.append({"export_id": row["export_id"], "address": candidate, "type": row["model"], "layer": layer_of(model), "title": payload.get("title"), "path": _explained(store_path, found)})
    return rows


# --- work documents that point at the affected nodes -------------------------------------------
#
# `specir impact <files...>`: the nodes a file change starts from are the specIR nodes whose code
# anchor (`CodeAnchorDoc`, named in the node's description by the extractor) anchors that file;
# sldb answers which anchors cover a file (`sldb.api.anchors_resolve`), specIR does not re-derive
# it. On top of the nodes, the work documents of the *other* stores (decisions, pills, tasks)
# that point at an affected node or at its layer are delivered too: their `pointers` are deskops'
# `doc:`/`tag:`/`code:` addresses (`deskops.models.pointers`), read through sldb's index
# (`indexed_payloads`, which resolves a model family through its bases without importing the
# other desk's classes), and the documents sldb itself reports as covering the file
# (`anchors_resolve` by target and by tag) are included with the `via` sldb gives. Read-only.

#: The work-document families delivered: decisions (`AtomAdrDoc`), pills and tasks, subtypes included.
WORK_MODEL_BASES = ("AtomAdrDoc", "PillDoc", "TaskDoc")

#: The desks whose `.sldb` stores are consulted by default, relative to the workspace root that
#: holds the specIR project (plus the passed `--store`s): deskops, sldb, the graph UI and specIR
#: itself, and `IR` where that older layout still exists.
DEFAULT_DESKS = ("deskops", "sldb", "UIs/graph_ui", "specir", "IR")

_ANCHOR_NAME = re.compile(r"\[(anchor-[0-9a-f]{16})\]|\[(anchor-[^\]]+)\]")


def _store_path(store: Any) -> Path:
    try:
        return Path(api.open_store(store, mode="readonly").store_path)
    except Exception:
        return Path(store)


def default_other_stores(store_path: Any) -> list[Path]:
    """The default other stores for `store_path`: the `.sldb` of each default desk in the workspace
    that holds this store's project, when that store exists. Derived from the store's own location
    (never from a fixed machine path), so a store outside that workspace simply has no defaults."""
    path = _store_path(store_path)
    workspace = path.parent.parent  # <workspace>/<project>/.sldb
    found = []
    for desk in DEFAULT_DESKS:
        candidate = workspace / desk / ".sldb"
        try:
            if api.store_exists(candidate):
                found.append(candidate)
        except Exception:
            if candidate.is_dir():
                found.append(candidate)
    return found


def _path_candidates(store_path: Any, file: str) -> list[str]:
    """The spellings of `file` an anchor ref may carry: as given, relative to the cwd, and relative
    to the store's project root (absolute inputs are the usual case outside the project)."""
    given = str(file).removeprefix("code:")
    path = Path(given.split("::", 1)[0])
    out = [path.as_posix()]
    roots = [Path.cwd(), _store_path(store_path).parent]
    if path.is_absolute():
        for root in roots:
            try:
                rel = path.relative_to(root.resolve())
            except ValueError:
                continue
            if rel.as_posix() not in out:
                out.append(rel.as_posix())
    return out


def _covering(store_path: Any, file: str, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """Every `{doc, via}` sldb reports as covering `file` in `store_path` (its `anchors_resolve` by
    target); empty when the store cannot be read that way (no anchors, models not importable...)."""
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for candidate in _path_candidates(store_path, file):
        try:
            answer = api.anchors_resolve(store_path, target=candidate, pythonpath=pythonpath)
        except Exception:
            continue
        for row in answer.get("documents") or []:
            found[(row["doc"], row["via"])] = {"doc": row["doc"], "via": row["via"]}
    return [found[key] for key in sorted(found)]


def _anchor_names_of(payload: dict[str, Any]) -> set[str]:
    text = str(payload.get("description") or "")
    return {m.group(1) or m.group(2) for m in _ANCHOR_NAME.finditer(text)}


def nodes_for_files(store_path: Any, files: list[str], pythonpath: str | None = None) -> dict[str, list[dict[str, Any]]]:
    """Per file, the specIR nodes anchored to it: a node counts when a `CodeAnchorDoc` covering the
    file (sldb's `anchors_resolve`, `direct`) is named in its description (the extractor's
    `[anchor-...]`), or when its description names the file as `path:line` of the fact it stands
    on. A file without nodes maps to an empty list, never to an error."""
    models = {model.__name__: model for model in DOMAIN_MODELS if api.is_model_registered(store_path, model.__name__)}
    payloads: list[dict[str, Any]] = []
    for name in models:
        try:
            payloads.extend(api.indexed_payloads(_store_path(store_path), name))
        except Exception:
            continue
    by_anchor, all_nodes = _nodes_by_anchor(payloads, models)
    return {file: _public_hits(_hits_for_file(store_path, file, pythonpath, by_anchor, all_nodes))
            for file in files}


def _nodes_by_anchor(payloads, models):
    by_anchor: dict[str, list[dict[str, Any]]] = {}
    all_nodes: list[dict[str, Any]] = []
    for row in payloads:
        node = {"export_id": f"{row['model']}:{row['name']}", "model": row["model"], "layer": layer_of(models[row["model"]]), "payload": row["payload"] or {}}
        all_nodes.append(node)
        for anchor in _anchor_names_of(node["payload"]):
            by_anchor.setdefault(anchor, []).append(node)
    return by_anchor, all_nodes


def _hits_for_file(store_path, file, pythonpath, by_anchor, all_nodes):
    hits: dict[str, dict[str, Any]] = {}
    for row in _covering(store_path, file, pythonpath):
        if row["via"] == "direct" and row["doc"].startswith("CodeAnchorDoc:"):
            for node in by_anchor.get(row["doc"].split(":", 1)[1], []):
                hits[node["export_id"]] = node
    if hits:
        return hits
    # the description of an extracted node names its facts as `path:line symbol [anchor]`
    candidates = _path_candidates(store_path, file)
    for node in all_nodes:
        text = str(node["payload"].get("description") or "")
        if any(re.search(rf"(?<![\w./-]){re.escape(candidate)}:\d+", text) for candidate in candidates):
            hits[node["export_id"]] = node
    return hits


def _public_hits(hits) -> list[dict[str, Any]]:
    return [{key: value for key, value in hits[export].items() if key != "payload"} for export in sorted(hits)]


def _work_documents(store_path: Any) -> list[dict[str, Any]]:
    """The decision/pill/task documents of a store (subtypes included, via sldb's model families),
    as `{doc, model, name, payload}`; none when the store registers none of those families."""
    path = _store_path(store_path)
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for base in WORK_MODEL_BASES:
        try:
            indexed = api.indexed_payloads(path, base)
        except Exception:
            continue
        for row in indexed:
            rows[(row["model"], row["name"])] = {"doc": f"{row['model']}:{row['name']}", "model": row["model"], "name": row["name"], "payload": row["payload"] or {}}
    return [rows[key] for key in sorted(rows)]


def _tag_of_layer(pointer: str, layer: str) -> bool:
    """Whether a `tag:` pointer names `layer`: `tag:<layer>`, `tag:layer.<layer>`,
    `tag:layer:<layer>` or any namespaced tag whose value is the layer."""
    tag = pointer.removeprefix("tag:")
    return tag == layer or tag in (f"layer.{layer}", f"layer:{layer}") or tag.rsplit(":", 1)[-1] == layer or tag.rsplit(".", 1)[-1] == layer


def _tag_covers(store_cache: dict[str, Any], store_path: Any, tag: str, candidates: list[str], pythonpath: str | None) -> bool:
    if tag not in store_cache:
        try:
            answer = api.anchors_resolve(store_path, tag=tag, pythonpath=pythonpath)
            store_cache[tag] = {row["path"] for row in answer.get("code") or []}
        except Exception:
            store_cache[tag] = set()
    return bool(store_cache[tag] & set(candidates))


def _other_stores(store_path: Any, stores: list[Any] | None) -> list[Path]:
    others: list[Path] = []
    seen: set[str] = set()
    for candidate in [*(stores or []), *default_other_stores(store_path)]:
        resolved = str(_store_path(candidate).resolve())
        if resolved not in seen:
            seen.add(resolved)
            others.append(Path(resolved))
    return others


def _add_found(found: dict[tuple[str, str, str], dict[str, Any]], doc: str, model: str, via: str, node: str) -> None:
    found[(doc, via, node)] = {"doc": doc, "model": model, "via": via, "node": node}


@dataclass(frozen=True)
class _StoreDocumentsParams:
    """El contexto por store de la búsqueda de documentos de trabajo de un archivo."""

    other: Path
    file: str
    nodes: list[dict[str, Any]]
    candidates: list[str]
    pythonpath: str | None
    tag_cache: dict[str, Any] = field(default_factory=dict)


def _covering_documents(found: dict[tuple[str, str, str], dict[str, Any]], work_by_doc: dict[str, dict[str, Any]], params: _StoreDocumentsParams) -> None:
    for row in _covering(params.other, params.file, params.pythonpath):
        hit = work_by_doc.get(row["doc"])
        if hit is None:
            continue
        for node in params.nodes:
            _add_found(found, hit["doc"], hit["model"], row["via"], node["export_id"])


def _pointer_via(pointer: str, node: dict[str, Any], params: _StoreDocumentsParams) -> str | None:
    export = node["export_id"]
    if pointer == f"doc:{export}":
        return "direct"
    if pointer.startswith("code:"):
        return "direct" if pointer.removeprefix("code:").split("::", 1)[0] in params.candidates else None
    if pointer.startswith("tag:") and _tag_of_layer(pointer, node["layer"]):
        return pointer
    if pointer.startswith("tag:") and _tag_covers(params.tag_cache, params.other, pointer.removeprefix("tag:"), params.candidates, params.pythonpath):
        return pointer
    return None


def _pointer_documents(found: dict[tuple[str, str, str], dict[str, Any]], row: dict[str, Any], params: _StoreDocumentsParams) -> None:
    payload = row["payload"]
    pointers = [str(p) for p in (payload.get("pointers") or []) if isinstance(p, str)]
    # An ADR also names what it applies to in `references` (free text in deskops):
    # only an exact export id or code reference there counts as pointing at the node/file.
    references = [str(p) for p in (payload.get("references") or []) if isinstance(p, str)]
    for node in params.nodes:
        export = node["export_id"]
        for pointer in pointers:
            via = _pointer_via(pointer, node, params)
            if via is not None:
                _add_found(found, row["doc"], row["model"], via, export)
        if export in references or params.file in references or any(c in references for c in params.candidates):
            _add_found(found, row["doc"], row["model"], "direct", export)


def _store_documents(found: dict[tuple[str, str, str], dict[str, Any]], params: _StoreDocumentsParams) -> None:
    work = _work_documents(params.other)
    work_by_doc = {row["doc"]: row for row in work}
    _covering_documents(found, work_by_doc, params)
    for row in work:
        _pointer_documents(found, row, params)


@dataclass(frozen=True)
class _FileDocumentsParams:
    """El contexto por archivo (sin store) de la búsqueda en todos los otros stores."""

    store_path: Any
    file: str
    nodes: list[dict[str, Any]]
    pythonpath: str | None


def _file_documents(found: dict[tuple[str, str, str], dict[str, Any]], others: list[Path], params: _FileDocumentsParams) -> None:
    candidates = _path_candidates(params.store_path, params.file)
    for other in others:
        _store_documents(found, _StoreDocumentsParams(other, params.file, params.nodes, candidates, params.pythonpath))


def _by_file(nodes_by_file: dict[str, list[dict[str, Any]]], documents: list[dict[str, Any]]) -> dict[str, Any]:
    return {file: {"nodes": [n["export_id"] for n in rows], "documents": [d for d in documents if d["node"] in {n["export_id"] for n in rows}]} for file, rows in nodes_by_file.items()}


def work_documents_for_files(store_path: Any, files: list[str], stores: list[Any] | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """The impact of changing `files`: the specIR nodes anchored to them and the work documents of
    the other stores that point at those nodes (or at their layer), each `{doc, model, via, node}`
    sorted by doc. `via` is `direct` or `tag:<tag>`, as sldb's `anchors_resolve` spells it. A file
    without nodes contributes nothing and is not an error. Read-only."""
    nodes_by_file = nodes_for_files(store_path, files, pythonpath)
    others = _other_stores(store_path, stores)
    found: dict[tuple[str, str, str], dict[str, Any]] = {}
    for file in files:
        nodes = nodes_by_file[file]
        if not nodes:
            continue
        _file_documents(found, others, _FileDocumentsParams(store_path, file, nodes, pythonpath))
    documents = sorted(found.values(), key=lambda r: (r["doc"], r["node"], r["via"]))
    nodes = sorted({node["export_id"] for rows in nodes_by_file.values() for node in rows})
    return {"files": list(files), "nodes": nodes, "documents": documents, "by_file": _by_file(nodes_by_file, documents)}

FILE:src/specir/extract/plan.py
"""What the rules of specIR plan to write: nodes and edges, each with the rule that made it and
the facts it stands on (the facts are anchored when the plan is written, `write.py`)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

#: Where a planned document lands in the store's project, relative to its root.
DOCUMENT_DIR = "specir/extracted"
ANCHOR_DIR = "specir/anchors"

#: Name prefix by model: document names are unique in a store whatever their model.
PREFIXES = {
    "ApiOperationDoc": "api", "ApiFieldDoc": "field", "HandlerDoc": "handler", "DomainOperationDoc": "op", "PolicyDoc": "policy",
    "StateDoc": "state", "InterfaceScreenDoc": "screen", "InterfaceControlDoc": "control", "InterfaceActionDoc": "action", "DomainEntityDoc": "entity", "EntityAttributeDoc": "attribute", "TableDoc": "table", "RelationDoc": "edge", "PieceDoc": "piece",
}


def slug(text: str) -> str:
    """Lowercase letters and digits separated by single hyphens."""
    out, last = [], "-"
    for char in text.lower():
        keep = char if char.isascii() and char.isalnum() else "-"
        if keep != "-" or last != "-":
            out.append(keep)
        last = keep
    return "".join(out).strip("-")


@dataclass
class Planned:
    """One node or edge to write: `model` and `name` make its export id; `fields` are the model's
    own fields (nodes) or the RelationDoc's (edges); `facts` are the facts the rule read."""

    model: str
    name: str
    fields: dict[str, Any]
    origen: str
    rule: str
    facts: list[dict[str, Any]] = field(default_factory=list)
    #: Extra keys of an edge's `attributes`, next to its provenance and anchors.
    attributes: dict[str, Any] = field(default_factory=dict)

    @property
    def export_id(self) -> str:
        return f"{self.model}:{self.name}"

    @property
    def path(self) -> str:
        return f"{DOCUMENT_DIR}/{self.name}.md"

    def payload(self) -> dict[str, Any]:
        """The document's payload: the provenance decided in IR05 (never inferido; `declarado` only for
        the facts-less ApiOperationDoc that `extract_routes` writes from a declared route table; always
        sin_verificar, evidencia empty) plus the model's own fields."""
        assert self.origen != "declarado" or (self.model == "ApiOperationDoc" and not self.facts), "declarado is only for facts-less ApiOperationDoc of extract_routes"
        assert self.origen != "inferido", "inferido is never written by the extractor"
        if self.model == "RelationDoc":
            attributes = {"origen": self.origen, "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", "anchors": anchor_refs(self.facts), **self.attributes}
            return {**self.fields, "attributes": attributes}
        return {"origen": self.origen, "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", **self.fields}


def node_name(model: str, text: str) -> str:
    return f"{PREFIXES[model]}-{slug(text)}"


#: A name longer than this is shortened (`bounded_name`): room for the `.yaml` suffix inside 255 bytes.
MAX_NAME_BYTES = 200


def bounded_name(name: str, limit: int = MAX_NAME_BYTES) -> str:
    """`name` itself when it fits `limit` UTF-8 bytes; else a readable prefix (cut at a valid UTF-8
    boundary) + `-` + the first 12 hex of the sha256 of the full name, `limit` bytes at most."""
    raw = name.encode()
    if len(raw) <= limit:
        return name
    suffix = "-" + hashlib.sha256(raw).hexdigest()[:12]
    head = raw[: limit - len(suffix)].decode(errors="ignore")
    return head + suffix


def edge_name(source: Planned, relation: str, target: Planned) -> str:
    return bounded_name(f"{PREFIXES['RelationDoc']}-{slug(source.name)}--{relation}--{slug(target.name)}")


def where(fact: dict[str, Any]) -> str:
    """`path:line symbol [anchor]` of a fact, as the descriptions name it: the anchor is the name of
    the CodeAnchorDoc that holds the fact's fingerprints and source_hash."""
    return f"{fact['path']}:{fact['span']['start_line']} {symbol_of(fact)} [{anchor_name(ref_of(fact))}]"


def anchor_name(ref: str) -> str:
    return "anchor-" + hashlib.sha256(ref.encode()).hexdigest()[:16]


def symbol_of(fact: dict[str, Any]) -> str:
    return fact["qualified_name"]


def ref_of(fact: dict[str, Any]) -> str:
    """The `code:<path>::<name>` reference of a fact (code-anchoring.md §1): its id without the
    module's, which keeps the `~n` suffix of a repeated name."""
    module = fact["attrs"]["module"]
    name = "" if fact["id"] == module else fact["id"].removeprefix(module + ".")
    return f"code:{fact['path']}::{name}"


def anchor_refs(facts: list[dict[str, Any]]) -> list[str]:
    return sorted({ref_of(f) for f in facts})


def sentence(rule: str, facts: list[dict[str, Any]], derived: bool) -> str:
    """One sentence that names the rule and the facts it stands on (preflight-5, point 3)."""
    named = "; ".join(dict.fromkeys(where(f) for f in facts))
    how = "Derivado" if derived else "Observado"
    return f"{how} por la regla {rule} sobre los facts de código {named}."

FILE:instruccion
Cold-bundle de la tarea task-specir-usa-la-direccion-canonica-de-sldb: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py
- en robocop2, el comando integrate.suite de desk/config.json

