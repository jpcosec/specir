"""The rules of React and of HTTP clients over the generic facts of sldb for TS, TSX, JS and JSX:
`attrs.handlers` of a component (element, attribute, handler) and `attrs.calls` of a function or
component (name, first_arg, canonical). One mapping for the four extensions: it reads facts, never code.

What a rule reads as it stands is `observado` (the control a handler sits on, the action a handler
is); what it assembles is `derivado` (`triggers` control -> action, `invokes` action -> API operation).
Nothing here is `inferido` or `declarado`. A call that cannot be resolved is returned as not derived:
a declared gap (the facts do not show the method or the URL) or a breach (no operation in the graph).

Screens and navigation: a component that renders controls is a screen (`InterfaceScreenDoc`),
each of its controls `belongs_to` it, and a `<Route>` fact (`attrs.routes`: literal `path` and
`element` component) gives the routed component's screen that route -- the screen is created for
the routed component even without controls; a route whose component no fact shows gets a screen
of its own with the component in `desconocidos`, and a route without a literal path (an index or
dynamic route) is a declared gap. A handler call that changes the route (`navigate`,
`router.push`/`replace`, `history.push`/`replace`, `window.location.assign`) with a literal `/`
route gets a `navigates_to` edge to the screen of that route (the routed component's screen when
the facts map the route to one, a screen created for the route otherwise) -- never a second
screen for a route a screen already carries. A `<Link>`/`<NavLink>` fact (`attrs.links`: literal
`to`) is a control of its component whose action `navigates_to` the screen of that route; a
non-literal `to` is a declared gap."""

from __future__ import annotations

from dataclasses import dataclass, replace

from specir.extract.control_locator import locator_from_attributes
from specir.extract.django_drf import EdgeParams, Plan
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


def _screen(plan: Plan, component: Fact, routes_by_component: dict[str, str] | None = None,
            extra: list[Fact] | None = None) -> Planned:
    """The screen of a component: one per component that renders controls (or that a `<Route>`
    serves). Its route is the literal `path` of that Route when the facts give one, else null
    and named in `desconocidos`."""
    used = [component, *(extra or [])]
    route = (routes_by_component or {}).get(component["id"])
    fields = {"title": component["qualified_name"], "route": route, "component": component["qualified_name"],
              "description": sentence(SCREEN, used, derived=False)}
    if route is None:
        fields["desconocidos"] = {"route": "los facts no dan la ruta de la pantalla (sin mapeo ruta-componente)"}
    return plan.node(Planned("InterfaceScreenDoc", node_name("InterfaceScreenDoc", component["id"]), fields,
                             "observado", SCREEN, used))


def _route_screen(plan: Plan, containing: Fact, route: str) -> Planned:
    """The screen of a route whose component no fact shows: it carries the route and declares
    the component unknown, never a second screen for a route a screen already carries."""
    wanted = normalize(route)
    for node in plan.nodes.values():
        if node.model == "InterfaceScreenDoc" and node.fields.get("route") and normalize(node.fields["route"]) == wanted:
            return node
    return plan.node(Planned("InterfaceScreenDoc", node_name("InterfaceScreenDoc", f"route:{route}"), {
        "title": route, "route": route, "component": None,
        "desconocidos": {"component": "la ruta de destino no se mapea a un componente en los facts"},
        "description": sentence(SCREEN, [containing], derived=False)}, "observado", SCREEN, [containing]))


@dataclass(frozen=True)
class _RoutesParams:
    """Los mapas de rutas que la interpretación del frontend pasa entre funciones."""

    routes_by_component: dict[str, str] | None = None
    routed_by_route: dict[tuple[str, ...], Fact] | None = None


def _destination_screen(plan: Plan, component: Fact, owner: Fact, route: str, routes: _RoutesParams) -> Planned:
    routes_by_component, routed_by_route = routes.routes_by_component, routes.routed_by_route
    wanted = normalize(route)
    for node in plan.nodes.values():
        if node.model == "InterfaceScreenDoc" and node.fields.get("route") and normalize(node.fields["route"]) == wanted:
            return node
    routed = (routed_by_route or {}).get(wanted)
    if routed is not None:
        return _screen(plan, routed, routes_by_component)
    facts = [owner] if owner is component else [component, owner]
    return plan.node(Planned("InterfaceScreenDoc", node_name("InterfaceScreenDoc", f"route:{route}"), {
        "title": route, "route": route, "component": None,
        "desconocidos": {"component": "la ruta de destino no se mapea a un componente en los facts"},
        "description": sentence(SCREEN, facts, derived=False)}, "observado", SCREEN, facts))


def _match_component(components: list[Fact], name: str | None, containing: Fact) -> Fact | None:
    """The component fact a `<Route element>` names (exact qualified name, else the unique one
    with that last segment; the containing module wins a tie), else None."""
    if not name:
        return None
    found = [c for c in components if c["qualified_name"] == name or last(c["qualified_name"]) == last(name)]
    same_module = [c for c in found if c["attrs"].get("module") == containing["attrs"].get("module")]
    pool = same_module or found
    return pool[0] if len(pool) == 1 else None


def _route_screens(plan: Plan, frontend: Facts, components: list[Fact]) -> tuple[dict[str, str], dict[tuple[str, ...], Fact]]:
    """Pre-create the screen of every routed component (and of every route without a known
    component) from the `attrs.routes` facts, so a navigation to a route always lands on its
    one screen. Returns (`component id -> literal route`, `normalized route -> component fact`).
    A route without a literal path is a declared gap."""
    by_component: dict[str, str] = {}
    by_route: dict[tuple[str, ...], Fact] = {}
    for containing in frontend.all:
        for entry in containing["attrs"].get("routes") or []:
            path, name = entry.get("path"), entry.get("component")
            if not (isinstance(path, str) and path):
                plan.not_derived.append(f"{containing['path']}:{entry.get('line')} Route({name}): la ruta no es un literal en los facts (hueco declarado: ruta index o dinámica); no se sabe la ruta de la pantalla")
                continue
            component = _match_component(components, name, containing)
            if component is None:
                _route_screen(plan, containing, path)
                continue
            by_component.setdefault(component["id"], path)
            by_route.setdefault(normalize(path), component)
            _screen(plan, component, by_component, extra=[containing] if containing is not component else [])
    return by_component, by_route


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
    components = frontend.of_kind("component")
    routes_by_component, routed_by_route = _route_screens(plan, frontend, components)
    for component in components:
        handlers = component["attrs"].get("handlers") or []
        seen: dict[str, int] = {}
        for entry in handlers:
            key = f"{entry['element']}.{entry['attribute']}"
            seen[key] = seen.get(key, 0) + 1
            _handler(_HandlerParams(plan, frontend, functions, operations, component, entry, seen[key], len(handlers), _RoutesParams(routes_by_component, routed_by_route)))
        for index, entry in enumerate(component["attrs"].get("links") or [], start=1):
            _link(plan, component, entry, index, _RoutesParams(routes_by_component, routed_by_route))
    return plan


def _link(plan: Plan, component: Fact, entry: dict, index: int, routes: _RoutesParams) -> None:
    """A `<Link>`/`<NavLink>` of a component: a control of its screen whose action `navigates_to`
    the screen of the literal `to` (the routed component's screen when the route is served by
    one). A non-literal `to` is a declared gap."""
    routes_by_component = routes.routes_by_component
    element, to = entry.get("element") or "Link", entry.get("to")
    if not (isinstance(to, str) and to.startswith("/")):
        plan.not_derived.append(f"{component['path']}:{entry.get('line')} {element}: el destino no es un literal con / inicial en los facts (hueco declarado: destino dinámico); no se sabe la pantalla de destino")
        return
    locator = locator_from_attributes(element, entry.get("attributes"))
    fields = {
        "title": f"{component['qualified_name']} {element}", "kind": element, "component": component["qualified_name"],
        **locator,
        "description": sentence(CONTROL, [component], derived=False),
    }
    missing = {k: "el elemento no trae ese atributo estático en los facts" for k in ("test_id", "accessible_name") if not locator[k]}
    if missing:
        fields["desconocidos"] = missing
    control = plan.node(Planned("InterfaceControlDoc", node_name("InterfaceControlDoc", f"{component['id']}.{element}.link{index}"), fields, "observado", CONTROL, [component]))
    action = plan.node(Planned("InterfaceActionDoc", node_name("InterfaceActionDoc", f"{component['id']}.{element}.navigates:{to}"), {
        "title": f"{element} a {to}", "event": "click", "description": sentence(NAVIGATES_TO, [component], derived=False)}, "observado", NAVIGATES_TO, [component]))
    plan.edge(EdgeParams("triggers", control, action, TRIGGERS, [component], f"El elemento {element} (línea {entry.get('line')}) se activa con un clic y lleva a {to}."))
    screen = _screen(plan, component, routes_by_component)
    plan.edge(EdgeParams("belongs_to", control, screen, BELONGS_TO, [component], f"El control {element} se muestra en la pantalla {component['qualified_name']}."))
    destination = _destination_screen(plan, component, component, to, routes)
    plan.edge(EdgeParams("navigates_to", action, destination, NAVIGATES_TO, [component], f"El {element} (línea {entry.get('line')}) trae to={to!r}, la pantalla de destino es la de esa ruta."))


@dataclass(frozen=True)
class _HandlerParams:
    plan: Plan
    facts: Facts
    functions: dict
    operations: list
    component: Fact
    entry: dict
    index: int
    total: int
    routes: _RoutesParams


def _handler_calls(params: _HandlerParams, own: list, handler, where: str):
    if handler is not None:
        return handler["attrs"].get("calls") or [], handler
    if not own and params.total == 1:
        # the handler is declared inside the component: sldb gives its calls with the component's own
        return params.component["attrs"].get("calls") or [], params.component
    params.plan.not_derived.append(f"{where} {params.entry['handler']}: el handler no es un fact único y el componente tiene más de un handler; no se sabe qué llamadas son suyas")
    return None


def _handler(params: _HandlerParams) -> None:
    plan, facts, functions, operations, component, entry, index = (params.plan, params.facts, params.functions,
        params.operations, params.component, params.entry, params.index)
    routes_by_component = params.routes.routes_by_component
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
    plan.edge(EdgeParams("triggers", control, action, TRIGGERS, [component], f"El elemento {element} liga {attribute} a {name} (línea {component['span']['start_line']})."))
    screen = _screen(plan, component, routes_by_component)
    plan.edge(EdgeParams("belongs_to", control, screen, BELONGS_TO, [component], f"El control {element} se muestra en la pantalla {component['qualified_name']}."))
    resolved = _handler_calls(params, own, handler, where)
    if resolved is None:
        return
    calls, owner = resolved
    for call in calls:
        _call(_CallParams(plan, facts, functions, operations, action, component, owner, call, 0, params.routes))


@dataclass(frozen=True)
class _CallParams:
    plan: Plan
    facts: Facts
    functions: dict
    operations: list
    action: Planned
    component: Fact
    owner: Fact
    call: dict
    depth: int
    routes: _RoutesParams


def _call(params: _CallParams) -> None:
    plan, facts, functions, operations, action, component, owner, call, depth = (params.plan, params.facts, params.functions,
        params.operations, params.action, params.component, params.owner, params.call, params.depth)
    here = f"{owner['path']}:{call['line']}"
    route = navigation_route(call)
    if route is not None:
        destination = _destination_screen(plan, component, owner, route, params.routes)
        facts = [owner] if owner is component else [component, owner]
        plan.edge(EdgeParams("navigates_to", action, destination, NAVIGATES_TO, facts, f"La llamada {call['name']} (línea {call['line']}) cambia la ruta a {route}, la pantalla de destino."))
        return
    if last(call["name"]) == "useNavigate":
        return  # declares the navigate hook; it calls nothing the interface does
    if _is_navigation_name(call):
        plan.not_derived.append(f"{here} {call['name']}: la llamada de navegación no da una ruta literal con / inicial (hueco declarado: variable o navegación sin destino); no se sabe la pantalla de destino")
        return
    method = http_method(call)
    if method is not None:
        _resolve(_ResolveParams(plan, operations, action, component, owner, call, method, here))
    elif _is_hole(call):
        why = "fetch no da el método en los facts (hueco declarado)" if last(call["name"]) == "fetch" else "la URL no es un literal con / inicial (hueco declarado: template con expresiones, variable o llamada no canónica)"
        plan.not_derived.append(f"{here} {call['name']}: {why}")
    elif depth == 0 and call.get("canonical") and "." not in call["name"]:
        found = functions.get(call["name"], [])
        if len(found) != 1:
            plan.not_derived.append(f"{here} {call['name']}: {'ninguna función' if not found else 'más de una función'} de los facts del frontend con ese nombre; no se sigue la llamada")
            return
        for inner in found[0]["attrs"].get("calls") or []:
            _call(replace(params, owner=found[0], call=inner, depth=1))


@dataclass(frozen=True)
class _ResolveParams:
    plan: Plan
    operations: list
    action: Planned
    component: Fact
    owner: Fact
    call: dict
    method: str
    here: str


def _resolve(params: _ResolveParams) -> None:
    plan, operations, action, component, owner, call, method, here = (params.plan, params.operations, params.action,
        params.component, params.owner, params.call, params.method, params.here)
    wanted = normalize(call["first_arg"])
    matches = [o for o in operations if o.fields["method"] == method and normalize(o.fields["route"]) == wanted]
    if len(matches) != 1:
        reason = "ninguna ApiOperationDoc del grafo con ese método y ruta (brecha hacia un endpoint ausente)" if not matches else "más de una ApiOperationDoc del grafo casa"
        plan.not_derived.append(f"{here} {call['name']}({call['first_arg']!r}): {reason}: {method} {call['first_arg']}")
        return
    facts = [owner] if owner is component else [component, owner]
    plan.edge(EdgeParams("invokes", action, matches[0], INVOKES, facts, f"La llamada {call['name']} (línea {call['line']}) es {method} {call['first_arg']}, que casa con {matches[0].fields['title']}."))
