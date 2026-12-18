"""Whether the example data of a product's interface fits its contract.

For each `InterfaceExampleDoc`, the data of each operation is validated against the operation's
`response_schema` (`<file>#<JSON pointer>` from the product's root; `$ref`s resolve against the
OpenAPI or JSON Schema document holding it), and each field path the view's instances declare
must exist in the schema of one of the view's operations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema

from specir.ux.graph import Graph, canonical


def _walk(node: Any, parts: list[str]) -> Any:
    for part in parts:
        key = part.replace("~1", "/").replace("~0", "~")
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def load_schema(root: Path, address: str) -> tuple[dict[str, Any], str]:
    """(document, pointer): the nearest object along the pointer that declares `components` or
    `$defs` is the document `$ref`s resolve against, so a snapshot may nest its OpenAPI."""
    file, _, pointer = address.partition("#")
    node = json.loads((root / file).read_text(encoding="utf-8"))
    parts = [p for p in pointer.split("/") if p]
    base, rest = node, parts
    for index, part in enumerate(parts):
        if isinstance(node, dict) and ("components" in node or "$defs" in node):
            base, rest = node, parts[index:]
        node = _walk(node, [part])
    return base, "/" + "/".join(rest) if rest else ""


def validate(root: Path, address: str, data: Any) -> list[str]:
    document, pointer = load_schema(root, address)
    validator = jsonschema.Draft202012Validator({**document, "$ref": f"#{pointer}"})
    return sorted(f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in validator.iter_errors(data))


def _branches(document: dict[str, Any], schema: dict[str, Any]) -> list[dict[str, Any]]:
    """The object or array schemas a schema stands for, following `$ref`, anyOf, oneOf and allOf."""
    if "$ref" in schema:
        return _branches(document, _walk(document, schema["$ref"].lstrip("#/").split("/")))
    inner = [b for k in ("anyOf", "oneOf", "allOf") for s in schema.get(k, []) for b in _branches(document, s)]
    return inner + [schema]


def has_field(root: Path, address: str, path: str) -> bool:
    """Whether a dot path (`items[].name`) exists in the schema."""
    document, pointer = load_schema(root, address)
    current = [_walk(document, [p for p in pointer.split("/") if p])]
    for step in path.split("."):
        name, lists = step.removesuffix("[]"), step.endswith("[]")
        current = [b["properties"][name] for s in current for b in _branches(document, s) if name in b.get("properties", {})]
        if lists:
            current = [b["items"] for s in current for b in _branches(document, s) if "items" in b]
        if not current:
            return False
    return True


def _example(graph: Graph, root: Path, example: str) -> list[dict[str, Any]]:
    found = []
    for operation, text in graph.payload(example)["data"].items():
        address = graph.payload(operation).get("response_schema")
        errors = validate(root, address, json.loads(text)) if address else ["the operation names no response_schema"]
        found += [{"example": example, "view": graph.payload(example)["view"], "operation": operation, "error": e} for e in errors]
    return found


def _fields(graph: Graph, root: Path, view: str) -> list[dict[str, Any]]:
    addresses = [a for a in (graph.payload(op).get("response_schema") for op in graph.operations(view)) if a]
    return [{"view": view, "instance": instance, "error": f"field {path} is in no response of the view's operations"}
            for instance in graph.into(view, "belongs_to", "InterfaceInstanceDoc")
            for path in graph.payload(instance).get("fields") or []
            if not any(has_field(root, address, path) for address in addresses)]


def check_contract(store: str | Path, root: str | Path | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """`{ok, checked, failures, without_example}`; `root` is the product (the store's parent)."""
    graph = Graph.load(store, pythonpath)
    base = Path(root) if root else Path(store).resolve().parent
    examples = graph.of("InterfaceExampleDoc")
    views = graph.of("InterfaceViewDoc", "InterfaceScreenDoc")
    failures = [f for e in examples for f in _example(graph, base, e)]
    failures += [f for v in views for f in _fields(graph, base, v)]
    covered = {canonical(graph.payload(e)["view"]) for e in examples}
    missing = [v for v in views if v not in covered and graph.operations(v)]
    return {"ok": not failures, "checked": {"examples": len(examples), "views": len(views)},
            "failures": failures, "without_example": missing}
