"""Writing a plan to a store: every anchor is checked before anything is written, and anchors to
write travel in the same `apply_batch` as the documents and relations, so a rejected batch (sldb
prevalidates the whole batch) leaves nothing behind and a retry does not find half of the previous
attempt already tracked."""

from __future__ import annotations

import subprocess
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
#: What a pass regenerates, so it stays out of git in the analysed project (paths relative to its root).
IGNORED_PATHS = ("specir/extracted/", "specir/anchors/")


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
    held = fields.get("anchors") or []
    # A node names its CodeAnchorDocs; a relation holds the refs of its facts directly (M2b).
    refs = list(held) if key[0] == "RelationDoc" else [params.anchored[n] for n in held if n in params.anchored]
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


def ignore_extracted(root: Path) -> None:
    """Add `specir/extracted/` and `specir/anchors/` to the `.gitignore` of `root` (the folder that
    holds the `.sldb`) when it lies inside a git repository, and only those lines when missing.
    Outside git, nothing. `.sldb/store.yaml` stays tracked."""
    inside = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if inside.returncode != 0:
        return
    gitignore = root / ".gitignore"
    text = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    present = {line.strip() for line in text.splitlines()}
    missing = [path for path in IGNORED_PATHS if path not in present]
    if missing:
        sep = "" if not text or text.endswith("\n") else "\n"
        gitignore.write_text(text + sep + "\n".join(missing) + "\n", encoding="utf-8")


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
    ignore_extracted(store.parent)
    return report
