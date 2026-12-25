FILE:desk/tasks/task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo.md
---
sldb:
  by: agent
  at: '2026-12-18T13:20:59Z'
  authority: generated
  via: create_document
id: task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora
- desk/drawer/plans/modelo-coherente/m2c-borrador.md
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/extract/write.py
- src/specir/impact.py
- tests/extract/test_extracted_is_ignored.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2c-2 lo extraído queda fuera de git en el proyecto analizado e impact da lo mismo

## Rationale

_Explain why this task exists or the business driver behind it._

M2 (task-mc-m2-extraccion-liviana) pide que nada de lo extraído se versione y que impact dé lo mismo que antes (README del plan, fila M2). M2c-1 lleva lo extraído a kimun como declaraciones ignoradas por git. Pero specir impact lee el grafo, las anclas y los documentos de trabajo de los otros desks con la API de sldb (src/specir/impact.py), y esos desks siguen en sldb hasta M7. sldb lee los documentos desde el disco y no desde la lista de git, así que specir/extracted/ y specir/anchors/ pueden quedar ignorados sin que impact cambie. Además, M2b dejó un respaldo por description en impact.py (_anchor_names_of y nodes_for_files) y en write.py (_flag_moved_legacy), para lo ya guardado "hasta M2c". Como cada pasada regenera lo extraído, ese respaldo ya no hace falta.

## Goal

_Describe the concrete result this task must produce._

La escritura de la extracción agrega specir/extracted/ y specir/anchors/ al .gitignore del proyecto analizado. impact da el mismo resultado con esos documentos ignorados, y el respaldo por description de M2b desaparece.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/extract/write.py, src/specir/impact.py, sus pruebas (tests/extract y tests/test_impact_reaches_work_documents.py) y una prueba nueva, tests/extract/test_extracted_is_ignored.py. Fuera: mover impact a kimun (los otros desks siguen en sldb hasta M7) y cambiar los extractores.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. write.py, al escribir un plan: si la raíz del proyecto (la carpeta que tiene el .sldb) está en un repo git, agrega specir/extracted/ y specir/anchors/ a su .gitignore si no están, y nada más. Si no está en git, no hace nada.
   - .sldb/store.yaml sigue versionado, aunque liste rutas ignoradas: se regeneran con una pasada (m2-lo-esencial.md, "Dónde vive lo extraído").
   - Si sldb necesita algo más para un store con documentos ausentes tras un clone, no se resuelve aquí: se reporta.
2. Quitar el respaldo por description:
   - impact.py: _anchor_names_of lee solo anchors, y nodes_for_files deja de buscar path:line en description.
   - write.py: _flag_moved_legacy lee solo anchors.
   - Se borran los comentarios "el respaldo se va con M2c".
   - Si una prueba dependía del respaldo, se corrige para que extraiga de nuevo, no para que guarde description.
3. tests/extract/test_extracted_is_ignored.py, sin mocks:
   - Copia a tmp_path un proyecto de fixture que ya usan las pruebas de extracción (el blog de tests/fixtures/blog_app o el de test_extract_python_cli). Le hace git init y commit, y extrae con la misma API que esas pruebas.
   - Afirma que git status --porcelain no muestra nada bajo specir/extracted/ ni specir/anchors/, y que .gitignore los tiene.
   - Afirma que specir impact sobre un archivo del proyecto (work_documents_for_files o affected, como tests/test_impact_reaches_work_documents.py) da lo mismo que en una copia idéntica donde se borra .gitignore antes de extraer. Se comparan las dos salidas enteras.
4. Correr la validación y además la suite completa de specIR, que no debe tener fallos nuevos frente a main (último main: 593 passed, 9 skipped, 1 xfailed antes de M4g y M6; la cuenta sube por las pruebas nuevas).

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_impact_reaches_work_documents.py tests/test_extract_python_cli.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación. Tras extraer, git status del proyecto no muestra lo extraído, impact da lo mismo que con lo extraído versionado, ya no queda ningún respaldo por description, y la suite completa no tiene fallos nuevos.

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

FILE:src/specir/extract/write.py
"""Writing a plan to a store: every anchor is checked before anything is written, and anchors to
write travel in the same `apply_batch` as the documents and relations, so a rejected batch (sldb
prevalidates the whole batch) leaves nothing behind and a retry does not find half of the previous
attempt already tracked."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sldb.api import doc_node_id
import sldb.api as api
from sldb.api import check_anchors, code_facts, record_anchor

from specir.extract.plan import ANCHOR_DIR, Planned, anchor_name, anchor_refs, ref_of

ANCHOR_MODEL = "CodeAnchorDoc"
ANCHOR_REF = "sldb.models.code_anchor_doc:CodeAnchorDoc"
#: What a verifier changed by hand and a re-extraction therefore never writes over (IR05 D4-C).
UNVERIFIED = "sin_verificar"
# SLDB authority of what an extractor writes, by its origin (IR05 D1-B, docs/decisiones/
# procedencia-y-divergencia.md): a derived claim is a theorem over the code, an observed one is
# generated; `declarado` (extract_routes) keeps the model's own authority, `authored`.
ORIGIN_AUTHORITY = {"derivado": "theorem", "observado": "generated"}
ANCHOR_NAME = re.compile(r"\[(anchor-[0-9a-f]{16})\]")


@dataclass
class ExtractionReport:
    """What one extraction did, as `specir.extract.extract` returns it: the export ids of the
    documents and relations created, left as they were, changed (an anchor of theirs is not
    `intact`, or their content differs), and what the facts did not let the rules derive."""

    created: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)
    not_derived: list[str] = field(default_factory=list)
    #: ApiOperationDoc with origen `declarado` no longer in the route table (`extract_routes`); never deleted.
    stale_declared: list[str] = field(default_factory=list)
    #: Files `code_facts` skipped (no installed grammar); only `extract_frontend` fills it.
    skipped: list[str] = field(default_factory=list)
    #: Unverified observed edges of the `retire` relation type whose fact is gone; deleted.
    retired: list[str] = field(default_factory=list)


def claim_of(fact: dict[str, Any]) -> str:
    span = fact["span"]
    return f"{ref_of(fact)}: {fact['kind']} en {fact['path']} líneas {span['start_line']}-{span['end_line']}, source_hash {fact['source_hash']}"


def checked_blocks(root: Path, facts: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The anchor block of every fact, each checked against the fact it anchors: the same fingerprints
    and the same source_hash. `ValueError` naming the ref of the first that does not match."""
    fresh = {f["path"]: f["source_hash"] for f in code_facts(root, sorted({f["path"] for f in facts.values()}))["facts"]}
    blocks = {}
    for ref, fact in sorted(facts.items()):
        try:
            block = record_anchor(root, ref)
        except ValueError as error:
            raise ValueError(f"{ref}: {error}") from error
        if block["seen"] != fact["fingerprints"]:
            raise ValueError(f"{ref}: the anchor does not match the fact (fingerprints differ)")
        if fresh.get(fact["path"]) != fact["source_hash"]:
            raise ValueError(f"{ref}: the anchor does not match the fact (source_hash differs)")
        blocks[ref] = block
    return blocks


def _same(existing: dict[str, Any], wanted: dict[str, Any]) -> bool:
    def blank(value: Any) -> Any:
        return None if value in ("", [], {}) else value
    return all(blank(existing.get(k)) == blank(v) for k, v in wanted.items())


def _anchor_is_fresh(name: str, ref: str, fact: dict[str, Any], held: dict[str, Any], states: dict[str, str]) -> bool:
    return name in held and states.get(ref) == "intact" and held[name].payload.get("claim") == claim_of(fact)


@dataclass(frozen=True)
class _NewAnchorsParams:
    """Lo que la escritura de anclas nuevas necesita del plan y del store."""

    store: Path
    pythonpath: str
    root: Path
    facts: dict[str, dict[str, Any]]
    blocks: dict[str, dict[str, Any]]
    states: dict[str, str]
    held: dict[str, Any]


def _anchor_changes(params: _NewAnchorsParams) -> list[dict[str, Any]]:
    """The `apply_batch` changes that (re)record every anchor that is not already fresh in the store:
    a create at the anchor's path, or an update keeping the held payload's claim and history — the
    same writes `sldb.api.write_anchor` made one by one."""
    changes: list[dict[str, Any]] = []
    for ref, fact in params.facts.items():
        name = anchor_name(ref)
        if _anchor_is_fresh(name, ref, fact, params.held, params.states):
            continue
        claim, block = claim_of(fact), params.blocks[ref]
        recorded = {"event": "recorded", "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}
        existing = params.held.get(name)
        if existing is None:
            changes.append({"action": "create", "id": name, "model": ANCHOR_MODEL, "path": f"{ANCHOR_DIR}/{name}.md", "payload": {**block, "claim": claim, "history": [recorded]}})
        else:
            payload = {**existing.payload, **block, "claim": claim or existing.payload.get("claim", ""), "history": [*existing.payload.get("history", []), recorded]}
            changes.append({"action": "update", "id": name, "payload": payload})
    return changes


def _anchors_moved(refs: Any, states: dict[str, str]) -> bool:
    return any(states.get(ref, "intact") != "intact" for ref in refs)


def _is_unverified(old: Any) -> bool:
    return (old.payload.get("verificacion") or (old.payload.get("attributes") or {}).get("verificacion")) == UNVERIFIED


def _payload_differs(old: Any, wanted: dict[str, Any], moved: bool) -> bool:
    return moved or not _same(old.payload, wanted) or not _same(old.payload.get("attributes") or {}, wanted.get("attributes") or {})


def _apply_planned(planned: Planned, states: dict[str, str], old: Any, report: ExtractionReport, changes: list[dict[str, Any]]) -> None:
    moved = _anchors_moved(anchor_refs(planned.facts), states)
    wanted = planned.payload()
    if old is None:
        changes.append({"action": "create", "id": planned.name, "model": planned.model, "path": planned.path, "payload": wanted})
        report.created.append(planned.export_id)
    elif not _is_unverified(old):
        (report.changed if moved else report.unchanged).append(planned.export_id)
    elif _payload_differs(old, wanted, moved):
        changes.append({"action": "update", "id": planned.name, "payload": wanted})
        report.changed.append(planned.export_id)
    else:
        report.unchanged.append(planned.export_id)


@dataclass(frozen=True)
class _ScanParams:
    """El contexto del barrido de documentos actuales que el plan ya no produce."""

    planned_ids: set[str]
    retire: str | None
    anchored: dict[str, Any]
    states: dict[str, str]
    report: ExtractionReport
    changes: list[dict[str, Any]]


def _retire_relation(key: tuple[str, str], old: Any, params: _ScanParams) -> bool:
    export_id = doc_node_id(f"{key[0]}:{key[1]}")
    if not (params.retire and key[0] == "RelationDoc" and export_id not in params.planned_ids and old.payload.get("relation_type") == params.retire):
        return False
    edge = old.payload.get("attributes") or {}
    if edge.get("origen") == "observado" and edge.get("verificacion") == UNVERIFIED:
        params.changes.append({"action": "delete", "id": key[1]})
        params.report.retired.append(export_id)
        return True
    return False


def _flag_moved_legacy(key: tuple[str, str], old: Any, params: _ScanParams) -> None:
    export_id = doc_node_id(f"{key[0]}:{key[1]}")
    fields = old.payload.get("attributes") or old.payload if key[0] == "RelationDoc" else old.payload
    if export_id in params.planned_ids or fields.get("origen") not in ("observado", "derivado"):
        return
    names = old.payload.get("anchors") or ANCHOR_NAME.findall(old.payload.get("description") or old.payload.get("notes") or "")  # the description fallback goes away with M2c
    refs = [params.anchored[n] for n in names if n in params.anchored]
    # Written by the extractor and anchored to code that moved, and the new plan no longer produces it:
    # flagged, never deleted nor modified.
    if refs and _anchors_moved(refs, params.states):
        params.report.changed.append(export_id)


def _scan_current(current: dict[tuple[str, str], Any], params: _ScanParams) -> None:
    for key, old in sorted(current.items()):
        if _retire_relation(key, old, params):
            continue
        _flag_moved_legacy(key, old, params)


@dataclass(frozen=True)
class WritePlanParams:
    """Los parámetros de `write_plan` que viajan juntos desde cada extractor."""

    store: Path
    root: Path
    pythonpath: str
    nodes: list[Planned]
    edges: list[Planned]
    not_derived: list[str]
    retire: str | None = None


def _write_plan_params(params: WritePlanParams | Path, args: tuple[Any, ...], kwargs: dict[str, Any]) -> WritePlanParams:
    if isinstance(params, WritePlanParams):
        if args or kwargs:
            raise TypeError("write_plan: con WritePlanParams no van argumentos sueltos")
        return params
    # compatibilidad con la firma anterior (store, root, pythonpath, nodes, edges, not_derived[, retire])
    fields = ("root", "pythonpath", "nodes", "edges", "not_derived", "retire")
    values: dict[str, Any] = dict(zip(fields, args, strict=False))
    values.update(kwargs)
    return WritePlanParams(params, **values)


def _authority_of(change: dict[str, Any]) -> str | None:
    """The SLDB authority `change` is written with: by the origin of its node or relation; None
    (the model's own) for a declared one, an anchor or a removal."""
    payload = change.get("payload") or {}
    origen = payload.get("origen") or (payload.get("attributes") or {}).get("origen")
    return ORIGIN_AUTHORITY.get(origen)


def _apply_by_authority(store: Path, anchor_changes: list[dict[str, Any]], changes: list[dict[str, Any]], pythonpath: str | None) -> None:
    """Apply the anchors and the changes in one transaction, so a failed extraction leaves nothing
    behind. SLDB stamps one authority per transaction: the one every node and relation asks for by
    its origin when they agree (`theorem` for a derived extraction); `generated` when observed and
    derived are mixed (machine-made either way, never `authored`); the model's own when something
    is declared. The exact authority per change waits on SLDB (asked in its inbox, 2026-12-17)."""
    if not (anchor_changes or changes):
        return
    asked = {_authority_of(c) for c in changes if c.get("payload")}
    if None in asked:
        authority = None
    elif len(asked) == 1:
        authority = next(iter(asked))
    else:
        authority = "generated" if asked else None
    api.apply_batch(store, [*anchor_changes, *changes], pythonpath, authority=authority)


def write_plan(params: WritePlanParams | Path, *args: Any, **kwargs: Any) -> ExtractionReport:
    """Write the plan. `retire` names a relation type whose observed, unverified edges are removed when
    the plan no longer produces them (the fact they stood on is gone); anything else is never deleted.
    Acepta un `WritePlanParams` o, por compatibilidad, los campos sueltos como antes."""
    params = _write_plan_params(params, args, kwargs)
    store, root, pythonpath = params.store, params.root, params.pythonpath
    nodes, edges = params.nodes, params.edges
    facts = {ref_of(f): f for p in (*nodes, *edges) for f in p.facts}
    blocks = checked_blocks(root, facts)
    if not api.is_model_registered(store, ANCHOR_MODEL):
        api.add_model(store, ANCHOR_REF, pythonpath=pythonpath)
    states = {r.ref: r.state.value for r in check_anchors(store, pythonpath)}
    held = {d.name: d for d in api.load_runtime_documents(store, pythonpath) if d.model_name == ANCHOR_MODEL}
    current = {(d.model_name, d.name): d for d in api.load_runtime_documents(store, pythonpath) if d.model_name != ANCHOR_MODEL}
    report, changes = ExtractionReport(not_derived=list(params.not_derived)), []
    for planned in (*nodes, *edges):
        _apply_planned(planned, states, current.get((planned.model, planned.name)), report, changes)
    planned_ids = {p.export_id for p in (*nodes, *edges)}
    anchored = {d.name: d.payload.get("ref") for d in held.values()}
    _scan_current(current, _ScanParams(planned_ids, params.retire, anchored, states, report, changes))
    anchor_changes = _anchor_changes(_NewAnchorsParams(store, pythonpath, root, facts, blocks, states, held))
    _apply_by_authority(store, anchor_changes, changes, pythonpath)
    return report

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
from sldb.api import Address, AddressError, doc_node_id, format_address, graph_path, normalize_address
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
    """The canonical address (`st/Model/name`) of a node given in any spelling of its document's address."""
    address = _document_address(node)
    return node if address is None else format_address(address)


def _document_address(text: str) -> Address | None:
    """The address of the document `text` names, in any of its spellings; None when it names none."""
    try:
        address = normalize_address(text)
    except AddressError:
        return None
    return address if address.kind == "document" else None


def _canonical_document(text: str) -> str | None:
    address = _document_address(text)
    return None if address is None else doc_node_id(f"{address.model}:{address.document}")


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
    target = export_id(node)
    relations = relation_names()
    rows = []
    for model in DOMAIN_MODELS:
        if kinds is not None and model.__name__ not in kinds or not api.is_model_registered(store_path, model.__name__):
            continue
        for row in api.select_documents(store_path, {"model": model.__name__}):
            candidate = export_id(row["export_id"])
            if candidate == target:
                continue
            source, goal = (candidate, target) if direction == "dependents" else (target, candidate)
            found = graph_path(store_path, source, goal, relations=relations, directed=True, explain=True)
            if not found:
                continue
            payload = api.serialize_document(api.runtime_document(store_path, None, f"{row['model']}/{row['name']}"))["payload"]
            rows.append({"export_id": candidate, "address": candidate, "type": row["model"], "layer": layer_of(model), "title": payload.get("title"), "path": _explained(store_path, found)})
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
    named = payload.get("anchors")
    if named:
        return {str(name) for name in named}
    # fallback for stores written before M2b; it goes away with M2c, when the extracted nodes are regenerated whole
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
        node = {"export_id": doc_node_id(f"{row['model']}:{row['name']}"), "model": row["model"], "layer": layer_of(models[row["model"]]), "payload": row["payload"] or {}}
        all_nodes.append(node)
        for anchor in _anchor_names_of(node["payload"]):
            by_anchor.setdefault(anchor, []).append(node)
    return by_anchor, all_nodes


def _hits_for_file(store_path, file, pythonpath, by_anchor, all_nodes):
    hits: dict[str, dict[str, Any]] = {}
    for row in _covering(store_path, file, pythonpath):
        anchor = _document_address(row["doc"])
        if row["via"] == "direct" and anchor is not None and anchor.model == "CodeAnchorDoc":
            for node in by_anchor.get(anchor.document, []):
                hits[node["export_id"]] = node
    if hits:
        return hits
    # fallback for stores written before M2b (goes away with M2c): the description of an extracted node
    # names its facts as `path:line symbol [anchor]`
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
            rows[(row["model"], row["name"])] = {"doc": doc_node_id(f"{row['model']}:{row['name']}"), "model": row["model"], "name": row["name"], "payload": row["payload"] or {}}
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
        hit = work_by_doc.get(_canonical_document(row["doc"]) or row["doc"])
        if hit is None:
            continue
        for node in params.nodes:
            _add_found(found, hit["doc"], hit["model"], row["via"], node["export_id"])


def _pointer_via(pointer: str, node: dict[str, Any], params: _StoreDocumentsParams) -> str | None:
    export = node["export_id"]
    if pointer.startswith("doc:") and _canonical_document(pointer.removeprefix("doc:")) == export:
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
    cited = {c for r in references if (c := _canonical_document(r))}
    for node in params.nodes:
        export = node["export_id"]
        for pointer in pointers:
            via = _pointer_via(pointer, node, params)
            if via is not None:
                _add_found(found, row["doc"], row["model"], via, export)
        if export in cited or params.file in references or any(c in references for c in params.candidates):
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

FILE:instruccion
Cold-bundle de la tarea task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
