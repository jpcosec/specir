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
