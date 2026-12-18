"""The operations of an OpenAPI document into a store: an `ApiOperationDoc` per path and method,
with its service, permission and the address of its schemas, `owned_by` the service's `PieceDoc`.

The document may be a snapshot that nests it under a key (`openapi`). What is written is
`derivado` and `sin_verificar`: verifying that the operation works is the product's check, which
writes `verificacion`, `verificado_por` and `evidencia`; extracting again keeps them while the
extracted fields do not change."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import sldb.api as api
from sldb.api import doc_node_id

from specir.extract.plan import node_name
from specir.install import package_pythonpath

_METHODS = ("get", "put", "post", "delete", "patch")
_DIRECTORY = "specir/openapi"


def _document(path: Path) -> tuple[dict[str, Any], str]:
    """(the OpenAPI object, the pointer to it inside the file)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if "paths" in data:
        return data, ""
    for key, value in data.items():
        if isinstance(value, dict) and "paths" in value:
            return value, f"/{key}"
    raise ValueError(f"{path} holds no OpenAPI document (no 'paths')")


def _schema_address(file: str, pointer: str, content: dict[str, Any] | None) -> str | None:
    reference = ((content or {}).get("content", {}).get("application/json", {}).get("schema") or {}).get("$ref")
    return f"{file}#{pointer}{reference.removeprefix('#')}" if reference else None


def _lookup(operation: dict[str, Any], key: str) -> Any:
    node: Any = operation
    for part in key.split("."):
        node = node.get(part) if isinstance(node, dict) else None
    return node


def _operations(data: dict[str, Any], file: str, pointer: str, service: str, version: str, permission_key: str) -> dict[str, dict[str, Any]]:
    found = {}
    for route, methods in data["paths"].items():
        for method, operation in methods.items():
            if method not in _METHODS:
                continue
            name = operation.get("operationId") or f"{method} {route}"
            success = next((r for code, r in sorted(operation.get("responses", {}).items()) if code.startswith("2")), None)
            fields = {
                "title": operation.get("summary") or name, "method": method.upper(), "route": route, "service": service,
                "version": version, "operation": name, "permission": _lookup(operation, permission_key),
                "request_schema": _schema_address(file, pointer, operation.get("requestBody")),
                "response_schema": _schema_address(file, pointer, success),
            }
            found[node_name("ApiOperationDoc", f"{service}.{name}")] = {k: v for k, v in fields.items() if v is not None}
    return found


def _create(model: str, name: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {"action": "create", "model": model, "id": name, "path": f"{_DIRECTORY}/{name}.md", "payload": payload}


def _new(title_payload: dict[str, Any]) -> dict[str, Any]:
    return {"origen": "derivado", "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", "description": "", **title_payload}


def _changes(existing: dict[str, Any], operations: dict[str, dict[str, Any]], piece: str, service: str) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    report: dict[str, list[str]] = {"created": [], "updated": [], "unchanged": []}
    changes = []
    piece_address = doc_node_id(f"PieceDoc:{piece}")
    if piece_address not in existing:
        changes.append(_create("PieceDoc", piece, _new({"title": service, "kind": "service"})))
    for name, fields in sorted(operations.items()):
        export_id = doc_node_id(f"ApiOperationDoc:{name}")
        current = existing.get(export_id)
        if current is None:
            changes.append(_create("ApiOperationDoc", name, _new(fields)))
            changes.append(_create("RelationDoc", f"edge-{name}-owned-by", {
                "title": f"{name} owned_by {piece}", "source_id": export_id, "target_id": piece_address, "relation_type": "owned_by",
                "attributes": {"origen": "derivado", "verificacion": "sin_verificar"}, "description": "", "notes": ""}))
            report["created"].append(export_id)
        elif any(current.get(k) != v for k, v in fields.items()):
            stale = {"verificacion": "sin_verificar", "verificado_por": "", "evidencia": ""}
            changes.append({"action": "update", "id": name, "payload": {**current, **fields, **stale}})
            report["updated"].append(export_id)
        else:
            report["unchanged"].append(export_id)
    return changes, report


def extract_openapi(root: str | Path, file: str, service: str, version: str, store: str | Path | None = None,
                    permission_key: str = "x-permission") -> dict[str, list[str]]:
    """`{created, updated, unchanged}` canonical addresses (`st/Model/name`). `file` is relative to `root`; `permission_key`
    is the dotted key of an operation that holds its permission."""
    base = Path(root)
    target = Path(store) if store else base / ".sldb"
    data, pointer = _document(base / file)
    existing = {doc_node_id(f"{d.model_name}:{d.name}"): d.payload for d in api.load_runtime_documents(target, package_pythonpath())}
    operations = _operations(data, file, pointer, service, version, permission_key)
    changes, report = _changes(existing, operations, node_name("PieceDoc", service), service)
    if changes:
        api.apply_batch(target, changes, pythonpath=package_pythonpath())
    return report
