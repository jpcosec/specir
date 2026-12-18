"""La regla de `invokes` lee el método del segundo argumento (`options.method` de los facts de
sldb) para `fetch` y acepta envoltorios HTTP declarados en la configuración del extract:
con método fijo (`postJSON` -> POST) o leyendo `options.method` (`request(url, {method: ...})`).
Sin declarar, un envoltorio no se resuelve a una operación aunque traiga `options`."""

from __future__ import annotations

from pathlib import Path

import pytest

from extraction import documents, new_project

from specir.extract import extract_frontend, extract_routes
from specir.extract.react_tsx import http_method

ROUTES = (
    "routes:\n"
    "  - {method: POST, route: /api/x, title: Guardar x}\n"
    "  - {method: GET, route: /api/items, title: Listar items}\n"
    "  - {method: DELETE, route: /api/items/1, title: Borrar item}\n"
)


def _call(name: str, first_arg="/api/x", options=None, canonical=True) -> dict:
    return {"name": name, "first_arg": first_arg, "options": options or {}, "canonical": canonical}


def test_fetch_reads_the_method_of_the_second_argument() -> None:
    assert http_method(_call("fetch", options={"method": "POST"})) == "POST"
    assert http_method(_call("fetch", options={"method": "post"})) == "POST"
    assert http_method(_call("window.fetch", options={"method": "DELETE"})) == "DELETE"
    assert http_method(_call("fetch")) is None
    assert http_method(_call("fetch", options={"method": "FETCH"})) is None
    assert http_method(_call("fetch", options={"method": 1})) is None
    assert http_method(_call("fetch", options={"method": "POST"}, canonical=False)) is None
    assert http_method(_call("fetch", first_arg="api/x", options={"method": "POST"})) is None


def test_a_configured_wrapper_resolves_with_its_fixed_method_or_the_options_one() -> None:
    assert http_method(_call("postJSON"), {"postJSON": "POST"}) == "POST"
    assert http_method(_call("postJSON"), {"postJSON": "post"}) == "POST"
    assert http_method(_call("api.postJSON"), {"postJSON": "POST"}) == "POST"
    assert http_method(_call("request", options={"method": "DELETE"}), {"request": None}) == "DELETE"
    assert http_method(_call("request", options={"method": "DELETE"}), ["request"]) == "DELETE"
    assert http_method(_call("request", options={"method": "DELETE"})) is None, "sin declarar, el envoltorio no basta"
    assert http_method(_call("request"), {"request": None}) is None


def test_an_invalid_configured_method_is_named_in_the_error() -> None:
    with pytest.raises(ValueError, match="postJSON.*FETCH"):
        http_method(_call("postJSON"), {"postJSON": "FETCH"})


def _project_with_synthetic_tsx(tmp_path: Path) -> Path:
    root = new_project(tmp_path)
    table = root / "routes.yaml"
    table.write_text(ROUTES, encoding="utf-8")
    extract_routes(table, root / ".sldb")
    src = root / "frontend" / "src"
    src.mkdir(parents=True)
    # Un componente por handler: con más de un handler los facts no atribuyen las llamadas a cada uno.
    components = {
        "SaveButton": ("save", "fetch('/api/x', {method: 'POST'})"),
        "LoadButton": ("load", "request('/api/items', {method: 'GET'})"),
        "RemoveButton": ("remove", "removeJson('/api/items/1')"),
        "BareButton": ("bare", "fetch('/api/x')"),
        "OtherButton": ("other", "otro('/api/x', {method: 'POST'})"),
    }
    for name, (handler, call) in components.items():
        (src / f"{name}.tsx").write_text(
            f"export function {name}() {{\n  const {handler} = () => {{ {call}; }};\n"
            f"  return <button onClick={{{handler}}}>Ir</button>;\n}}\n",
            encoding="utf-8",
        )
    return root


def test_fetch_and_configured_wrappers_produce_invokes_with_their_method(tmp_path: Path) -> None:
    root = _project_with_synthetic_tsx(tmp_path)
    report = extract_frontend(root, http_wrappers={"request": None, "removeJson": "DELETE"})
    invokes = {(d.payload["source_id"], d.payload["target_id"]) for d in documents(root).values()
               if d.model_name == "RelationDoc" and d.payload["relation_type"] == "invokes"}
    actions = {k: d.payload["title"] for k, d in documents(root).items() if d.model_name == "InterfaceActionDoc"}
    by_action = {actions[source]: target for source, target in invokes}
    assert by_action == {
        "save": "st/ApiOperationDoc/api-guardar-x",
        "load": "st/ApiOperationDoc/api-listar-items",
        "remove": "st/ApiOperationDoc/api-borrar-item",
    }
    # `fetch` sin segundo argumento y el envoltorio no declarado quedan como hueco declarado, sin inventar.
    assert any("fetch" in n and "hueco declarado" in n for n in report.not_derived), report.not_derived
    assert not {"bare", "other"} & set(by_action)
