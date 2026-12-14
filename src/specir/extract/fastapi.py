"""The rules of FastAPI over the generic facts of sldb and, when the project publishes one, over its
OpenAPI document.

The static path reads the facts `sldb.api.code.code_facts` gives: assignments whose call is
`APIRouter(...)` or `FastAPI(...)` (with `prefix`), the `include_router(...)` calls that mount a
router under a prefix, the `@router.get(...)`/`@app.post(...)`/`api_route(methods=[...])` decorators
with their `response_model`, `operation_id` and `dependencies` kwargs, the classes with `bases`
(Pydantic models and services), the assignments of a model's fields that carry a default, and the
`calls` of a path function. What the facts do not show (the signature of a function, so the request
body and its parameters, and an annotation without a value) is reported as `desconocido` with the
fact that is missing, never invented.

The OpenAPI path reads a published `openapi.json`, or a snapshot that carries the document under its
`openapi` key, and takes from it the operations (`operationId`, method, route) and the schemas of
the request body and of the response. A static operation and an OpenAPI operation with the same
method and route are one node; the fields of the schemas hang from it with `field_of`. When the two
paths disagree the divergence is listed in `desconocidos`.

Each node names the rule that produced it and the facts it stands on. What a rule reads as it
stands is `observado`; what it assembles from several facts is `derivado`. Nothing is `inferido`
or `declarado`.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

import json
import re
from pathlib import Path
from typing import Any

from sldb.api.code import code_facts

from specir.extract.django_drf import EdgeParams, Plan
from specir.extract.facts import Fact, Facts, last
from specir.extract.plan import Planned, node_name, sentence
from specir.extract.python_cli import _is_test
from specir.extract.write import ExtractionReport, write_plan
from specir.install import package_pythonpath

VERBS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}
ROUTER_CALLS = {"APIRouter", "FastAPI"}
MODEL_BASES = {"BaseModel"}

ROUTE = "fastapi-route-decorator"
MOUNT = "fastapi-include-router-prefix"
HANDLER = "fastapi-path-function"
FIELD = "fastapi-pydantic-field"
RESPONSE = "fastapi-response-model"
EXECUTES = "fastapi-handler-calls-service"
POLICY = "fastapi-route-dependencies"
OPENAPI_OP = "openapi-operation"
OPENAPI_FIELD = "openapi-schema-field"

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache", "dist", "build"}


def _unknown(text: str) -> str:
    return f"desconocido: {text}"


def _call(fact: Fact) -> dict[str, Any]:
    """The `{func, args, kwargs}` of an assignment or call fact; a decorator is already that shape."""
    return fact["attrs"].get("call") or {} if "attrs" in fact else fact


def _call_name(fact: Fact) -> str:
    return _call(fact).get("func", "")


def _arg_text(value: Any) -> str | None:
    """The source text of a call argument: sldb gives it as text, older facts as `{text, value}`."""
    if isinstance(value, dict):
        return value.get("text")
    return value if isinstance(value, str) else None


def _arg_value(value: Any) -> Any:
    """The literal value of a call argument (unquoted string, list...), else None."""
    if isinstance(value, dict):
        return value.get("value")
    if not isinstance(value, str):
        return None
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return None


def _kwarg_text(call: dict[str, Any], name: str) -> str | None:
    return _arg_text((call.get("kwargs") or {}).get(name))


def _kwarg_literal(call: dict[str, Any], name: str) -> str | None:
    """A string kwarg of a fact, unquoted (`prefix`, `operation_id`)."""
    value = _arg_value((call.get("kwargs") or {}).get(name))
    return value if isinstance(value, str) else None


def _kwarg_value(call: dict[str, Any], name: str) -> Any:
    return _arg_value((call.get("kwargs") or {}).get(name))


def join_route(*parts: str | None) -> str:
    """The route of a decorator mounted under router and include prefixes, keeping its trailing slash."""
    pieces = [p for p in parts if p]
    if not pieces:
        return "/"
    route = ""
    for part in pieces:
        if not route:
            route = "/" + part.strip("/") if part.strip("/") else ""
        else:
            route = route.rstrip("/") + "/" + part.strip("/")
    last_part = pieces[-1]
    if last_part.endswith("/") and not route.endswith("/"):
        route += "/"
    route = re.sub(r"/{2,}", "/", route or "/")
    return route if route.startswith("/") else "/" + route


def _is_model(facts: Facts, cls: Fact) -> bool:
    return any(last(b) in MODEL_BASES for b in facts.bases(cls))


def _module(fact: Fact) -> str:
    return fact["attrs"]["module"]


# -- routers and their prefixes -------------------------------------------------------------------

def _routers(facts: Facts) -> dict[tuple[str, str], Fact]:
    found: dict[tuple[str, str], Fact] = {}
    for assignment in facts.of_kind("assignment"):
        if last(_call_name(assignment)) in ROUTER_CALLS:
            found[(_module(assignment), assignment["qualified_name"])] = assignment
    return found


def _include_map(facts: Facts, routers: dict[tuple[str, str], Fact]) -> dict[tuple[str, str], list[tuple[tuple[str, str], str, Fact]]]:
    """Where each router is mounted: child key -> [(parent key, include prefix, fact)]."""
    mounts: dict[tuple[str, str], list[tuple[tuple[str, str], str, Fact]]] = {}
    for call in facts.of_kind("call"):
        name = _call_name(call)
        if not name.endswith(".include_router"):
            continue
        args = _call(call).get("args") or []
        if not args:
            continue
        child_name = (_arg_text(args[0]) or "").strip()
        if not child_name:
            continue
        head = name.rsplit(".", 1)[0].split(".")[-1]
        child = (_module(call), child_name)
        parent = (_module(call), head)
        if child in routers:
            mounts.setdefault(child, []).append((parent, _kwarg_literal(_call(call), "prefix") or "", call))
    return mounts


def _prefixes(
    key: tuple[str, str],
    routers: dict[tuple[str, str], Fact],
    mounts: dict[tuple[str, str], list[tuple[tuple[str, str], str, Fact]]],
    seen: tuple[tuple[str, str], ...] = (),
) -> list[tuple[str, list[Fact]]]:
    """The prefixes `key` is mounted under, with the facts of the chain; `[("", [])]` for a root app."""
    if key in seen or key not in routers:
        return []
    router = routers[key]
    own = _kwarg_literal(_call(router), "prefix") or ""
    parents = mounts.get(key, [])
    if not parents:
        return [("", [router])] if last(_call_name(router)) == "FastAPI" or not own else [(own, [router])]
    out: list[tuple[str, list[Fact]]] = []
    for parent, prefix, call in parents:
        used = [router, call]
        for above, facts in _prefixes(parent, routers, mounts, (*seen, key)):
            out.append((join_route(above, prefix, own), [*facts, *used]))
        if parent not in routers:
            out.append((join_route(prefix, own), used))
    return out


# -- Pydantic models and their fields -------------------------------------------------------------

def _models(facts: Facts) -> list[Fact]:
    return [c for c in facts.of_kind("class") if _is_model(facts, c) and not _is_test(c["path"])]


def _model_fields(facts: Facts, cls: Fact) -> list[Fact]:
    return [f for f in facts.members(cls, "assignment") if not f["qualified_name"].rsplit(".", 1)[-1].startswith("_")
            and f["qualified_name"].rsplit(".", 1)[-1] != "model_config"]


def _model_named(facts: Facts, text: str | None) -> list[Fact]:
    """The model classes named in a type text (`ItemOut`, `list[ItemOut]`, `X | None`)."""
    if not text:
        return []
    found: list[Fact] = []
    for name in re.findall(r"[A-Za-z_][\w.]*", text):
        candidates = [c for c in facts.of_kind("class") if last(c["qualified_name"]) == last(name)]
        if len(candidates) == 1 and candidates[0] not in found:
            found.append(candidates[0])
    return found


def _field(plan: Plan, facts: Facts, cls: Fact, field: Fact, api: Planned, direction: str) -> Planned:
    title = f"{cls['qualified_name']}.{last(field['qualified_name'])}"
    name = node_name("ApiFieldDoc", title)
    description = f"{sentence(FIELD, [cls, field], derived=False)} {direction.capitalize()}."
    node = plan.node(Planned("ApiFieldDoc", name, {
        "title": title, "serializer": cls["qualified_name"], "description": description}, "observado", FIELD, [cls, field]))
    plan.edge(EdgeParams("field_of", node, api, FIELD, [cls, field, *api.facts], f"El campo es parte de lo que la operación {direction}."))
    return node


# -- calls a handler makes -----------------------------------------------------------------------

Resolved = tuple[Fact | None, str | None]


def _resolve_call(facts: Facts, handler: Fact, call: dict[str, Any]) -> Resolved:
    """The function or method a call of `handler` names, from the facts: (target, None) or (None, reason)."""
    name = call.get("name") or ""
    if "." not in name:
        return _resolve_function(facts, handler, name)
    owner, _, method = name.rpartition(".")
    owner = owner.split(".")[-1]
    if owner in ("self", "cls"):
        parent = facts.owner(handler)
        target = facts.member(parent, method, "method") if parent else None
        return (target, None) if target is not None else (None, f"el método {name} no está en los facts de la clase")
    resolved = _resolve_assigned(facts, handler, owner, method)
    return resolved if resolved is not None else _resolve_unique(facts, name, method)


def _resolve_function(facts: Facts, handler: Fact, name: str) -> Resolved:
    """A plain call: the function of the handler's module, else the only non-test function with that name."""
    same = [f for f in facts.of_kind("function") if f["qualified_name"] == name and _module(f) == _module(handler)]
    if len(same) == 1:
        return same[0], None
    candidates = [f for f in facts.of_kind("function") if f["qualified_name"] == name and not _is_test(f["path"])]
    if len(candidates) == 1:
        return candidates[0], None
    return None, (f"{name!r} lo definen {len(candidates)} funciones" if candidates else None)


def _resolve_assigned(facts: Facts, handler: Fact, owner: str, method: str) -> Resolved | None:
    """`servicio.metodo(...)`: the class assigned to the variable in the same module, if the facts show it."""
    assigned = next((a for a in facts.of_kind("assignment") if a["qualified_name"] == owner and _module(a) == _module(handler)), None)
    if assigned is None:
        return None
    cls_name = last(_call_name(assigned))
    classes = [c for c in facts.of_kind("class") if last(c["qualified_name"]) == cls_name]
    if len(classes) != 1:
        return None
    target = facts.member(classes[0], method, "method")
    return (target, None) if target is not None else (None, f"la clase {cls_name} no declara {method} en los facts")


def _resolve_unique(facts: Facts, name: str, method: str) -> Resolved:
    """A method named `method` that only one class declares, or a top-level function that only one module has."""
    methods = [f for f in facts.of_kind("method") if last(f["qualified_name"]) == method and not _is_test(f["path"])]
    if len(methods) == 1:
        return methods[0], None
    functions = [f for f in facts.of_kind("function") if last(f["qualified_name"]) == method and not _is_test(f["path"])]
    if len(functions) == 1:
        return functions[0], None
    if methods:
        return None, f"{name!r} lo declaran {len(methods)} métodos; no se sabe cuál llama el handler"
    return None, None


# -- the static plan -----------------------------------------------------------------------------

def _operation(plan: Plan, facts: Facts, route: str, method: str, facts_used: list[Fact], operation_id: str | None) -> Planned:
    title = f"{method.upper()} {route}"
    operation = plan.node(Planned("ApiOperationDoc", node_name("ApiOperationDoc", title), {
        "title": title, "method": method.upper(), "route": route,
        "description": sentence(ROUTE, facts_used, derived=True)}, "derivado", ROUTE, facts_used))
    if operation_id:
        operation.fields["description"] += f" operationId: {operation_id}."
    return operation


def _static(facts: Facts) -> Plan:
    plan = Plan()
    ctx = _StaticContext(facts, _routers(facts), {}, _models(facts), {})
    ctx.mounts.update(_include_map(facts, ctx.routers))
    for function in [*facts.of_kind("function"), *facts.of_kind("method")]:
        if _is_test(function["path"]):
            continue
        for decorator in function["attrs"].get("decorators") or []:
            _route(plan, ctx, function, decorator)
    for cls in ctx.models:
        if not _model_fields(facts, cls):
            plan.not_derived.append(_unknown(
                f"{cls['id']}: los campos anotados sin valor de este modelo; los hechos de sldb no traen una anotación sin valor "
                "(y las que sí tienen valor son las que se extraen)"))
    return plan


@dataclass
class _StaticContext:
    """What every decorated route of one extraction reads: the facts, routers, mounts, models and handlers seen."""

    facts: Facts
    routers: dict[tuple[str, str], Fact]
    mounts: dict[tuple[str, str], list[tuple[tuple[str, str], str, Fact]]]
    models: list[Fact]
    seen_handler: dict[str, Planned]


def _route_methods(plan: Plan, function: Fact, decorator: dict[str, Any], verb: str) -> list[str]:
    """The HTTP methods of a route decorator; empty (and recorded as unknown) for an api_route without methods."""
    if verb != "api_route":
        return [verb.upper()]
    methods = [m.upper() for m in (_kwarg_value(_call(decorator), "methods") or []) if isinstance(m, str) and m.lower() in VERBS]
    if not methods:
        plan.not_derived.append(_unknown(f"{function['id']}: api_route sin methods de los hechos"))
    return methods


def _route_path(plan: Plan, function: Fact, decorator: dict[str, Any]) -> str | None:
    """The literal path of a route decorator, else None (recorded as unknown)."""
    args = decorator.get("args") or []
    raw_path = _arg_value(args[0]) if args else None
    if isinstance(raw_path, str):
        return raw_path
    plan.not_derived.append(_unknown(f"{function['id']}: el decorador {decorator['name']} no tiene una ruta de texto literal"))
    return None


def _route(plan: Plan, ctx: _StaticContext, function: Fact, decorator: dict[str, Any]) -> None:
    """Plan the operations one route decorator of `function` declares, under every mount of its router."""
    route_name = decorator["name"]
    head = route_name.rsplit(".", 1)[0].split(".")[-1] if "." in route_name else ""
    verb = route_name.rsplit(".", 1)[-1].lower()
    key = (_module(function), head)
    if (verb not in VERBS and verb != "api_route") or key not in ctx.routers:
        return
    path = _route_path(plan, function, decorator)
    if path is None:
        return
    prefixes = _prefixes(key, ctx.routers, ctx.mounts)
    if not prefixes:
        plan.not_derived.append(_unknown(f"{function['id']}: el router {head!r} no se monta en ningún include_router de los facts"))
        return
    methods = _route_methods(plan, function, decorator, verb)
    operation_id = _kwarg_literal(_call(decorator), "operation_id")
    handler = _handler(plan, ctx.seen_handler, function)
    dependencies = _dependencies(decorator)
    for prefix, mount_facts in prefixes:
        route = join_route(prefix, path)
        for method in methods:
            used = [*mount_facts, function, *([] if not operation_id else [function])]
            operation = _operation(plan, ctx.facts, route, method, used, operation_id)
            plan.edge(EdgeParams("handled_by", operation, handler, ROUTE, [function], "La función decorada recibe la operación."))
            _response_fields(plan, ctx.facts, ctx.models, decorator, operation)
            _executes(plan, ctx.facts, function, handler)
            for name in dependencies:
                _policy(plan, operation, handler, name, [function])
            plan.not_derived.append(_unknown(
                f"{operation.export_id}: el cuerpo y los parámetros de {function['id']}; los hechos de sldb no traen la firma "
                "de la función (solo sus llamadas y decoradores), así que el modelo de entrada no se ve"))


def _handler(plan: Plan, seen: dict[str, Planned], function: Fact) -> Planned:
    if function["id"] not in seen:
        seen[function["id"]] = plan.node(Planned("HandlerDoc", node_name("HandlerDoc", function["id"]), {
            "title": function["id"], "framework": "fastapi", "symbol": function["id"],
            "description": sentence(HANDLER, [function], derived=False)}, "observado", HANDLER, [function]))
    return seen[function["id"]]


def _response_fields(plan: Plan, facts: Facts, models: list[Fact], decorator: dict[str, Any], operation: Planned) -> None:
    text = _kwarg_text(_call(decorator), "response_model")
    if not text:
        return
    for cls in _model_named(facts, text):
        for field in _model_fields(facts, cls):
            _field(plan, facts, cls, field, operation, "devuelve")
    if not any(last(c["qualified_name"]) in {last(n) for n in re.findall(r"[A-Za-z_][\w.]*", text)} for c in models):
        plan.not_derived.append(_unknown(f"{operation.export_id}: el modelo de respuesta {text!r} no es una clase de los facts"))


def _dependencies(decorator: dict[str, Any]) -> list[str]:
    text = " ".join(_arg_text(v) or "" for v in (decorator.get("kwargs") or {}).values())
    names = re.findall(r"(?:Depends|Security)\(\s*([A-Za-z_][\w.]*)", text)
    return list(dict.fromkeys(last(n) for n in names))


def _policy(plan: Plan, operation: Planned, handler: Planned, dependency: str, facts_used: list[Fact]) -> None:
    statement = f"La operación {operation.fields['title']} exige {dependency}."
    policy = plan.node(Planned("PolicyDoc", node_name("PolicyDoc", dependency), {
        "title": dependency, "statement": statement,
        "description": sentence(POLICY, facts_used, derived=True)}, "derivado", POLICY, facts_used))
    targets = [e for e in plan.edges.values() if e.fields.get("relation_type") == "executes" and e.fields.get("source_id") == handler.export_id]
    if not targets:
        plan.not_derived.append(_unknown(
            f"{operation.export_id} governed_by: no se derivó una DomainOperationDoc de {handler.fields['title']}, y governed_by solo "
            f"une una operación de dominio con su política; la política {policy.export_id} queda sin arista"))
        return
    for edge in targets:
        target = plan.nodes.get(edge.fields["target_id"])
        if target is not None:
            plan.edge(EdgeParams("governed_by", target, policy, POLICY, [*target.facts, *facts_used], statement))


def _executes(plan: Plan, facts: Facts, function: Fact, handler: Planned) -> None:
    for call in function["attrs"].get("calls") or []:
        target, why = _resolve_call(facts, function, call)
        if target is None:
            if why:
                plan.not_derived.append(_unknown(f"{handler.export_id} executes: {why}"))
            continue
        if target["id"] == function["id"] or _is_test(target["path"]):
            continue
        operation = plan.node(Planned("DomainOperationDoc", node_name("DomainOperationDoc", target["id"]), {
            "title": target["id"], "symbol": target["id"],
            "description": sentence(EXECUTES, [target], derived=False)}, "observado", EXECUTES, [target]))
        plan.edge(EdgeParams("executes", handler, operation, EXECUTES, [function, target], f"La llamada {call.get('name')} (línea {call.get('line')}) es a esta función o método de los facts."))


# -- OpenAPI -------------------------------------------------------------------------------------

def find_openapi(root: Path) -> list[Path]:
    """The `openapi*.json` and `*snapshot*.json` files under `root`, in path order."""
    found: list[Path] = []
    for path in sorted(root.rglob("*.json")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        name = path.name.lower()
        if name.startswith("openapi") or "snapshot" in name:
            found.append(path)
    return found


def read_openapi(path: str | Path) -> list[dict[str, Any]]:
    """The operations of an OpenAPI document, raw or under the `openapi` key of a snapshot.

    Raises:
        ValueError: The file is not JSON, or it has no `openapi` document nor `paths`.
    """
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"{source}: cannot read the OpenAPI document: {error}") from error
    document = data.get("openapi") if isinstance(data.get("openapi"), dict) else data
    if not isinstance(document, dict) or not isinstance(document.get("paths"), dict):
        raise ValueError(f"{source}: no OpenAPI document (neither raw nor under its 'openapi' key) with 'paths'")
    schemas = (document.get("components") or {}).get("schemas") or {}
    operations: list[dict[str, Any]] = []
    for route, item in sorted((document["paths"] or {}).items()):
        if isinstance(item, dict):
            operations.extend(_path_operations(source, document, schemas, route, item))
    return operations


def _path_operations(
    source: Path, document: dict[str, Any], schemas: dict[str, Any], route: str, item: dict[str, Any]
) -> list[dict[str, Any]]:
    """The operations of one OpenAPI path item, one per HTTP verb it declares."""
    shared = item.get("parameters") or []
    operations = []
    for method, spec in item.items():
        if method.lower() not in VERBS or not isinstance(spec, dict):
            continue
        operations.append({
            "source": str(source), "method": method.upper(), "route": route,
            "operation_id": spec.get("operationId"), "summary": spec.get("summary") or spec.get("description") or "",
            "request": _schema_fields(schemas, _request_schema(spec)),
            "response": _schema_fields(schemas, _response_schema(spec)),
            "parameters": _parameter_fields(schemas, [*shared, *(spec.get("parameters") or [])]),
            "security": [last(s) for s in _security_names(document, spec)],
        })
    return operations


def _deref(schemas: dict[str, Any], schema: Any) -> tuple[str | None, dict[str, Any]]:
    if not isinstance(schema, dict):
        return None, {}
    if "$ref" in schema:
        name = last(str(schema["$ref"]).rsplit("/", 1)[-1])
        return name, schemas.get(name) or {}
    if "items" in schema:
        return _deref(schemas, schema["items"])
    for key in ("allOf", "oneOf", "anyOf"):
        if schema.get(key):
            return _deref(schemas, schema[key][0])
    return schema.get("title"), schema


def _request_schema(spec: dict[str, Any]) -> Any:
    body = spec.get("requestBody") or {}
    for content in (body.get("content") or {}).values():
        if isinstance(content, dict) and "schema" in content:
            return content["schema"]
    return None


def _response_schema(spec: dict[str, Any]) -> Any:
    responses = spec.get("responses") or {}
    for code in ("200", "201", "202", "204", "default", *responses.keys()):
        response = responses.get(code)
        if isinstance(response, dict):
            for content in (response.get("content") or {}).values():
                if isinstance(content, dict) and "schema" in content:
                    return content["schema"]
    return None


def _ref_name(ref: Any) -> str:
    return last(str(ref).rsplit("/", 1)[-1])


def _property_type(spec: dict[str, Any]) -> str:
    """The type a property of an OpenAPI schema names: its `$ref`, its `anyOf` members, or its type/format."""
    if "$ref" in spec:
        return _ref_name(spec["$ref"])
    if spec.get("anyOf"):
        return " | ".join(str(s.get("type") or _ref_name(s.get("$ref", ""))) for s in spec["anyOf"] if isinstance(s, dict))
    return spec.get("type") or spec.get("format") or ""


def _schema_fields(schemas: dict[str, Any], schema: Any) -> list[dict[str, Any]]:
    name, resolved = _deref(schemas, schema)
    if not isinstance(resolved, dict) or not isinstance(resolved.get("properties"), dict):
        return []
    title = name or resolved.get("title") or "inline"
    required = resolved.get("required") or []
    return [
        {"schema": title, "name": field_name, "type": _property_type(spec if isinstance(spec, dict) else {}), "required": field_name in required}
        for field_name, spec in sorted(resolved["properties"].items())
    ]


def _parameter_fields(schemas: dict[str, Any], parameters: list[Any]) -> list[dict[str, Any]]:
    fields = []
    for parameter in parameters:
        if not isinstance(parameter, dict):
            continue
        spec = parameter.get("schema") or {}
        title, resolved = _deref(schemas, spec)
        fields.append({"schema": title or "parameter", "name": parameter.get("name") or "", "type": resolved.get("type") or resolved.get("format") or parameter.get("in") or "", "required": bool(parameter.get("required")), "where": parameter.get("in")})
    return [f for f in fields if f["name"]]


def _security_names(document: dict[str, Any], spec: dict[str, Any]) -> list[str]:
    declared = document.get("components", {}).get("securitySchemes", {}) if isinstance(document.get("components"), dict) else {}
    names = []
    for requirement in spec.get("security") or []:
        if isinstance(requirement, dict):
            names.extend(requirement.keys())
    return [n for n in names if n in declared] or names


def _openapi_field(plan: Plan, operation: Planned, item: dict[str, Any], direction: str, source: str) -> Planned:
    title = f"{item['schema']}.{item['name']}"
    name = node_name("ApiFieldDoc", title)
    mark = "obligatorio" if item.get("required") else "opcional"
    description = f"Observado por la regla {OPENAPI_FIELD} en {source}: {direction} {item['type'] or 'sin tipo'} ({mark})."
    node = plan.node(Planned("ApiFieldDoc", name, {"title": title, "serializer": item["schema"], "description": description}, "observado", OPENAPI_FIELD, []))
    plan.edge(EdgeParams("field_of", node, operation, OPENAPI_FIELD, [], f"El esquema {item['schema']} declara el campo {item['name']} en el {direction}."))
    return node


def _openapi(plan: Plan, operations: list[dict[str, Any]], static: dict[str, Planned], operation_ids: dict[str, Planned]) -> None:
    for item in operations:
        operation = _openapi_operation(plan, item, static, operation_ids)
        if item["operation_id"]:
            operation_ids[item["operation_id"]] = operation
        for field in item["request"]:
            _openapi_field(plan, operation, field, "cuerpo de la petición", item["source"])
        for field in item["response"]:
            _openapi_field(plan, operation, field, "respuesta", item["source"])
        for field in item["parameters"]:
            _openapi_field(plan, operation, field, f"parámetro {field.get('where') or ''}".strip(), item["source"])
        for name in item["security"]:
            _openapi_security(plan, operation, name, item["source"])


def _openapi_operation(plan: Plan, item: dict[str, Any], static: dict[str, Planned], operation_ids: dict[str, Planned]) -> Planned:
    """The ApiOperationDoc an OpenAPI operation is: the static one it matches by route or operationId, or a new one."""
    key = (item["method"], item["route"].rstrip("/") or "/")
    operation_id = item["operation_id"] or "sin operationId"
    merge = static.get(key) or (operation_ids.get(item["operation_id"]) if item["operation_id"] else None)
    if merge is None:
        title = f"{item['method']} {item['route']}"
        description = f"Observado por la regla {OPENAPI_OP} en {item['source']}: operationId {operation_id}."
        if item["summary"]:
            description += f" {item['summary']}"
        operation = plan.node(Planned("ApiOperationDoc", node_name("ApiOperationDoc", title), {
            "title": title, "method": item["method"], "route": item["route"], "description": description}, "observado", OPENAPI_OP, []))
        static[key] = operation
        return operation
    if (merge.fields.get("method"), merge.fields.get("route", "").rstrip("/") or "/") != key:
        plan.not_derived.append(_unknown(
            f"{merge.export_id}: el OpenAPI de {item['source']} declara {item['method']} {item['route']} con operationId "
            f"{item['operation_id']!r}, pero el código da {merge.fields.get('method')} {merge.fields.get('route')}"))
    merge.fields["description"] += f" También observado por la regla {OPENAPI_OP} en {item['source']} (operationId {operation_id})."
    return merge


def _openapi_security(plan: Plan, operation: Planned, name: str, source: str) -> None:
    """The PolicyDoc of one security scheme of an operation, governing the domain operations its handlers execute."""
    policy = plan.node(Planned("PolicyDoc", node_name("PolicyDoc", name), {
        "title": name, "statement": f"La operación {operation.fields['title']} exige el esquema de seguridad {name}.",
        "description": f"Observado por la regla {OPENAPI_OP} en {source}: security {name}."}, "observado", OPENAPI_OP, []))
    handlers = _handlers_of(plan, operation)
    targets = [e for e in plan.edges.values() if e.fields.get("relation_type") == "executes" and e.fields.get("source_id") in handlers]
    for edge in targets:
        target = plan.nodes.get(edge.fields["target_id"])
        if target is not None:
            plan.edge(EdgeParams("governed_by", target, policy, OPENAPI_OP, [], f"El OpenAPI declara {name} para esta operación."))


def _handlers_of(plan: Plan, operation: Planned) -> set[str]:
    return {e.fields["target_id"] for e in plan.edges.values() if e.fields.get("relation_type") == "handled_by" and e.fields.get("source_id") == operation.export_id}


def interpret_fastapi(facts: Facts, operations: list[dict[str, Any]] | None = None) -> Plan:
    """The plan of a FastAPI tree: its routes, handlers, models, fields, policies and operations, plus
    the operations of `operations` (the OpenAPI document) merged with the static ones."""
    plan = _static(facts)
    static = {(p.fields.get("method"), (p.fields.get("route") or "").rstrip("/") or "/"): p
              for p in plan.nodes.values() if p.model == "ApiOperationDoc" and p.rule == ROUTE}
    operation_ids: dict[str, Planned] = {}
    for p in static.values():
        match = re.search(r"operationId: ([\w.-]+)\.", p.fields.get("description", ""))
        if match:
            operation_ids[match.group(1)] = p
    if operations:
        _openapi(plan, operations, static, operation_ids)
    return plan


def extract_fastapi(
    root: str | Path,
    store: str | Path | None = None,
    paths: list[str] | None = None,
    openapi: str | Path | list[str | Path] | None = None,
) -> ExtractionReport:
    """Extract the FastAPI routes, handlers, Pydantic fields, domain operations and policies under
    `root` into `store` (default `<root>/.sldb`); idempotent. `openapi` is a document, a snapshot with
    the document under `openapi`, or a list of them; when it is None the `openapi*.json` and
    `*snapshot*.json` files under `root` are read if they carry an OpenAPI document.

    Raises:
        ValueError: An OpenAPI file cannot be read or a fact's anchor does not match; nothing is written.
    """
    root = Path(root).resolve()
    store_path = Path(store).resolve() if store is not None else root / ".sldb"
    result = code_facts(root, paths)
    code = [f for f in result["facts"] if f["path"].endswith(".py") and not _is_test(f["path"])]
    sources = ([openapi] if isinstance(openapi, (str, Path)) else list(openapi)) if openapi is not None else find_openapi(root)
    operations: list[dict[str, Any]] = []
    for source in sources:
        try:
            operations.extend(read_openapi(source))
        except ValueError:
            if openapi is not None:
                raise
    plan = interpret_fastapi(Facts(code), operations)
    report = write_plan(store_path, root, package_pythonpath(), list(plan.nodes.values()), list(plan.edges.values()), list(dict.fromkeys(plan.not_derived)))
    report.skipped = [s for s in result.get("skipped", []) if s.endswith(".py")]
    return report
