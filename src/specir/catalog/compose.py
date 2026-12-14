"""Write a catalog's composition into a project store, as a `CatalogCompositionDoc`.

`specir catalog compose --config <vistas.yml|store config> --store <.sldb>` first syncs
the catalog's specs into the store with `sldb.api.notations.sync_catalog` (one `SpecDoc`
per spec, with its catalog category/nav/summary), then loads the catalog with
`specir.catalog.loader.load_catalog` and creates or updates the store document
that names those categories and diagrams — the composition surface mounts (sldb's
`surface/src/core/screen-composition.ts`: categories with `diagrams` items
`{id, title, diagram_type}` and object panels `{view, binds_to}`). Everything goes
through `sldb.api`; running it twice with the same catalog changes nothing.

Each spec-backed item's `id` is the id of the `SpecDoc` the sync created for that spec
(surface uses it as `activeSpecId` of its graph editor, which opens that `SpecDoc`), not
the id of the vista that lists it: a vista with several specs mounts one item per spec.
A vista without any spec (only `src`/`puml`: an image, mmd or puml file) still enters, as
one item with the vista's own id and its `src` (relative to the project root), which
surface renders inline, read-only; every item also carries the vista's description, notes,
tags, label and nav from the loader.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import sldb.api as api
from sldb.api.notations import SpecSync, catalog_entries, load_spec, sync_catalog
from sldb.api.notations.catalog_paths import resolve_catalog_path

from specir.models.catalog_composition import (
    GRAPH_VIEW,
    SELECTED_NODE,
    TEXT_VIEW,
    CatalogCompositionDoc,
    categories_from_items,
)
from specir.catalog.loader import CatalogConfig, load_catalog, resolve_spec_path, safe_token
from specir.visual.notation_style import UnknownReferenceError

MODEL_NAME = "CatalogCompositionDoc"
MODEL_REF = "specir.models.catalog_composition:CatalogCompositionDoc"


def package_pythonpath() -> str:
    """The directory `specir` is imported from: what sldb needs to import specIR's models."""
    return str(Path(__file__).resolve().parents[2])


@dataclass(frozen=True)
class ComposeResult:
    """What a compose run did: the document it wrote (or found already current) in the store."""

    name: str
    action: str  # "created", "updated" or "unchanged"
    title: str
    categories: int
    diagrams: int


def document_name(catalog: CatalogConfig) -> str:
    """The composition document's name, derived from the catalog's project."""
    project = next((item.project for item in catalog.items if item.project), "") or catalog.project_name
    token = safe_token(project)
    return f"{token}-catalog-composition" if token else "catalog-composition"


def composition_for(catalog: CatalogConfig, items=None) -> CatalogCompositionDoc:
    """The `CatalogCompositionDoc` of a catalog: its title, its categories in loader
    order, and surface's `diagram`/`source` panels (the text one bound to the selected node).
    `items` defaults to the catalog's own; compose passes the composition ones (one per synced
    spec, keyed by `SpecDoc` id, plus one per `src`-only vista, keyed by the vista id)."""
    categories = categories_from_items(catalog.items if items is None else items)
    if not categories:
        raise ValueError("the catalog has no vistas with a spec or a src: its composition would have no categories")
    return CatalogCompositionDoc(
        title=catalog.title,
        categories=categories,
        graph_editor={"view": GRAPH_VIEW, "binds_to": "selected_diagram"},
        text_editor={"view": TEXT_VIEW, "binds_to": SELECTED_NODE},
        description="Catalog screen composition: categories and diagrams, the graph editor and the text editor of the selected node.",
    )


def _store_paths(store: Path) -> tuple[Path, Path]:
    """The `.sldb` directory and its project root, from `--store` (either one)."""
    given = Path(store)
    store_path = given if given.name == ".sldb" else given / ".sldb"
    return store_path, store_path.parent


def _ensure_store(store_path: Path, project_root: Path) -> None:
    if not api.store_exists(store_path):
        api.init_store(project_root)


def _ensure_model(store_path: Path, pythonpath: str) -> None:
    if not api.is_model_registered(store_path, MODEL_NAME):
        api.add_model(store_path, MODEL_REF, pythonpath=pythonpath)


def _existing(store_path: Path, name: str, pythonpath: str):
    """The current runtime document `CatalogCompositionDoc/<name>`, or None if the store has none."""
    rows = api.select_documents(store_path, {"model": MODEL_NAME})
    if name not in {row["name"] for row in rows}:
        return None
    return api.runtime_document(store_path, pythonpath, f"{MODEL_NAME}/{name}")


def _write(store_path: Path, name: str, composition: CatalogCompositionDoc, pythonpath: str, current) -> str:
    payload = composition.model_dump(mode="json")
    if current is None:
        api.create_document(store_path, MODEL_NAME, f"specir/{name}.md", payload, name=name, pythonpath=pythonpath)
        return "created"
    api.apply_batch(
        store_path,
        [{
            "action": "update", "id": f"{MODEL_NAME}/{name}", "model": MODEL_NAME,
            "payload": payload, "expected_version": api.doc_version(current),
        }],
        pythonpath,
    )
    return "updated"


def _sync_catalog(store_path: Path, config: Path, pythonpath: str):
    """Sync the catalog's specs into the store (`sync_catalog`: one `SpecDoc` per spec) and
    map each synced spec file to the `SpecDoc` id the sync gave it (each report's `spec_id`,
    in `catalog_entries` order)."""
    sync = SpecSync(store_path, pythonpath=pythonpath, validate=load_spec)
    reports = sync_catalog(sync, config)
    synced = {Path(entry["spec"]).resolve(): report.spec_id for entry, report in zip(catalog_entries(config), reports, strict=False)}
    return sync, synced


def _spec_doc_id(sync, synced: dict, item, spec: str) -> str | None:
    """The `SpecDoc` id of one spec of a vista: the one `sync_catalog` created, or — for a
    config `sync_catalog` does not read (a hierarchical store) — the one syncing that spec
    now, with the vista's catalog metadata. None when the spec file does not resolve."""
    path = resolve_spec_path(spec, Path(item.source_base_dir))
    if path is None:
        return None
    key = path.resolve()
    if key not in synced:
        catalog = {"category": item.category, "nav": item.nav, "summary": item.desc or item.title}
        synced[key] = sync.sync(path, notation=item.notation, catalog=catalog).spec_id
    return synced[key]


def _spec_doc_payloads(store_path: Path, pythonpath: str, names: set) -> dict:
    """The payloads of the named `SpecDoc`s of the store (title, diagram_type), by name."""
    payloads = {}
    for row in api.select_documents(store_path, {"model": "SpecDoc"}):
        if row["name"] in names:
            document = api.runtime_document(store_path, pythonpath, f"SpecDoc/{row['name']}")
            payloads[row["name"]] = api.serialize_document(document)["payload"]
    return payloads


def _relative_src(value: str, base_dir: Path, project_root: Path) -> str:
    """A vista's `src` as a path relative to the project root (keeping any `#fragment`).
    URLs are left as they are; a path that does not resolve next to the config or from the
    repository root is taken next to the config, as in the loader."""
    if "://" in value:
        return value
    path_part, sep, fragment = value.partition("#")
    try:
        resolved = resolve_catalog_path(path_part, base_dir, "src").resolve()
    except UnknownReferenceError:
        resolved = (base_dir / path_part).resolve()
    root = project_root.resolve()
    relative = resolved.relative_to(root).as_posix() if resolved.is_relative_to(root) else os.path.relpath(resolved, root)
    return f"{relative}#{fragment}" if sep and fragment else relative


def _src_value(item, project_root: Path) -> str:
    """The vista's `src` (or its `puml` path) relative to `project_root`, or `""` when it has none."""
    value = item.src or (item.puml if item.puml and not any(ch.isspace() for ch in item.puml) else None)
    return _relative_src(value, Path(item.source_base_dir), project_root) if value else ""


def _item_fields(item, item_id: str, title: str, diagram_type: str, src: str) -> dict:
    """One composition item as a mapping for `categories_from_items`: the vista's own
    description (`desc`), notes, tags, label (`lbl`), nav and `src`, under the composition's
    field names."""
    return {
        "category": item.category, "id": item_id, "title": title, "diagram_type": diagram_type,
        "description": item.desc, "notes": list(item.notes), "tags": list(item.tags),
        "label": item.lbl, "nav": item.nav, "src": src,
    }


def _entries(catalog: CatalogConfig, sync, synced: dict, project_root: Path):
    """`(item, item_id, src, is_spec)` per composition entry, in loader order: one per
    resolvable spec of each vista (the `SpecDoc` id from the sync), plus one per vista with
    no resolvable spec but a `src`/`puml` (the vista's own id and its `src`). A vista with
    neither is left out; a repeated `(category, id)` mounts only once."""
    entries, seen = [], set()
    for item in catalog.items:
        spec_ids = [spec_id for spec_id in (_spec_doc_id(sync, synced, item, spec) for spec in item.specs) if spec_id]
        if not spec_ids:
            src = _src_value(item, project_root)
            if src and (item.category, item.id) not in seen:
                seen.add((item.category, item.id))
                entries.append((item, item.id, src, False))
            continue
        for spec_id in spec_ids:
            if (item.category, spec_id) not in seen:
                seen.add((item.category, spec_id))
                entries.append((item, spec_id, _src_value(item, project_root), True))
    return entries


def _composition_items(catalog: CatalogConfig, sync, synced: dict, store_path: Path, pythonpath: str, project_root: Path):
    """The composition items of a catalog, in loader order: `_entries` with each spec-backed
    entry's title and diagram_type from its `SpecDoc`; a `src`-only entry keeps its vista's
    title/type and carries its `src`, which surface renders inline read-only."""
    entries = _entries(catalog, sync, synced, project_root)
    payloads = _spec_doc_payloads(store_path, pythonpath, {item_id for _item, item_id, _src, is_spec in entries if is_spec})
    mounted = []
    for item, item_id, src, is_spec in entries:
        payload = payloads.get(item_id) or {} if is_spec else {}
        title = payload.get("title") or item.title
        diagram_type = payload.get("diagram_type") or item.diagram_type
        mounted.append(_item_fields(item, item_id, title, diagram_type, src))
    return mounted


def compose_catalog(config: Path, store: Path) -> ComposeResult:
    """Sync the catalog's specs into the store and create or update its `CatalogCompositionDoc`.

    The document is named after the catalog's project; when the stored composition
    already equals the one this catalog builds, nothing is written (`unchanged`)."""
    catalog = load_catalog(Path(config))
    name = document_name(catalog)
    store_path, project_root = _store_paths(store)
    pythonpath = package_pythonpath()
    _ensure_store(store_path, project_root)
    sync, synced = _sync_catalog(store_path, Path(config), pythonpath)
    items = _composition_items(catalog, sync, synced, store_path, pythonpath, project_root)
    composition = composition_for(catalog, items)
    _ensure_model(store_path, pythonpath)
    current = _existing(store_path, name, pythonpath)
    if current is not None:
        held = CatalogCompositionDoc.model_validate(api.serialize_document(current)["payload"])
        if held == composition:
            action = "unchanged"
        else:
            action = _write(store_path, name, composition, pythonpath, current)
    else:
        action = _write(store_path, name, composition, pythonpath, None)
    return ComposeResult(
        name=name, action=action, title=composition.title,
        categories=len(composition.categories), diagrams=sum(len(c.diagrams) for c in composition.categories),
    )


__all__ = ["MODEL_NAME", "ComposeResult", "compose_catalog", "composition_for", "document_name"]
