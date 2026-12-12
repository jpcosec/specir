"""The rules of React and of HTTP clients over the generic facts of sldb for TS, TSX, JS and JSX:
`attrs.handlers` of a component (element, attribute, handler) and `attrs.calls` of a function or
component (name, first_arg, canonical). One mapping for the four extensions: it reads facts, never code.

What a rule reads as it stands is `observado` (the control a handler sits on, the action a handler
is); what it assembles is `derivado` (`triggers` control -> action, `invokes` action -> API operation).
Nothing here is `inferido` or `declarado`. A call that cannot be resolved is returned as not derived:
a declared gap (the facts do not show the method or the URL) or a breach (no operation in the graph).

Screens and navigation: a component that renders controls is a screen (`InterfaceScreenDoc`,
route unknown: the facts carry no route-to-component mapping), each of its controls `belongs_to`
it, and a handler call that changes the route (`navigate`, `router.push`/`replace`,
`history.push`/`replace`, `window.location.assign`) with a literal `/` route gets a
`navigates_to` edge to the screen of that route, created when no screen carries it."""

from __future__ import annotations

from specir.extract.control_locator import locator_from_attributes
from specir.extract.django_drf import Plan
from specir.extract.facts import Fact, Facts, last
from specir.extract.plan import Planned, node_name, sentence

#: The extensions whose facts this module maps (the same code for every one of them).
FRONTEND_SUFFIXES = (".ts", ".tsx", ".js", ".jsx")
HTTP_VERBS = {"get", "post", "put", "patch", "delete"}
CONTROL = "react-jsx-handler-element"
ACTION = "react-jsx-handler-function"
TRIGGERS = "react-handler-triggers-action"
INVOKES = "http-call-resolves-to-api-operation"
SCREEN = "react-component-is-screen"
BELONGS_TO = "react-control-belongs-to-screen"
NAVIGATES_TO = "react-action-navigates-to-screen"


def normalize(route: str) -> tuple[str, ...]:
    """A route as segments, without query nor trailing slash, every `{x}` the same parameter."""
    path = route.split("?", 1)[0].split("#", 1)[0]
    return tuple("{}" if s.startswith("{") and s.endswith("}") else s for s in path.strip("/").split("/") if s)


def http_method(call: dict) -> str | None:
    """The method of an HTTP call (rule c): a canonical call whose last name segment is an HTTP verb
    and whose first argument is a literal route starting with `/`; else None."""
    first = call.get("first_arg")
    if call.get("canonical") and last(call["name"]).lower() in HTTP_VERBS and isinstance(first, str) and first.startswith("/"):
        return last(call["name"]).upper()
    return None


def navigation_route(call: dict) -> str | None:
    """The literal route a routing call changes to, else None: `navigate('/x')`,
    `router.push('/x')`/`router.replace('/x')`, `history.push('/x')`, `window.location.assign('/x')`."""
    first = call.get("first_arg")
    if not (call.get("canonical") and isinstance(first, str) and first.startswith("/")):
        return None
    name, seg = call["name"], last(call["name"])
    if seg == "navigate" and "." not in name:
        return first
    if seg in ("push", "replace") and any(token in name for token in ("router", "history")):
        return first
    if name == "window.location.assign":
        return first
    return None


def _is_navigation_name(call: dict) -> bool:
    """A routing call by name whose route is not a literal (a variable, `navigate(-1)`): a declared gap."""
    name, seg = call["name"], last(call["name"])
    return seg == "navigate" and "." not in name or seg in ("push", "replace") and any(t in name for t in ("router", "history")) or name == "window.location.assign"


def _screen(plan: Plan, component: Fact) -> Planned:
    """The screen of a component: one per component that renders controls. Its route is not in
    the facts (no route-to-component mapping), so it is null and named in `desconocidos`."""
    return plan.node(Planned("InterfaceScreenDoc", node_name("InterfaceScreenDoc", component["id"]), {
        "title": component["qualified_name"], "route": None, "component": component["qualified_name"],
        "desconocidos": {"route": "los facts no dan la ruta de la pantalla (sin mapeo ruta-componente)"},
        "description": sentence(SCREEN, [component], derived=False)}, "observado", SCREEN, [component]))


def _destination_screen(plan: Plan, component: Fact, owner: Fact, route: str) -> Planned:
    wanted = normalize(route)
    for node in plan.nodes.values():
        if node.model == "InterfaceScreenDoc" and node.fields.get("route") and normalize(node.fields["route"]) == wanted:
            return node
    facts = [owner] if owner is component else [component, owner]
    return plan.node(Planned("InterfaceScreenDoc", node_name("InterfaceScreenDoc", f"route:{route}"), {
        "title": route, "route": route, "component": None,
        "desconocidos": {"component": "la ruta de destino no se mapea a un componente en los facts"},
        "description": sentence(SCREEN, facts, derived=False)}, "observado", SCREEN, facts))


def _is_hole(call: dict) -> bool:
    """A call that looks like an HTTP call by its name but gives no literal route (a template with
    expressions, a variable, a non canonical callee)."""
    first = call.get("first_arg")
    verb = last(call["name"]).lower() in HTTP_VERBS and "." in call["name"]
    if last(call["name"]) == "fetch":
        return True  # the method is not in the facts, even when the URL is a literal
    return verb and not (call.get("canonical") and isinstance(first, str) and first.startswith("/"))


def interpret_frontend(facts: Facts, operations: list[Planned]) -> Plan:
    """Controls, actions, `triggers` and `invokes` of the frontend facts, resolved against `operations`
    (the ApiOperationDoc of the graph, as Planned without facts)."""
    plan = Plan()
    code = [f for f in facts.all if f["path"].endswith(FRONTEND_SUFFIXES)]
    frontend = Facts(code)
    functions: dict[str, list[Fact]] = {}
    for fact in frontend.of_kind("function", "component"):
        functions.setdefault(fact["qualified_name"], []).append(fact)
    for component in frontend.of_kind("component"):
        handlers = component["attrs"].get("handlers") or []
        seen: dict[str, int] = {}
        for entry in handlers:
            key = f"{entry['element']}.{entry['attribute']}"
            seen[key] = seen.get(key, 0) + 1
            _handler(plan, frontend, functions, operations, component, entry, seen[key], len(handlers))
    return plan


def _handler(plan, facts, functions, operations, component, entry, index, total) -> None:
    where = f"{component['path']}:{component['span']['start_line']}"
    element, attribute, name = entry["element"], entry["attribute"], entry["handler"]
    suffix = "" if index == 1 else f".{index}"
    locator = locator_from_attributes(element, entry.get("attributes"))
    fields = {
        "title": f"{component['qualified_name']} {element}", "kind": element, "component": component["qualified_name"],
        **locator,
        "description": sentence(CONTROL, [component], derived=False),
    }
    missing = {k: "el elemento no trae ese atributo estático en los facts" for k in ("test_id", "accessible_name") if not locator[k]}
    if missing:
        fields["desconocidos"] = missing
    control = plan.node(Planned("InterfaceControlDoc", node_name("InterfaceControlDoc", f"{component['id']}.{element}.{attribute}{suffix}"), fields, "observado", CONTROL, [component]))
    own = [f for f in functions.get(name, []) if f["attrs"]["module"] == component["attrs"]["module"] and f is not component]
    handler = own[0] if len(own) == 1 else None
    used = [component, *([handler] if handler else [])]
    event = attribute[2:].lower() if attribute.startswith("on") else attribute.lower()
    action = plan.node(Planned("InterfaceActionDoc", node_name("InterfaceActionDoc", f"{component['id']}.{name}"), {
        "title": name, "event": event, "description": sentence(ACTION, used, derived=False)}, "observado", ACTION, used))
    plan.edge("triggers", control, action, TRIGGERS, [component], f"El elemento {element} liga {attribute} a {name} (línea {component['span']['start_line']}).")
    screen = _screen(plan, component)
    plan.edge("belongs_to", control, screen, BELONGS_TO, [component], f"El control {element} se muestra en la pantalla {component['qualified_name']}.")
    if handler is not None:
        calls, owner = handler["attrs"].get("calls") or [], handler
    elif not own and total == 1:
        # the handler is declared inside the component: sldb gives its calls with the component's own
        calls, owner = component["attrs"].get("calls") or [], component
    else:
        plan.not_derived.append(f"{where} {name}: el handler no es un fact único y el componente tiene más de un handler; no se sabe qué llamadas son suyas")
        return
    for call in calls:
        _call(plan, facts, functions, operations, action, component, owner, call, depth=0)


def _call(plan, facts, functions, operations, action, component, owner, call, depth) -> None:
    here = f"{owner['path']}:{call['line']}"
    route = navigation_route(call)
    if route is not None:
        destination = _destination_screen(plan, component, owner, route)
        facts = [owner] if owner is component else [component, owner]
        plan.edge("navigates_to", action, destination, NAVIGATES_TO, facts, f"La llamada {call['name']} (línea {call['line']}) cambia la ruta a {route}, la pantalla de destino.")
        return
    if last(call["name"]) == "useNavigate":
        return  # declares the navigate hook; it calls nothing the interface does
    if _is_navigation_name(call):
        plan.not_derived.append(f"{here} {call['name']}: la llamada de navegación no da una ruta literal con / inicial (hueco declarado: variable o navegación sin destino); no se sabe la pantalla de destino")
        return
    method = http_method(call)
    if method is not None:
        _resolve(plan, operations, action, component, owner, call, method, here)
    elif _is_hole(call):
        why = "fetch no da el método en los facts (hueco declarado)" if last(call["name"]) == "fetch" else "la URL no es un literal con / inicial (hueco declarado: template con expresiones, variable o llamada no canónica)"
        plan.not_derived.append(f"{here} {call['name']}: {why}")
    elif depth == 0 and call.get("canonical") and "." not in call["name"]:
        found = functions.get(call["name"], [])
        if len(found) != 1:
            plan.not_derived.append(f"{here} {call['name']}: {'ninguna función' if not found else 'más de una función'} de los facts del frontend con ese nombre; no se sigue la llamada")
            return
        for inner in found[0]["attrs"].get("calls") or []:
            _call(plan, facts, functions, operations, action, component, found[0], inner, depth=1)


def _resolve(plan, operations, action, component, owner, call, method, here) -> None:
    wanted = normalize(call["first_arg"])
    matches = [o for o in operations if o.fields["method"] == method and normalize(o.fields["route"]) == wanted]
    if len(matches) != 1:
        reason = "ninguna ApiOperationDoc del grafo con ese método y ruta (brecha hacia un endpoint ausente)" if not matches else "más de una ApiOperationDoc del grafo casa"
        plan.not_derived.append(f"{here} {call['name']}({call['first_arg']!r}): {reason}: {method} {call['first_arg']}")
        return
    facts = [owner] if owner is component else [component, owner]
    plan.edge("invokes", action, matches[0], INVOKES, facts, f"La llamada {call['name']} (línea {call['line']}) es {method} {call['first_arg']}, que casa con {matches[0].fields['title']}.")
