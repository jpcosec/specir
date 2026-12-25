FILE:desk/tasks/task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase.md
---
sldb:
  by: agent
  at: '2026-12-18T07:22:30Z'
  authority: generated
  via: save_document_payload
id: task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
- desk/drawer/plans/modelo-coherente/decisiones.md
depends_on: []
pills: []
files:
- src/specir/extract/plan.py
- src/specir/extract/write.py
- tests/extract/test_essential_fields.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2a lo extraido del codigo guarda solo lo esencial de su clase

## Rationale

_Explain why this task exists or the business driver behind it._

M2: lo extraído guarda identidad y ancla, y el detalle se lee del código. La tabla de lo esencial por clase está en desk/drawer/plans/modelo-coherente/m2-lo-esencial.md. JP la resolvió el 2026-12-18 (decisiones.md, "M2 con la misma regla"): queda tal cual, el título se guarda como rdfs:label y se recalcula en cada pasada, y el origen sigue PROV-O.

## Goal

_Describe the concrete result this task must produce._

Los extractores de specIR escriben de cada elemento solo lo que la tabla de m2-lo-esencial.md dice que se queda: identidad, título, origen derivado, el ancla de código, sus relaciones y los campos propios de su clase (method y route en la operación de API; test_id y accessible_name en el control cuando existen). description, framework, serializer, component, kind, event, statement y RelationDoc.sitios dejan de escribirse. specir impact da los mismos nodos que antes sobre el blog.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/extract (plan.py, write.py y los extractores que arman los campos), una tabla única de lo esencial y tests/extract. Fuera: leer el detalle por el ancla (M2b), sacar lo extraído de git (M2c), los readers del plugin y los documentos que una persona escribió (authority authored).

## Implementation Path

_Outline the expected implementation route or affected surface._


1. Una sola tabla, ESENCIAL, en src/specir/extract/plan.py (o en un módulo nuevo essential.py, importado por plan.py): por modelo de sldb, los campos de payload que se escriben. Se copia de m2-lo-esencial.md:
   - ApiOperationDoc: title, method, route.
   - InterfaceControlDoc: title, test_id y accessible_name si existen.
   - El resto de los modelos que extrae specIR (HandlerDoc, DomainOperationDoc, ApiFieldDoc, InterfaceActionDoc, PolicyDoc, PieceDoc, ScreenDoc, DomainEntityDoc, EntityAttributeDoc, TableDoc, StateDoc): title.
   - Además, todos conservan lo que ya da identidad, origen y ancla: origen, verificacion, los anchors o refs de código y lo que el modelo de sldb exige como requerido. Si el modelo pide un campo que la tabla quita, se deja con su valor vacío permitido. Si no tiene ninguno, queda en la tabla con una nota y se reporta.
2. Planned (plan.py) filtra su payload con ESENCIAL antes de escribir, en un solo lugar y no en cada extractor. Los extractores pueden seguir calculando lo que calculan: lo que no es esencial no llega al store.
3. RelationDoc: sitios deja de escribirse; el resto de la relación queda igual.
4. Lo que ya está en el store con campos viejos no se toca: write.py:_same compara solo los campos del plan, así que no cuenta como cambio. Quitar los campos viejos del store es de M2c, donde lo extraído se regenera fuera de git.
5. Tests: actualizar en tests/extract las expectativas que leían description, framework y los demás campos que se quitan, sin borrar ninguna prueba. Agregar test_essential_fields.py, que extrae el blog (el fixture que ya usa test_blog_extraction.py) y comprueba que ningún documento extraído trae un campo fuera de ESENCIAL, que ApiOperationDoc trae method y route, y que ninguna relación trae sitios.
6. Impacto: tests/test_impact*.py (o el que exista para specir impact) debe pasar sin cambiar sus expectativas de nodos. Si alguna expectativa dependía de un campo quitado, detenerse y reportarlo.
Aclaraciones:
- m2-lo-esencial.md está en el repo y se lee ahí. La lista de modelos del paso 1 es completa: todo modelo extraído que no sea ApiOperationDoc ni InterfaceControlDoc guarda title. El nombre exacto de cada modelo es el de PREFIXES en plan.py (InterfaceScreenDoc, no ScreenDoc).
- title se queda en el payload con la clave title: es el rdfs:label que lee el reader de kimun (dcterms/title hoy). Se recalcula porque cada pasada lo vuelve a escribir.
- Los requeridos se leen del modelo de sldb (model_fields con is_required()). Si un requerido no está en ESENCIAL, se agrega a ESENCIAL con un comentario en el código que diga que lo exige sldb; no hace falta otra nota.
- Los extractores no se modifican salvo que una prueba lo exija: el filtro va en Planned.
- test_id y accessible_name se escriben solo si el modelo los declara; si no, nada.
- La prueba de impacto es tests/test_impact_reaches_work_documents.py. El fixture del blog es el que importa tests/extract/test_blog_extraction.py. El mínimo de 579 no cuenta la prueba nueva.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Pasa tests/extract con test_essential_fields.py nuevo, y la suite completa de specIR no baja de 579 passed. Las pruebas de impacto pasan sin cambiar los nodos esperados.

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

FILE:src/specir/extract/plan.py
"""What the rules of specIR plan to write: nodes and edges, each with the rule that made it and
the facts it stands on (the facts are anchored when the plan is written, `write.py`)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

from sldb.api import doc_node_id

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
        return doc_node_id(f"{self.model}:{self.name}")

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
    text = old.payload.get("description") or old.payload.get("notes") or ""
    refs = [params.anchored[n] for n in ANCHOR_NAME.findall(text) if n in params.anchored]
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

FILE:instruccion
Cold-bundle de la tarea task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
