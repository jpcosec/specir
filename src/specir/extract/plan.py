"""What the rules of specIR plan to write: nodes and edges, each with the rule that made it and
the facts it stands on (the facts are anchored when the plan is written, `write.py`)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

from sldb.api import doc_node_id

#: Where a planned document lands in the store's project, relative to its root.
DOCUMENT_DIR = "specir/extracted"
ANCHOR_DIR = "specir/anchors"

#: Name prefix by model: document names are unique in a store whatever their model.
PREFIXES = {
    "ApiOperationDoc": "api", "ApiFieldDoc": "field", "HandlerDoc": "handler", "DomainOperationDoc": "op", "PolicyDoc": "policy",
    "StateDoc": "state", "InterfaceScreenDoc": "screen", "InterfaceControlDoc": "control", "InterfaceActionDoc": "action", "DomainEntityDoc": "entity", "EntityAttributeDoc": "attribute", "TableDoc": "table", "RelationDoc": "edge", "PieceDoc": "piece",
}

#: What the extractor writes of each element (M2a, m2-lo-esencial.md): the rest is read from the code by the
#: anchor. `title` is the rdfs:label, rewritten on every pass. Provenance (`PROVENANCE`) is written for all.
PROVENANCE = ("origen", "verificacion", "verificado_por", "evidencia")
_TITLE = ("title", "description", "desconocidos")  # description names the facts as `path:line symbol [anchor]`: it is the
# node's only link to its anchors (impact and the anchor checks read it) until M2b gives the node its own anchor field;
# desconocidos stays until M1d turns it into Unknown nodes
ESENCIAL: dict[str, tuple[str, ...]] = {
    "ApiOperationDoc": (*_TITLE, "method", "route"),  # method/route join the frontend call to its handler without opening the code
    "InterfaceControlDoc": (*_TITLE, "test_id", "accessible_name", "role"),  # the Playwright locator; role is read by control_check
    "HandlerDoc": (*_TITLE, "symbol"),  # symbol is the only code pointer a node has until M2b's anchor
    "DomainOperationDoc": (*_TITLE, "symbol"),
    "ApiFieldDoc": _TITLE,
    "InterfaceActionDoc": _TITLE,
    "PolicyDoc": _TITLE,
    "PieceDoc": _TITLE,
    "InterfaceScreenDoc": _TITLE,
    "DomainEntityDoc": (*_TITLE, "symbol"),
    "EntityAttributeDoc": (*_TITLE, "entity"),  # entity: sldb requires it
    "TableDoc": _TITLE,
    "StateDoc": (*_TITLE, "entity"),  # entity: sldb requires it
}
#: RelationDoc keeps its own shape; only `attributes.sitios` is dropped.
RELATION_ATTRIBUTES_DROPPED = ("sitios",)


def slug(text: str) -> str:
    """Lowercase letters and digits separated by single hyphens."""
    out, last = [], "-"
    for char in text.lower():
        keep = char if char.isascii() and char.isalnum() else "-"
        if keep != "-" or last != "-":
            out.append(keep)
        last = keep
    return "".join(out).strip("-")


@dataclass
class Planned:
    """One node or edge to write: `model` and `name` make its export id; `fields` are the model's
    own fields (nodes) or the RelationDoc's (edges); `facts` are the facts the rule read."""

    model: str
    name: str
    fields: dict[str, Any]
    origen: str
    rule: str
    facts: list[dict[str, Any]] = field(default_factory=list)
    #: Extra keys of an edge's `attributes`, next to its provenance and anchors.
    attributes: dict[str, Any] = field(default_factory=dict)

    @property
    def export_id(self) -> str:
        return doc_node_id(f"{self.model}:{self.name}")

    @property
    def path(self) -> str:
        return f"{DOCUMENT_DIR}/{self.name}.md"

    def payload(self) -> dict[str, Any]:
        """The document's payload: the provenance decided in IR05 (never inferido; `declarado` only for
        the facts-less ApiOperationDoc that `extract_routes` writes from a declared route table; always
        sin_verificar, evidencia empty) plus the model's own fields."""
        assert self.origen != "declarado" or (self.model == "ApiOperationDoc" and not self.facts), "declarado is only for facts-less ApiOperationDoc of extract_routes"
        assert self.origen != "inferido", "inferido is never written by the extractor"
        if self.model == "RelationDoc":
            attributes = {"origen": self.origen, "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", "anchors": anchor_refs(self.facts), **self.attributes}
            attributes = {k: v for k, v in attributes.items() if k not in RELATION_ATTRIBUTES_DROPPED}
            return {**self.fields, "attributes": attributes}
        kept = ESENCIAL[self.model]
        return {"origen": self.origen, "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", **{k: v for k, v in self.fields.items() if k in kept}}


def node_name(model: str, text: str) -> str:
    return f"{PREFIXES[model]}-{slug(text)}"


#: A name longer than this is shortened (`bounded_name`): room for the `.yaml` suffix inside 255 bytes.
MAX_NAME_BYTES = 200


def bounded_name(name: str, limit: int = MAX_NAME_BYTES) -> str:
    """`name` itself when it fits `limit` UTF-8 bytes; else a readable prefix (cut at a valid UTF-8
    boundary) + `-` + the first 12 hex of the sha256 of the full name, `limit` bytes at most."""
    raw = name.encode()
    if len(raw) <= limit:
        return name
    suffix = "-" + hashlib.sha256(raw).hexdigest()[:12]
    head = raw[: limit - len(suffix)].decode(errors="ignore")
    return head + suffix


def edge_name(source: Planned, relation: str, target: Planned) -> str:
    return bounded_name(f"{PREFIXES['RelationDoc']}-{slug(source.name)}--{relation}--{slug(target.name)}")


def where(fact: dict[str, Any]) -> str:
    """`path:line symbol [anchor]` of a fact, as the descriptions name it: the anchor is the name of
    the CodeAnchorDoc that holds the fact's fingerprints and source_hash."""
    return f"{fact['path']}:{fact['span']['start_line']} {symbol_of(fact)} [{anchor_name(ref_of(fact))}]"


def anchor_name(ref: str) -> str:
    return "anchor-" + hashlib.sha256(ref.encode()).hexdigest()[:16]


def symbol_of(fact: dict[str, Any]) -> str:
    return fact["qualified_name"]


def ref_of(fact: dict[str, Any]) -> str:
    """The `code:<path>::<name>` reference of a fact (code-anchoring.md §1): its id without the
    module's, which keeps the `~n` suffix of a repeated name."""
    module = fact["attrs"]["module"]
    name = "" if fact["id"] == module else fact["id"].removeprefix(module + ".")
    return f"code:{fact['path']}::{name}"


def anchor_refs(facts: list[dict[str, Any]]) -> list[str]:
    return sorted({ref_of(f) for f in facts})


def sentence(rule: str, facts: list[dict[str, Any]], derived: bool) -> str:
    """One sentence that names the rule and the facts it stands on (preflight-5, point 3)."""
    named = "; ".join(dict.fromkeys(where(f) for f in facts))
    how = "Derivado" if derived else "Observado"
    return f"{how} por la regla {rule} sobre los facts de código {named}."
