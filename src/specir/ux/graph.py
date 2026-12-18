"""The interface documents of a store and their relations, read once with `sldb.api` for the
interface projections (`matrix`, `lab`, `screen_tasks`, `contract`). Nothing is written."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api import AddressError, normalize_address
import sldb.api as api

from specir.install import package_pythonpath


def canonical(text: str) -> str:
    """A relation end written in any spelling as the `Model:name` sldb validates in refs; what is no document address stays as written."""
    try:
        address = normalize_address(text)
    except AddressError:
        return text
    return f"{address.model}:{address.document}" if address.kind == "document" else text


class Graph:
    """Documents by export id and the edges between them."""

    def __init__(self, documents: list[Any]) -> None:
        self.docs = {f"{d.model_name}:{d.name}": d for d in documents}
        self._out: dict[tuple[str, str], set[str]] = {}
        self._into: dict[tuple[str, str], set[str]] = {}
        for document in documents:
            if document.model_name != "RelationDoc":
                continue
            edge = document.payload
            source, target = canonical(edge["source_id"]), canonical(edge["target_id"])
            self._out.setdefault((source, edge["relation_type"]), set()).add(target)
            self._into.setdefault((target, edge["relation_type"]), set()).add(source)

    @classmethod
    def load(cls, store: str | Path, pythonpath: str | None = None) -> "Graph":
        return cls(api.load_runtime_documents(Path(store), pythonpath or package_pythonpath()))

    def payload(self, export_id: str | None) -> dict[str, Any]:
        document = self.docs.get(canonical(export_id or ""))
        return document.payload if document else {}

    def of(self, *models: str) -> list[str]:
        return sorted(e for e, d in self.docs.items() if d.model_name in models)

    def out(self, source: str, relation: str) -> list[str]:
        """The existing documents `source` points at with `relation`."""
        return sorted(t for t in self._out.get((canonical(source), relation), ()) if t in self.docs)

    def into(self, target: str, relation: str, *models: str) -> list[str]:
        """The existing documents (of `models`, when given) pointing at `target` with `relation`."""
        found = (s for s in self._into.get((canonical(target), relation), ()) if s in self.docs)
        return sorted(s for s in found if not models or self.docs[s].model_name in models)

    def first(self, source: str, relation: str) -> str | None:
        found = self.out(source, relation)
        return found[0] if found else None

    def name(self, export_id: str) -> str:
        return normalize_address(export_id).document

    def key(self, export_id: str) -> str:
        """The stable id of a document in its product: its `key`, else its name."""
        return self.payload(export_id).get("key") or self.name(export_id)

    # -- the view tree ---------------------------------------------------------------

    def screens(self) -> list[str]:
        """Screens (the shell among them), without the views nested in them."""
        return self.of("InterfaceScreenDoc")

    def views(self, container: str) -> list[str]:
        """The views directly inside `container`, in their declared order."""
        found = self.into(container, "belongs_to", "InterfaceViewDoc")
        return sorted(found, key=lambda v: (self.payload(v).get("order") or 0, self.key(v), v))

    def subtree(self, container: str) -> list[str]:
        """`container` and every view under it, depth first."""
        found = [container]
        for view in self.views(container):
            found += self.subtree(view)
        return found

    def path(self, container: str) -> tuple[str | None, list[str]]:
        """(screen, keys of the views from it down to `container`); (None, ...) when detached."""
        keys: list[str] = []
        seen: set[str] = set()
        current: str | None = container
        while current and current not in seen and self.docs[current].model_name == "InterfaceViewDoc":
            seen.add(current)
            keys.insert(0, self.key(current))
            current = self.first(current, "belongs_to")
        is_screen = bool(current) and self.docs[current].model_name == "InterfaceScreenDoc"
        return (current if is_screen else None), keys

    def address(self, container: str) -> str:
        """`<screen key>/<view key>/...`, the cell of the action matrix."""
        screen, keys = self.path(container)
        return "/".join([self.key(screen) if screen else "(detached)", *keys])

    def actions(self) -> list[str]:
        """The actions that are things a person does: the events of a state are transitions."""
        return [a for a in self.of("InterfaceActionDoc") if not self.into(a, "triggers", "InterfaceStateDoc")]

    def owner_view(self, action: str) -> str | None:
        """The view or screen an action belongs to, else the one of a control that triggers it."""
        owner = self.first(action, "belongs_to")
        if owner:
            return owner
        controls = self.into(action, "triggers", "InterfaceControlDoc")
        return next((self.first(c, "belongs_to") for c in controls if self.first(c, "belongs_to")), None)

    def operations(self, view: str) -> list[str]:
        """Every operation a view uses: its own reads, its instances' and its actions'."""
        sources = [view, *self.into(view, "belongs_to", "InterfaceInstanceDoc"), *[a for a in self.actions() if self.owner_view(a) == view]]
        return sorted({op for source in sources for op in self.out(source, "invokes")})
