"""Writing a plan to a store: every anchor is checked before anything is written, anchors are
written with `sldb.api.anchors.write_anchor`, documents and relations by `apply_batch`."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import sldb.api as api
from sldb.api.code import code_facts
from sldb.api.anchors import check_anchors, record_anchor, write_anchor

from specir.extract.plan import ANCHOR_DIR, Planned, anchor_name, anchor_refs, ref_of

ANCHOR_MODEL = "CodeAnchorDoc"
ANCHOR_REF = "sldb.models.code_anchor_doc:CodeAnchorDoc"
#: What a verifier changed by hand and a re-extraction therefore never writes over (IR05 D4-C).
UNVERIFIED = "sin_verificar"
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


def _write_new_anchors(store: Path, pythonpath: str, root: Path, facts: dict[str, dict[str, Any]], blocks: dict[str, dict[str, Any]], states: dict[str, str], held: dict[str, Any]) -> None:
    for ref, fact in facts.items():
        name = anchor_name(ref)
        if _anchor_is_fresh(name, ref, fact, held, states):
            continue
        write_anchor(store, pythonpath, root / ANCHOR_DIR / f"{name}.md", blocks[ref], claim_of(fact), name)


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


def _retire_relation(key: tuple[str, str], old: Any, planned_ids: set[str], retire: str | None, report: ExtractionReport, changes: list[dict[str, Any]]) -> bool:
    export_id = f"{key[0]}:{key[1]}"
    if not (retire and key[0] == "RelationDoc" and export_id not in planned_ids and old.payload.get("relation_type") == retire):
        return False
    edge = old.payload.get("attributes") or {}
    if edge.get("origen") == "observado" and edge.get("verificacion") == UNVERIFIED:
        changes.append({"action": "delete", "id": key[1]})
        report.retired.append(export_id)
        return True
    return False


def _flag_moved_legacy(key: tuple[str, str], old: Any, planned_ids: set[str], anchored: dict[str, Any], states: dict[str, str], report: ExtractionReport) -> None:
    export_id = f"{key[0]}:{key[1]}"
    fields = old.payload.get("attributes") or old.payload if key[0] == "RelationDoc" else old.payload
    if export_id in planned_ids or fields.get("origen") not in ("observado", "derivado"):
        return
    text = old.payload.get("description") or old.payload.get("notes") or ""
    refs = [anchored[n] for n in ANCHOR_NAME.findall(text) if n in anchored]
    # Written by the extractor and anchored to code that moved, and the new plan no longer produces it:
    # flagged, never deleted nor modified.
    if refs and _anchors_moved(refs, states):
        report.changed.append(export_id)


def _scan_current(current: dict[tuple[str, str], Any], planned_ids: set[str], retire: str | None, anchored: dict[str, Any], states: dict[str, str], report: ExtractionReport, changes: list[dict[str, Any]]) -> None:
    for key, old in sorted(current.items()):
        if _retire_relation(key, old, planned_ids, retire, report, changes):
            continue
        _flag_moved_legacy(key, old, planned_ids, anchored, states, report)


def write_plan(store: Path, root: Path, pythonpath: str, nodes: list[Planned], edges: list[Planned], not_derived: list[str], retire: str | None = None) -> ExtractionReport:
    """Write the plan. `retire` names a relation type whose observed, unverified edges are removed when
    the plan no longer produces them (the fact they stood on is gone); anything else is never deleted."""
    facts = {ref_of(f): f for p in (*nodes, *edges) for f in p.facts}
    blocks = checked_blocks(root, facts)
    if not api.is_model_registered(store, ANCHOR_MODEL):
        api.add_model(store, ANCHOR_REF, pythonpath=pythonpath)
    states = {r.ref: r.state.value for r in check_anchors(store, pythonpath)}
    held = {d.name: d for d in api.load_runtime_documents(store, pythonpath) if d.model_name == ANCHOR_MODEL}
    _write_new_anchors(store, pythonpath, root, facts, blocks, states, held)
    current = {(d.model_name, d.name): d for d in api.load_runtime_documents(store, pythonpath) if d.model_name != ANCHOR_MODEL}
    report, changes = ExtractionReport(not_derived=list(not_derived)), []
    for planned in (*nodes, *edges):
        _apply_planned(planned, states, current.get((planned.model, planned.name)), report, changes)
    planned_ids = {p.export_id for p in (*nodes, *edges)}
    anchored = {d.name: d.payload.get("ref") for d in held.values()}
    _scan_current(current, planned_ids, retire, anchored, states, report, changes)
    if changes:
        api.apply_batch(store, changes, pythonpath)
    return report
