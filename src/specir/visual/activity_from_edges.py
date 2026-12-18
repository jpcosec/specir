"""An `activity` spec generated from graph edges: one step per node, one branch per edge.

Stolen and generalized from deskops (`deskops/operations/flujo.py`, `_spec` and `_label`,
2026-12-16), which drew the desk lifecycle this way. The result is a plain dict that
`render_to_file` accepts as is; the BPMN ids of its steps are documented in `docs/modelo/procesos.md`.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any

from sldb.api import AddressError, normalize_address

#: A branch label carries the edge condition only when it is short enough to read in a diagram.
_MAX_CONDITION = 40


def _name(ref: str) -> str:
    """The step name of a node id: the document of its sldb address (`st/Model/name` or the
    old `Model:name`), as deskops' `name_of` does; otherwise what follows the last `/`."""
    try:
        return str(normalize_address(str(ref)).document)
    except AddressError:
        return str(ref).rsplit("/", 1)[-1]


def _label(edge: Mapping[str, Any]) -> str:
    """`relation_type [condition]`, plus ` (manual)` for a manual edge."""
    condition = str(edge.get("condition") or "")
    label = str(edge["relation_type"])
    if condition and len(condition) <= _MAX_CONDITION:
        label += f" [{condition}]"
    if (edge.get("attributes") or {}).get("manual"):
        label += " (manual)"
    return label


def _free_key(branches: dict[str, str], label: str) -> str:
    """`label`, or `label (2)`, `label (3)`... when the step already has that branch."""
    key, n = label, 2
    while key in branches:
        key, n = f"{label} ({n})", n + 1
    return key


def activity_from_edges(
    edges: Iterable[Mapping[str, Any]],
    *,
    spec_id: str,
    title: str,
    step_label: Callable[[str], str] | None = None,
    terminal_step: Callable[[Mapping[str, Any]], tuple[str, str]] | None = None,
    partition: str | None = None,
    end: str = "fin",
    start: str | None = None,
) -> dict[str, Any]:
    """The `activity` spec of `edges` (dicts with `source_id`, `target_id`, `relation_type` and
    optionally `condition` and `attributes`).

    One step per node, named by `_name` of its id and labeled `step_label(name)` (the name
    itself by default). One branch per non-terminal edge, `"relation_type [condition]"` -> target
    step. A terminal edge (`attributes.terminal`) is a branch to the final step that
    `terminal_step(edge)` returns as `(id, label)`, by default `("fin-" + relation_type,
    relation_type)`; each final step goes `next: end`. `start` is the given step (a node id or
    its name; ValueError when it is no step), else the first step that no edge reaches (the
    first step when all are reached, as in a cyclic graph).

    Raises ValueError when two different node ids give the same step name."""
    edges = list(edges)
    terminal_step = terminal_step or (lambda e: ("fin-" + str(e["relation_type"]), str(e["relation_type"])))
    origin: dict[str, str] = {}
    steps: dict[str, dict[str, Any]] = {}
    for edge in edges:
        for ref in (edge["source_id"], edge["target_id"]):
            name = _name(ref)
            if origin.setdefault(name, ref) != ref:
                raise ValueError(f"Two nodes give the step name {name!r}: {origin[name]!r} and {ref!r}")
            if name not in steps:
                step: dict[str, Any] = {"label": step_label(name) if step_label else name}
                if partition:
                    step["partition"] = partition
                step["branches"] = {}
                steps[name] = step
    reached: set[str] = set()
    finals: dict[str, dict[str, Any]] = {}
    for edge in edges:
        branches = steps[_name(edge["source_id"])]["branches"]
        if (edge.get("attributes") or {}).get("terminal"):
            final_id, final_label = terminal_step(edge)
            final: dict[str, Any] = {"label": final_label, "next": end}
            if partition:
                final["partition"] = partition
            finals.setdefault(final_id, final)
            branches[_free_key(branches, _label(edge))] = final_id
        else:
            target = _name(edge["target_id"])
            reached.add(target)
            branches[_free_key(branches, _label(edge))] = target
    for step in steps.values():
        if not step["branches"]:
            del step["branches"]
    if start is not None:
        start = _name(start)
        if start not in steps:
            raise ValueError(f"start {start!r} is no step of the edges")
    else:
        start = next((name for name in steps if name not in reached), next(iter(steps), ""))
    steps.update(finals)
    return {
        "id": spec_id, "title": title, "type": "activity", "version": "0.1",
        "data": {"start": start, "end": end, "steps": steps},
    }
