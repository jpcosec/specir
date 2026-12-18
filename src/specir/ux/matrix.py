"""The action matrix of a product's interface and whether each action is enabled.

`build_matrix(store)` gives one row per action, shaped as `data/schemas/action-matrix.schema.json`
says. Three questions are kept apart: does the destination exist (the store's own facts), is it
available in an environment (`deploys`/`activates`) and does a level reach it. Nothing here is a
declared state: it is all derived from the documents."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from sldb.api import doc_node_id, format_address, normalize_address
from specir.ux.graph import Graph

EXISTS = "existe"
MISSING_OPERATION = "falta_operacion"
MISSING_SERVICE = "falta_servicio"
MISSING_PACKAGE = "falta_paquete"
PENDING = "decision_pendiente"


def _operation_ready(payload: dict[str, Any]) -> bool:
    """An operation exists when something other than a declaration says so and it was verified."""
    return payload.get("origen") != "declarado" and payload.get("verificacion") == "verificado"


def _piece(graph: Graph, action: str, operations: list[str]) -> str | None:
    owner = graph.first(action, "owned_by")
    return owner or next((graph.first(op, "owned_by") for op in operations if graph.first(op, "owned_by")), None)


def _state(graph: Graph, action: str, operations: list[str], piece: str | None) -> str:
    if graph.payload(action).get("pending_decision"):
        return PENDING
    if operations and all(_operation_ready(graph.payload(op)) for op in operations):
        return EXISTS
    if not operations and not piece and graph.out(action, "navigates_to"):
        return EXISTS  # a local action: it only leads somewhere in the interface
    if piece and graph.payload(piece).get("origen") == "declarado":
        return MISSING_PACKAGE if graph.payload(piece).get("kind") == "package" else MISSING_SERVICE
    return MISSING_OPERATION


def _destination(graph: Graph, piece: str | None, operations: list[str]) -> dict[str, Any] | None:
    if piece:
        payload = graph.payload(piece)
        return {"tipo": payload.get("kind"), "nombre": payload.get("title"), "anillo": payload.get("ring"), "modulo": None}
    service = next((graph.payload(op).get("service") for op in operations if graph.payload(op).get("service")), None)
    return {"tipo": "service", "nombre": service, "anillo": None, "modulo": None} if service else None


def levels(graph: Graph) -> list[str]:
    """The access levels (policies with an order), highest first."""
    found = [p for p in graph.of("PolicyDoc") if graph.payload(p).get("order") is not None]
    return sorted(found, key=lambda p: (-graph.payload(p)["order"], p))


def required_level(graph: Graph, action: str, operations: list[str]) -> tuple[str | None, str | None, bool]:
    """(policy, permission, provisional): the policy the action declares with `governed_by`;
    else the highest one whose verbs name the verb of the operation's permission (or, without
    one, of the action, which is provisional); else the one with `*`."""
    permission = next((graph.payload(op).get("permission") for op in operations if graph.payload(op).get("permission")), None)
    ladder = levels(graph)
    declared = [p for p in ladder if p in graph.out(action, "governed_by")]
    if declared:
        return declared[0], permission, False
    verb = permission.rsplit(":", 1)[-1] if permission else graph.payload(action).get("verb")
    for wanted in (verb, "*"):
        found = [p for p in ladder if wanted in (graph.payload(p).get("default_verbs") or [])]
        if wanted and found:
            return found[0], permission, permission is None
    return None, permission, permission is None


def _level_name(graph: Graph, policy: str | None) -> str | None:
    return (graph.payload(policy).get("role") or graph.name(policy)) if policy else None


def _quality(payload: dict[str, Any]) -> dict[str, Any]:
    qa = payload.get("qa")
    if not qa:
        return {"declarada": None, "verificada": False, "motivo": payload.get("status_note") or ""}
    line = qa.get("line", "")
    declared = {"archivo": qa.get("file"), "linea": int(line) if line.isdigit() else None, "texto": qa.get("text")}
    return {"declarada": declared, "verificada": qa.get("verified") == "yes", "motivo": payload.get("status_note") or ""}


def _row(graph: Graph, action: str, root_label: str) -> dict[str, Any]:
    payload = graph.payload(action)
    view = graph.owner_view(action)
    operations = graph.out(action, "invokes")
    piece = _piece(graph, action, operations)
    policy, permission, provisional = required_level(graph, action, operations)
    access = payload.get("access") or "panel"
    screen, keys = graph.path(view) if view else (None, [])
    direct = access != "panel"
    handlers = [h for op in operations for h in graph.out(op, "handled_by")]
    operation = next((graph.payload(op).get("operation") or graph.name(op) for op in operations), None)
    level = {"nivel": _level_name(graph, policy), "provisorio": provisional, "permiso": permission,
             "procedencia": policy or ""}
    return {
        "hoja": graph.key(action),
        "capacidad": payload.get("capability"),
        "objeto": payload.get("object"),
        "accion": payload.get("verb"),
        "celda": graph.address(view) if view else None,
        "destino": _destination(graph, piece, operations),
        "justificacion": payload.get("description") or "",
        "acceso": access,
        "nivel_minimo": level,
        "nivel": level["nivel"],
        "de": [{"feature": graph.name(c), "funcion": None, "nombre": graph.payload(c).get("title")} for c in graph.out(action, "covers")],
        "clics": None if direct or not screen else len(keys),
        "camino": [root_label, *keys],
        "entrada_directa": direct,
        "ruta_entrada": (graph.payload(view).get("route") or graph.payload(screen).get("route")) if direct and view else None,
        "estado_destino": _state(graph, action, operations, piece),
        "propuesta": payload.get("proposal") or "",
        "operacion": operation,
        "handler": graph.payload(handlers[0]).get("symbol") if handlers else None,
        "prueba": next((graph.payload(op).get("evidencia") or None for op in operations), None),
        "persistencia": None,
        "tablas": [],
        "nivel_provisorio": provisional,
        "permiso_propuesto": None,
        "qa": _quality(payload),
        "entradas": payload.get("entries") or [],
        "fusiona": payload.get("merged_from") or [],
        "guarda": payload.get("guard"),
        "documento": action,
    }


def matrix_of(graph: Graph, root_label: str = "Home") -> dict[str, Any]:
    rows = sorted((_row(graph, a, root_label) for a in graph.actions()), key=lambda r: (r["hoja"], r["documento"]))
    repeated = [k for k, n in Counter(r["hoja"] for r in rows).items() if n > 1]
    if repeated:
        raise ValueError(f"two actions share a key: {', '.join(sorted(repeated))}")
    summary = dict(sorted(Counter(r["estado_destino"] for r in rows).items()))
    return {"_generado_por": "specir ux matrix", "resumen": {"acciones": len(rows), **summary}, "filas": rows}


def build_matrix(store: str | Path, root_label: str = "Home", pythonpath: str | None = None) -> dict[str, Any]:
    return matrix_of(Graph.load(store, pythonpath), root_label)


def _available(graph: Graph, row: dict[str, Any], environment: str) -> str | None:
    """Why the action's piece is not available in the environment, or None."""
    action = row["documento"]
    piece = _piece(graph, action, graph.out(action, "invokes"))
    if not piece:
        return None
    if piece not in graph.out(environment, "deploys"):
        return "not_deployed"
    if graph.payload(piece).get("kind") == "package" and piece not in graph.out(environment, "activates"):
        return "not_activated"
    return None


def _allowed(graph: Graph, row: dict[str, Any], level: str) -> bool:
    by_name = {_level_name(graph, p): graph.payload(p)["order"] for p in levels(graph)}
    if level not in by_name:
        raise ValueError(f"level {level!r} not found; levels: {', '.join(map(str, by_name)) or '(none)'}")
    return row["nivel"] is not None and by_name[level] >= by_name[row["nivel"]]


def _environment_address(environment: str) -> str:
    """The canonical address of an environment given as a bare name or as an address in any spelling."""
    if ":" in environment or "/" in environment:
        return format_address(normalize_address(environment))
    return doc_node_id(f"EnvironmentDoc:{environment}")


def build_enablement(store: str | Path, environment: str, level: str | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """Per action key: `existe`, `disponible`, `permitida` (None without a level), `habilitada`
    and `motivo`, the first that fails: a `falta_*`/`decision_pendiente` state, `not_deployed`,
    `not_activated` or `forbidden`."""
    graph = Graph.load(store, pythonpath)
    wanted = _environment_address(environment)
    if wanted not in graph.docs:
        raise ValueError(f"environment {environment!r} not found; environments: {', '.join(graph.of('EnvironmentDoc')) or '(none)'}")
    actions = {}
    for row in matrix_of(graph)["filas"]:
        exists = row["estado_destino"] == EXISTS
        unavailable = _available(graph, row, wanted)
        allowed = None if level is None else _allowed(graph, row, level)
        reason = None if exists else row["estado_destino"]
        reason = reason or unavailable or ("forbidden" if allowed is False else None)
        actions[row["hoja"]] = {"existe": exists, "disponible": exists and unavailable is None, "permitida": allowed,
                                "habilitada": reason is None, "motivo": reason}
    return {"environment": wanted, "level": level, "actions": actions}
