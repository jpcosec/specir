"""E2E coverage of the controls dictionary (plan node T9).

`build_coverage(store, tests)` reuses `specir.ux.dictionary.build_dictionary` and crosses
each control with the locators the Playwright (Python) e2e tests under `tests` use:
`get_by_test_id('x')`, `get_by_role('button', name='y')` and
`locator('[data-testid=x]')`. Those locators are never read from the test code here: they
come from the facts of `sldb.api.code.code_facts` (the call arguments of every function
fact), read through `specir.extract.facts` like the rest of the extractor. A control is
covered when its `test_id` appears as one of the first or third forms, or when its
`role` + `accessible_name` appear together in the second; a role alone or a non-literal
argument covers nothing. The answer adds, per view and in total, `covered`, `total` and
`percentage`, plus each control's `covered` flag and `covered_by` evidence
(`<path>:<line> <locator>`, sorted). Nothing is written.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.api.code import code_facts

from specir.extract.facts import Facts, literal
from specir.ux.dictionary import build_dictionary


def _percentage(covered: int, total: int) -> float:
    return round(100.0 * covered / total, 1) if total else 0.0


def _test_id_from_selector(selector: str) -> str | None:
    """The `data-testid` value of a selector (`[data-testid=x]`, quoted or inside a longer
    selector), else None. Parses the fact's string value, never test source code."""
    _, marker, rest = selector.partition("[data-testid=")
    if not marker:
        return None
    value = rest.partition("]")[0].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return value or None


def _literal_arg(call: dict[str, Any], *indexes: int) -> str | None:
    args = call.get("args") or []
    return next((literal(args[i]) for i in indexes if i < len(args) and literal(args[i])), None)


def _call_locators(call: dict[str, Any]) -> list[tuple[str, str]]:
    """`[(kind, key)]` a single fact call denotes: (`test_id`, x) or (`role`, (role, name))."""
    method = call["name"].rsplit(".", 1)[-1].split("(", 1)[0]
    if method == "get_by_test_id":
        found = _literal_arg(call, 0)
        return [("test_id", found)] if found else []
    if method == "locator":
        selector = _literal_arg(call, 0)
        found = _test_id_from_selector(selector) if selector else None
        return [("test_id", found)] if found else []
    if method == "get_by_role":
        return _role_locator(call)
    return []


def _role_locator(call: dict[str, Any]) -> list[tuple[str, Any]]:
    role = _literal_arg(call, 0)
    name = literal((call.get("kwargs") or {}).get("name")) or _literal_arg(call, 1)
    return [("role", (role, name))] if role and name else []


def _evidence(path: str, line: Any, locator: str) -> str:
    return f"{path}:{line} {locator}"


def _test_locators(tests: str | Path) -> tuple[dict[str, list[str]], dict[tuple[str, str], list[str]], list[str]]:
    """The locators used by the e2e tests under `tests`, from `code_facts` call arguments.

    Returns `(by_test_id, by_role, skipped)` with evidences sorted; `skipped` lists the
    `.py` files no grammar could read, so a dropped test file never passes silently."""
    root = Path(tests)
    paths = [root.name] if root.is_file() else None
    if root.is_file():
        root = root.parent
    result = code_facts(root, paths)
    by_test_id: dict[str, list[str]] = {}
    by_role: dict[tuple[str, str], list[str]] = {}
    for fact in Facts(result["facts"]).all:
        _fact_locators(fact, by_test_id, by_role)
    skipped = sorted(p for p in result.get("skipped", []) if p.endswith(".py"))
    return (
        {k: sorted(set(v)) for k, v in by_test_id.items()},
        {k: sorted(set(v)) for k, v in by_role.items()},
        skipped,
    )


def _fact_locators(
    fact: dict[str, Any],
    by_test_id: dict[str, list[str]],
    by_role: dict[tuple[str, str], list[str]],
) -> None:
    for call in fact["attrs"].get("calls") or []:
        _call_evidence(fact["path"], call, by_test_id, by_role)


def _call_evidence(
    path: str,
    call: dict[str, Any],
    by_test_id: dict[str, list[str]],
    by_role: dict[tuple[str, str], list[str]],
) -> None:
    for kind, key in _call_locators(call):
        if kind == "test_id":
            by_test_id.setdefault(key, []).append(_evidence(path, call.get("line"), f"get_by_test_id({key!r})" if _is_test_id_call(call) else f"locator('[data-testid={key}]')"))
        else:
            role, name = key
            by_role.setdefault(key, []).append(_evidence(path, call.get("line"), f"get_by_role({role!r}, name={name!r})"))


def _is_test_id_call(call: dict[str, Any]) -> bool:
    return call["name"].rsplit(".", 1)[-1].split("(", 1)[0] == "get_by_test_id"


def _mark_control(control: dict[str, Any], by_test_id: dict[str, list[str]], by_role: dict[tuple[str, str], list[str]]) -> dict[str, Any]:
    locator = control["locator"]
    evidence = list(by_test_id.get(locator["test_id"], [])) if locator["test_id"] else []
    if locator["role"] and locator["accessible_name"]:
        evidence += by_role.get((locator["role"], locator["accessible_name"]), [])
    return {**control, "covered": bool(evidence), "covered_by": sorted(set(evidence))}


def build_coverage(store: str | Path, tests: str | Path) -> dict[str, Any]:
    """The dictionary of `store` with each control marked covered when an e2e test under
    `tests` uses its locator, and `covered`/`total`/`percentage` per view and overall.

    `{views: [{..., controls: [{...dictionary control, covered, covered_by}], covered,
    total, percentage}], covered, total, percentage, skipped}` ordered as the dictionary;
    `skipped` names the `.py` test files `code_facts` could not read."""
    by_test_id, by_role, skipped = _test_locators(tests)
    views = []
    for view in build_dictionary(store)["views"]:
        controls = [_mark_control(c, by_test_id, by_role) for c in view["controls"]]
        covered = sum(1 for c in controls if c["covered"])
        views.append({**view, "controls": controls, "covered": covered, "total": len(controls), "percentage": _percentage(covered, len(controls))})
    total = sum(v["total"] for v in views)
    covered = sum(v["covered"] for v in views)
    return {"views": views, "covered": covered, "total": total, "percentage": _percentage(covered, total), "skipped": skipped}


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _md_heading(view: dict[str, Any]) -> str:
    heading = view["title"] or view["id"] or "(sin vista)"
    base = heading if view["id"] is None else f"{_cell(heading)} — `{_cell(view['route'])}`" if view["route"] else _cell(heading)
    return f"## {base} ({view['percentage']:.1f}%)"


def _md_row(control: dict[str, Any]) -> str:
    mark = "sí" if control["covered"] else "no"
    evidence = "; ".join(control["covered_by"]) or "—"
    return (
        f"| `{control['id']}` ({_cell(control['title'])}) | {_cell(control['locator']['description'])} "
        f"| {mark} | {_cell(evidence)} |"
    )


def _render_md(data: dict[str, Any]) -> str:
    lines = [
        "# Cobertura e2e de controles por vista",
        "",
        f"Cobertura total: {data['covered']}/{data['total']} ({data['percentage']:.1f}%)",
        "",
    ]
    for view in data["views"]:
        lines += [_md_heading(view), "", "| Control | Localizador | Cubierto | Evidencia |", "| --- | --- | --- | --- |"]
        lines += [_md_row(control) for control in view["controls"]]
        lines.append("")
    if data["skipped"]:
        lines += ["Archivos de prueba saltados: " + ", ".join(data["skipped"]), ""]
    return "\n".join(lines)


def render_coverage(data: dict[str, Any], format: str = "md") -> str:
    """`data` (from `build_coverage`) as markdown (`md`, the default) or JSON (`json`)."""
    if format == "json":
        return json.dumps(data, indent=2, ensure_ascii=False)
    if format == "md":
        return _render_md(data)
    raise ValueError(f"unknown format {format!r}: use 'md' or 'json'")
