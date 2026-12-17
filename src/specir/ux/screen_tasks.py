"""One task per screen of a product's interface, as payloads `deskops add task --from-yaml` takes.

Each screen task carries only the validation templates the caller gives (`{key}` is the screen's
key, `{name}` its document name) and nothing inherited; a final task, which depends on them all,
carries the heavy checks. A screen with more than `max_views` views is split by its first-level
views. specIR writes the payloads; deskops creates the tasks."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from specir.ux.graph import Graph
from specir.ux.matrix import matrix_of


def _commands(templates: list[str], graph: Graph, screen: str) -> list[str]:
    return [t.replace("{key}", graph.key(screen)).replace("{name}", graph.name(screen)) for t in templates]


def _parts(graph: Graph, screen: str, max_views: int) -> list[tuple[str, list[str]]]:
    """(suffix, containers) of each task of a screen."""
    everything = graph.subtree(screen)
    if len(everything) - 1 <= max_views or len(graph.views(screen)) < 2:
        return [("", everything)]
    parts = [(f" · {graph.key(view)}", graph.subtree(view)) for view in graph.views(screen)]
    parts[0] = (parts[0][0], [screen, *parts[0][1]])
    return parts


def _line(row: dict[str, Any]) -> str:
    target = row["operacion"] or "(no operation)"
    return f"{row['hoja']}: {target}, level {row['nivel'] or '-'}, {row['estado_destino']}"


def _payload(graph: Graph, screen: str, suffix: str, containers: list[str], rows: list[dict[str, Any]], validation: list[str]) -> dict[str, Any]:
    addresses = [graph.address(c) for c in containers]
    mine = [r for r in rows if r["celda"] in addresses]
    document = graph.payload(screen)
    missing = [r["hoja"] for r in mine if r["estado_destino"] != "existe"]
    return {
        "title": f"screen {graph.key(screen)}{suffix}",
        "why": document.get("question") or document.get("description") or document["title"],
        "goal": f"The screen {graph.key(screen)} ({document['title']}) shows its views with each action in its control.",
        "scope": "\n".join([f"Views: {', '.join(addresses)}", f"Documents: {', '.join(containers)}", "Actions:",
                            *[f"- {_line(r)}" for r in mine],
                            "Out: the checks of the final task of the screens."]),
        "done_when": "The views are mounted, each action sits in its control with its level"
                     + (f", and these are disabled with their reason: {', '.join(missing)}." if missing else "."),
        "task_type": "task.code",
        "validation": _commands(validation, graph, screen),
    }


def build_screen_tasks(store: str | Path, validation: list[str], final_validation: list[str], max_views: int = 8,
                       slug: str = "screens", pythonpath: str | None = None) -> list[dict[str, Any]]:
    """The screen task payloads and, last, the final one (`depends_on` holds their ids as deskops
    derives them from the titles). A screen task cannot carry a command of the final task."""
    if not validation or not final_validation:
        raise ValueError("a screen task needs a validation command and the final task needs its own")
    graph = Graph.load(store, pythonpath)
    rows = matrix_of(graph)["filas"]
    tasks = []
    for screen in graph.screens():
        for suffix, containers in _parts(graph, screen, max_views):
            tasks.append(_payload(graph, screen, suffix, containers, rows, validation))
    heavy = sorted({c for t in tasks for c in t["validation"]} & set(final_validation))
    if heavy:
        raise ValueError(f"a screen task cannot validate with a command of the final task: {', '.join(heavy)}")
    tasks.append({
        "title": f"{slug} final checks",
        "why": "The checks that need every screen run once.",
        "goal": "Every screen passes the checks of the whole interface.",
        "scope": "The integrated interface; no new screens.",
        "done_when": "The final commands pass on the integrated result.",
        "task_type": "task.code",
        "validation": list(final_validation),
        "depends_on": [task_id(t["title"]) for t in tasks],
    })
    return tasks


_SLUG_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")


def task_id(title: str) -> str:
    """The id deskops gives a task of this title."""
    from unicodedata import combining, normalize

    folded = "".join(c for c in normalize("NFKD", title) if not combining(c)).lower()
    kept = "".join(c if c in _SLUG_CHARS else " " for c in folded)
    return "task-" + "-".join(kept.split())
