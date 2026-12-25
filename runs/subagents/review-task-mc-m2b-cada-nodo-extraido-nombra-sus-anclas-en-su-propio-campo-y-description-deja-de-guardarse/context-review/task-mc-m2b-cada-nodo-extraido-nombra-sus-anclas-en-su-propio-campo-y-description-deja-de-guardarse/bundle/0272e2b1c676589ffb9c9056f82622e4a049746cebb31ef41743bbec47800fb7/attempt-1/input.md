FILE:desk/tasks/task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse.md
---
sldb:
  by: agent
  at: '2026-12-18T09:31:47Z'
  authority: generated
  via: save_document_payload
id: task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- 8d433b65
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
depends_on: []
pills: []
files:
- src/specir/models/domain.py
- src/specir/extract/plan.py
- src/specir/extract/write.py
- src/specir/impact.py
- tests/extract/test_essential_fields.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2b cada nodo extraido nombra sus anclas en su propio campo y description deja de guardarse

## Rationale

_Explain why this task exists or the business driver behind it._

M2a (specIR 8d433b65) dejó de guardar el detalle de lo extraído, salvo description. description se quedó porque es el único vínculo del nodo con su ancla: el extractor escribe ahí `path:line símbolo [anchor-…]`, y specir impact (impact.py:_anchor_names_of y nodes_for_files), write.py:_flag_moved_legacy y las pruebas de anclas lo leen de ese texto. Leer un vínculo dentro de una prosa es frágil, y la tabla de m2-lo-esencial.md dice que el ancla reemplaza a eso.

## Goal

_Describe the concrete result this task must produce._

SpecIRNodeDoc tiene un campo anchors (lista de nombres de CodeAnchorDoc), y el extractor lo llena con las anclas de los hechos que el nodo representa. impact, _flag_moved_legacy y las pruebas leen las anclas de ese campo. description deja de escribirse en lo extraído, y specir impact da los mismos nodos que antes sobre el blog.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/models/domain.py (el campo), src/specir/extract/plan.py (llenarlo y quitar description de ESENCIAL), src/specir/extract/write.py, src/specir/impact.py y sus pruebas en tests/extract y tests/test_impact_reaches_work_documents.py. Fuera: los readers de kimun-plugin-specir, sacar lo extraído de git (M2c) y los nodos declarados por personas, cuya description sigue siendo suya.

## Implementation Path

_Outline the expected implementation route or affected surface._


1. models/domain.py: agregar a SpecIRNodeDoc el campo anchors: list[str] = Field(default_factory=list, description=...). Cada elemento es el nombre de un CodeAnchorDoc. Va vacío en un nodo declarado.
2. extract/plan.py: Planned guarda en anchors las anclas de sus hechos, con anchor_refs(facts) y anchor_name, las mismas que hoy se escriben entre corchetes en description. anchors entra en ESENCIAL para todas las clases, y description sale de ESENCIAL (el comentario de M2a que la retenía se borra). symbol se queda.
3. impact.py: _anchor_names_of lee payload["anchors"]. Mientras convivan stores viejos, si anchors está vacío vuelve a leer description; un comentario dice que ese respaldo se va con M2c. nodes_for_files hace lo mismo con su búsqueda por path:line.
4. write.py:_flag_moved_legacy: igual, primero anchors y después description como respaldo.
5. Pruebas: test_every_node_and_edge_names_anchors_with_file_line_and_source_hash (blog) y su par de test_frontend_extraction.py leen los nodos por anchors y las relaciones por notes, como antes. Las expectativas que M2a devolvió sobre description (test_blog_extraction, test_fastapi_extraction, test_extract_python_cli) pasan a comprobar el ancla en anchors. test_essential_fields.py vuelve a poner description entre los campos quitados y comprueba que todo nodo extraído trae anchors no vacío.
6. tests/test_impact_reaches_work_documents.py pasa sin cambiar sus nodos esperados. Si alguna expectativa dependía de description, detenerse y reportarlo.
Aclaraciones:
- test_impact_reaches_work_documents.py solo se ejecuta y no se edita. Su resultado actual en main es la línea base.
- Cada elemento de anchors es el nombre completo del CodeAnchorDoc, sin corchetes (anchor-<16 hex>), igual que lo que hoy va entre corchetes.
- Clases: todas las de ESENCIAL, que son solo las extraídas. Los nodos declarados no pasan por Planned.
- Un nodo extraído sin hechos anclados (como el ApiOperationDoc de una tabla de rutas declarada) queda con anchors vacío. test_essential_fields lo exime solo si su Planned no tiene hechos.
- Las relaciones no cambian: sus anclas siguen en attributes.anchors y en notes, como hoy.
- Respaldo: por nodo, si anchors está vacío se lee description. Un nodo legítimamente sin anclas tampoco tiene anclas en su description, así que el respaldo no encuentra nada y es correcto. Se retira en M2c, cuando lo extraído se regenere entero.
- La suite completa se corre una vez al final; no debe tener fallos que main no tenga.
- __template__: si las clases declaran __template__ con los campos, se agrega anchors con el marcador de campo opcional que ya usa description.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_extract_python_cli.py tests/test_dependency_invariants.py tests/test_impact_reaches_work_documents.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación con test_essential_fields.py comprobando que ningún nodo extraído trae description y que todos traen anchors. La suite completa de specIR no tiene fallos nuevos respecto de main.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:src/specir/models/domain.py
"""The cross-layer domain types of specIR: one SLDB model per kind of element a software system is
described with, from the interface control down to the table.

They are `StructuredNLDoc` subclasses, code of specIR registered in a store by SLDB's model
registry (`sldb.api.add_model`, `specir.install`), as deskops registers its own. What connects
them is data of the store, not code: the relation types (`RelationTypeDoc`) and the cross-layer
invariants (`RuleDoc`) that `specir.install` seeds from `specir/data/`.

Every node carries the provenance decided in IR05 (docs/decisiones/procedencia-y-divergencia.md):
two axes in its own fields, `origen` and `verificacion` (with `verificado_por` and `evidencia`),
and what is not known is `null` and named in `desconocidos` with its reason. The `authority` of
the `sldb` block follows the decided table and is SLDB's: these models declare `authored`, the
authority of `declarado` and `inferido`, the two origins an MCP writer can claim (an extractor
writing `observado` or `derivado` sets its own; IR08 and later).

No visual vocabulary of SLDB (`sldb.models.notation_models`: views, notations, glyphs) is
redefined here: a view of these documents is an SLDB `ViewDoc`.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from sldb.api import StructuredNLDoc

Origen = Literal["observado", "derivado", "inferido", "declarado"]
Verificacion = Literal["sin_verificar", "verificado", "refutado"]

#: Who may verify (IR05 D2-E): a human outside the MCP or a deterministic check.
VERIFIERS = ("human:", "check:")

#: The provenance fields every node and every edge (in `RelationDoc.attributes`) carries.
PROVENANCE_FIELDS = ("origen", "verificacion", "verificado_por", "evidencia", "desconocidos")


def check_provenance(values: dict[str, Any], known: set[str] | None = None) -> None:
    """The decided taxonomy on one node or edge: `verificado` names who verified it and with
    what; each name in `desconocidos` is a field that is `null` (when `known` lists the fields)."""
    if values.get("verificacion") == "verificado":
        by = values.get("verificado_por") or ""
        if not by.startswith(VERIFIERS):
            raise ValueError(f"verificado needs verificado_por human:<id> or check:<id>, not {by!r}")
        if not values.get("evidencia"):
            raise ValueError("verificado needs its evidencia")
    for name in values.get("desconocidos") or {}:
        if known is not None and name not in known:
            raise ValueError(f"desconocidos names {name!r}, which is not a field of this document")
        if known is not None and values.get(name) not in (None, "", []):
            raise ValueError(f"desconocidos names {name!r}, but it has a value; an unknown field is null")


def _template(fields: list[tuple[str, str]]) -> str:
    """Front matter with the provenance and the type's own fields, the title and the description.
    A field that may be unknown uses SLDB's `optrev`: `null` leaves no line, and reads back `null`."""
    own = "\n".join(f"{name}: ⸢{marker}•{name}⸥" for name, marker in fields)
    return f"""---
origen: ⸢rev•origen⸥
verificacion: ⸢rev•verificacion⸥
verificado_por: ⸢rev•verificado_por⸥
evidencia: ⸢rev•evidencia⸥
desconocidos: ⸢rev,dict•desconocidos⸥
{own}
---
# ⸢rev•title⸥

## Description

⸢rev,markdown•description⸥
""".strip()


class SpecIRNodeDoc(StructuredNLDoc):
    """A node of a software system's model in specIR, with its provenance. A base: it is not
    registered in a store; its subclasses are."""

    __authority__ = "authored"
    __semantics__ = {"type": ["specir", "node"], "layer": ["system"]}

    title: str = Field(description="The element's name, shown as the H1 heading.")
    origen: Origen = Field(description="How the claim was obtained (IR05 D1-B): observado, derivado, inferido or declarado.")
    verificacion: Verificacion = Field(default="sin_verificar", description="Whether someone confirmed it (IR05 D1-B): sin_verificar, verificado or refutado.")
    verificado_por: str = Field(default="", description="Who verified or refuted it: human:<id> or check:<id>; empty while sin_verificar.")
    evidencia: str = Field(default="", description="What the verification rests on (a test, an anchored observation); empty while sin_verificar.")
    desconocidos: dict[str, str] = Field(default_factory=dict, description="Fields whose value is not known (null), each with the reason (IR05 D2-B).")
    description: str = Field(default="", description="Markdown section describing the element.")

    @model_validator(mode="after")
    def _provenance(self) -> "SpecIRNodeDoc":
        check_provenance(self.model_dump(), set(type(self).model_fields))
        return self


class InterfaceControlDoc(SpecIRNodeDoc):
    """A control of a user interface the user acts on: a button, a menu entry, a form."""

    __semantics__ = {"type": ["specir", "node", "interface_control"], "layer": ["interface"]}
    __template__ = _template([("kind", "optrev"), ("component", "optrev"), ("test_id", "optrev"), ("accessible_name", "optrev"), ("role", "optrev")])

    kind: str | None = Field(default=None, description="What kind of control it is: button, menu_item, form, link.")
    component: str | None = Field(default=None, description="The interface component that renders it (e.g. a React component name).")
    test_id: str | None = Field(default=None, description="How to find it on the page first: its static data-testid attribute, when the code declares one.")
    accessible_name: str | None = Field(default=None, description="Its accessible name as declared staticly (aria-label, or title when there is no aria-label).")
    role: str | None = Field(default=None, description="Its role for get_by_role: the explicit role attribute, or the implicit role of a native HTML element.")


class InterfaceScreenDoc(SpecIRNodeDoc):
    """A screen of a user interface (an IFML view container): what a control belongs to and
    what an action navigates to. `route` is its path when the source declares one."""

    __semantics__ = {"type": ["specir", "node", "interface_screen"], "layer": ["interface"]}
    __template__ = _template([("route", "optrev"), ("component", "optrev"), ("key", "optrev"), ("kind", "optrev"), ("question", "optrev"), ("main_action", "optrev"), ("decides", "optrev"), ("exists_if", "optrev"), ("terms", "optrev,list")])

    route: str | None = Field(default=None, description="The route of the screen, e.g. /posts/{id}.")
    component: str | None = Field(default=None, description="The interface component that renders the screen.")
    key: str | None = Field(default=None, description="Stable id of the screen or view in its product, e.g. shop.orders; the document name when absent.")
    kind: str | None = Field(default=None, description="screen (default) or shell: the frame every screen shares.")
    question: str | None = Field(default=None, description="The question the screen or view answers for whoever uses it.")
    main_action: str | None = Field(default=None, description="Export id of its main InterfaceActionDoc.")
    decides: str | None = Field(default=None, description="What the person decides here.")
    exists_if: str | None = Field(default=None, description="The condition under which it exists (e.g. a package is active).")
    terms: list[str] | None = Field(default=None, description="Glossary pages the screen or view uses, as paths.")


class InterfaceActionDoc(SpecIRNodeDoc):
    """What the interface does when a control is used: the action, apart from the control that triggers it."""

    __semantics__ = {"type": ["specir", "node", "interface_action"], "layer": ["interface"]}
    __template__ = _template([("event", "optrev"), ("key", "optrev"), ("capability", "optrev"), ("object", "optrev"), ("verb", "optrev"), ("guard", "optrev"), ("access", "optrev"), ("entries", "optrev,list"), ("merged_from", "optrev,list"), ("qa", "optrev,dict"), ("pending_decision", "optrev"), ("proposal", "optrev"), ("status_note", "optrev")])

    event: str | None = Field(default=None, description="The interface event the action answers (click, submit).")
    key: str | None = Field(default=None, description="Stable id of the action in its product, e.g. shop.order.cancel; the document name when absent.")
    capability: str | None = Field(default=None, description="The product capability the action belongs to.")
    object: str | None = Field(default=None, description="What the action acts on, e.g. shop.order.")
    verb: str | None = Field(default=None, description="What it does to the object, e.g. cancel.")
    guard: str | None = Field(default=None, description="The condition under which the event takes this way out, when the same event has several.")
    access: str | None = Field(default=None, description="Where it is offered from: panel (default), session or public.")
    entries: list[str] | None = Field(default=None, description="Other places the action is entered from, besides its owner view.")
    merged_from: list[str] | None = Field(default=None, description="Keys of the actions this one merged.")
    qa: dict[str, str] | None = Field(default=None, description="The reference behaviour it must keep: file, line, text, and verified (yes/no).")
    pending_decision: str | None = Field(default=None, description="The decision still open about this action.")
    proposal: str | None = Field(default=None, description="What is proposed to create when the destination is missing.")
    status_note: str | None = Field(default=None, description="A note on the state of the action.")


class InterfaceFieldDoc(SpecIRNodeDoc):
    """A field the interface shows or sends: an input of a form, a column of a list."""

    __semantics__ = {"type": ["specir", "node", "interface_field"], "layer": ["interface"]}
    __template__ = _template([("component", "optrev")])

    component: str | None = Field(default=None, description="The interface component that shows or collects it.")


class ApiOperationDoc(SpecIRNodeDoc):
    """An operation the API exposes: an endpoint and its method."""

    __semantics__ = {"type": ["specir", "node", "api_operation"], "layer": ["api"]}
    __template__ = _template([("method", "optrev"), ("route", "optrev"), ("service", "optrev"), ("version", "optrev"), ("operation", "optrev"), ("permission", "optrev"), ("request_schema", "optrev"), ("response_schema", "optrev")])

    method: str | None = Field(default=None, description="The HTTP method (GET, POST, ...).")
    route: str | None = Field(default=None, description="The route template, e.g. /posts/{id}/publish.")
    service: str | None = Field(default=None, description="The service that exposes it.")
    version: str | None = Field(default=None, description="The contract version, e.g. v1.")
    operation: str | None = Field(default=None, description="The operation's name in its contract.")
    permission: str | None = Field(default=None, description="The permission it requires, <area>:<verb>.")
    request_schema: str | None = Field(default=None, description="Where its input schema is: <file>#<JSON pointer>, relative to the store's project.")
    response_schema: str | None = Field(default=None, description="Where its output schema is: <file>#<JSON pointer>, relative to the store's project.")


class ApiFieldDoc(SpecIRNodeDoc):
    """A field of what an API operation receives or returns: an attribute of its serializer."""

    __semantics__ = {"type": ["specir", "node", "api_field"], "layer": ["api"]}
    __template__ = _template([("serializer", "optrev")])

    serializer: str | None = Field(default=None, description="The serializer or schema that declares it.")


class HandlerDoc(SpecIRNodeDoc):
    """The backend code that receives an API operation: a view, a viewset action, a controller."""

    __semantics__ = {"type": ["specir", "node", "handler"], "layer": ["backend"]}
    __template__ = _template([("framework", "optrev"), ("symbol", "optrev")])

    framework: str | None = Field(default=None, description="The framework the handler is written in (e.g. django-rest-framework).")
    symbol: str | None = Field(default=None, description="The handler's qualified name in the code.")


class DomainOperationDoc(SpecIRNodeDoc):
    """A capability of the domain, independent of how it is invoked (UI, CLI, job, agent)."""

    __semantics__ = {"type": ["specir", "node", "domain_operation"], "layer": ["domain"]}
    __template__ = _template([("symbol", "optrev")])

    symbol: str | None = Field(default=None, description="The operation's qualified name in the code.")


class CapabilityDoc(DomainOperationDoc):
    """A capability of the domain that someone needs the system to have, and who for.

    It is a `DomainOperationDoc` (a capability of the domain, however it is invoked) that also
    names its `audience`. Whether it is met is not a field: its acceptance test is a
    `MaterializationContractDoc` (target_identity `<path>::<test name>`) linked by `accepted_by`,
    and `rule-specir-capability-has-an-acceptance-test` reports the capability with none. An
    operation an extractor reads out of code is a `DomainOperationDoc`, not a capability."""

    __semantics__ = {"type": ["specir", "node", "domain_operation", "capability"], "layer": ["domain"]}
    __template__ = _template([("symbol", "optrev"), ("audience", "rev,list")])

    audience: list[str] = Field(description="Who the capability is for, at least one: 'agente', 'JP', 'graph_ui'.")

    @field_validator("audience")
    @classmethod
    def _audience(cls, value: list[str]) -> list[str]:
        if not value or any(not a.strip() for a in value):
            raise ValueError("a capability says who it is for: audience has at least one non-blank entry")
        return value


class PolicyDoc(SpecIRNodeDoc):
    """A rule of the domain an operation is governed by: who may do it and when."""

    __semantics__ = {"type": ["specir", "node", "policy"], "layer": ["domain"]}
    __template__ = _template([("statement", "optrev"), ("order", "optrev"), ("scope", "optrev"), ("role", "optrev"), ("default_verbs", "optrev,list")])

    statement: str | None = Field(default=None, description="The policy as one sentence.")
    order: int | None = Field(default=None, description="For an access level: its place in the ladder, higher sees more.")
    scope: str | None = Field(default=None, description="For an access level: the ambit it holds in, e.g. account or team.")
    role: str | None = Field(default=None, description="For an access level: the role that has it.")
    default_verbs: list[str] | None = Field(default=None, description="For an access level: the verbs it allows by default; * for any other.")


class StateDoc(SpecIRNodeDoc):
    """A state a domain entity can be in."""

    __semantics__ = {"type": ["specir", "node", "state"], "layer": ["domain"]}
    __references__ = ["entity"]
    __template__ = _template([("entity", "rev")])

    entity: str = Field(description="Export id of the DomainEntityDoc this is a state of (DomainEntityDoc:<name>).")


class DomainEntityDoc(SpecIRNodeDoc):
    """A thing of the domain, with one identity however many views or layers show it. What it
    carries is not a field of it: each attribute is an `EntityAttributeDoc` linked by
    `has_attribute`, and a relational attribute links to the related entity by `relates_to`
    (the edge carries the field and its cardinality). The table it is stored in stays the
    `persisted_in` edge to its `TableDoc`, whose columns are the database's view, not the
    entity's attributes."""

    __semantics__ = {"type": ["specir", "node", "domain_entity"], "layer": ["domain"]}
    __template__ = _template([("symbol", "optrev")])

    symbol: str | None = Field(default=None, description="The class that models it in the code (e.g. a Django model).")


class EntityAttributeDoc(SpecIRNodeDoc):
    """An attribute of a domain entity: a field the entity's model declares (e.g. a Django
    model field). `field_type` is the declaring field class as written (`CharField`,
    `ForeignKey`); whether it relates to another entity, and with what cardinality, is the
    `relates_to` edge from its entity, not a field here."""

    __semantics__ = {"type": ["specir", "node", "entity_attribute"], "layer": ["domain"]}
    __references__ = ["entity"]
    __template__ = _template([("entity", "rev"), ("field_type", "optrev")])

    entity: str = Field(description="Export id of the DomainEntityDoc this is an attribute of (DomainEntityDoc:<name>).")
    field_type: str | None = Field(default=None, description="The field class that declares the attribute (e.g. CharField, ForeignKey).")


class TableDoc(SpecIRNodeDoc):
    """A table of the database, with the columns the model knows of."""

    __semantics__ = {"type": ["specir", "node", "table"], "layer": ["data"]}
    __template__ = _template([("schema_name", "optrev"), ("columns", "rev,list")])

    schema_name: str | None = Field(default=None, description="The database schema the table lives in.")
    columns: list[str] = Field(default_factory=list, description="The columns the model knows of.")


class PieceDoc(SpecIRNodeDoc):
    """A piece of a system: a top-level package of a repo. What it depends on is the `depends_on`
    relation between pieces."""

    __semantics__ = {"type": ["specir", "node", "piece"], "layer": ["system"]}
    __template__ = _template([("kind", "optrev"), ("ring", "optrev")])

    kind: str | None = Field(default=None, description="service, package, library or app; unset for a code package.")
    ring: str | None = Field(default=None, description="The architecture ring it belongs to.")


#: The domain types, registered in a store by `specir.install`. The base is not.
DOMAIN_MODELS: tuple[type[SpecIRNodeDoc], ...] = (
    InterfaceScreenDoc,
    InterfaceControlDoc,
    InterfaceActionDoc,
    InterfaceFieldDoc,
    ApiOperationDoc,
    ApiFieldDoc,
    HandlerDoc,
    DomainOperationDoc,
    CapabilityDoc,
    PolicyDoc,
    StateDoc,
    DomainEntityDoc,
    EntityAttributeDoc,
    TableDoc,
    PieceDoc,
)

FILE:src/specir/extract/plan.py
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

FILE:src/specir/extract/write.py
"""Writing a plan to a store: every anchor is checked before anything is written, and anchors to
write travel in the same `apply_batch` as the documents and relations, so a rejected batch (sldb
prevalidates the whole batch) leaves nothing behind and a retry does not find half of the previous
attempt already tracked."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sldb.api import doc_node_id
import sldb.api as api
from sldb.api import check_anchors, code_facts, record_anchor

from specir.extract.plan import ANCHOR_DIR, Planned, anchor_name, anchor_refs, ref_of

ANCHOR_MODEL = "CodeAnchorDoc"
ANCHOR_REF = "sldb.models.code_anchor_doc:CodeAnchorDoc"
#: What a verifier changed by hand and a re-extraction therefore never writes over (IR05 D4-C).
UNVERIFIED = "sin_verificar"
# SLDB authority of what an extractor writes, by its origin (IR05 D1-B, docs/decisiones/
# procedencia-y-divergencia.md): a derived claim is a theorem over the code, an observed one is
# generated; `declarado` (extract_routes) keeps the model's own authority, `authored`.
ORIGIN_AUTHORITY = {"derivado": "theorem", "observado": "generated"}
ANCHOR_NAME = re.compile(r"\[(anchor-[0-9a-f]{16})\]")


@dataclass
class ExtractionReport:
    """What one extraction did, as `specir.extract.extract` returns it: the export ids of the
    documents and relations created, left as they were, changed (an anchor of theirs is not
    `intact`, or their content differs), and what the facts did not let the rules derive."""

    created: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)
    not_derived: list[str] = field(default_factory=list)
    #: ApiOperationDoc with origen `declarado` no longer in the route table (`extract_routes`); never deleted.
    stale_declared: list[str] = field(default_factory=list)
    #: Files `code_facts` skipped (no installed grammar); only `extract_frontend` fills it.
    skipped: list[str] = field(default_factory=list)
    #: Unverified observed edges of the `retire` relation type whose fact is gone; deleted.
    retired: list[str] = field(default_factory=list)


def claim_of(fact: dict[str, Any]) -> str:
    span = fact["span"]
    return f"{ref_of(fact)}: {fact['kind']} en {fact['path']} líneas {span['start_line']}-{span['end_line']}, source_hash {fact['source_hash']}"


def checked_blocks(root: Path, facts: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The anchor block of every fact, each checked against the fact it anchors: the same fingerprints
    and the same source_hash. `ValueError` naming the ref of the first that does not match."""
    fresh = {f["path"]: f["source_hash"] for f in code_facts(root, sorted({f["path"] for f in facts.values()}))["facts"]}
    blocks = {}
    for ref, fact in sorted(facts.items()):
        try:
            block = record_anchor(root, ref)
        except ValueError as error:
            raise ValueError(f"{ref}: {error}") from error
        if block["seen"] != fact["fingerprints"]:
            raise ValueError(f"{ref}: the anchor does not match the fact (fingerprints differ)")
        if fresh.get(fact["path"]) != fact["source_hash"]:
            raise ValueError(f"{ref}: the anchor does not match the fact (source_hash differs)")
        blocks[ref] = block
    return blocks


def _same(existing: dict[str, Any], wanted: dict[str, Any]) -> bool:
    def blank(value: Any) -> Any:
        return None if value in ("", [], {}) else value
    return all(blank(existing.get(k)) == blank(v) for k, v in wanted.items())


def _anchor_is_fresh(name: str, ref: str, fact: dict[str, Any], held: dict[str, Any], states: dict[str, str]) -> bool:
    return name in held and states.get(ref) == "intact" and held[name].payload.get("claim") == claim_of(fact)


@dataclass(frozen=True)
class _NewAnchorsParams:
    """Lo que la escritura de anclas nuevas necesita del plan y del store."""

    store: Path
    pythonpath: str
    root: Path
    facts: dict[str, dict[str, Any]]
    blocks: dict[str, dict[str, Any]]
    states: dict[str, str]
    held: dict[str, Any]


def _anchor_changes(params: _NewAnchorsParams) -> list[dict[str, Any]]:
    """The `apply_batch` changes that (re)record every anchor that is not already fresh in the store:
    a create at the anchor's path, or an update keeping the held payload's claim and history — the
    same writes `sldb.api.write_anchor` made one by one."""
    changes: list[dict[str, Any]] = []
    for ref, fact in params.facts.items():
        name = anchor_name(ref)
        if _anchor_is_fresh(name, ref, fact, params.held, params.states):
            continue
        claim, block = claim_of(fact), params.blocks[ref]
        recorded = {"event": "recorded", "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}
        existing = params.held.get(name)
        if existing is None:
            changes.append({"action": "create", "id": name, "model": ANCHOR_MODEL, "path": f"{ANCHOR_DIR}/{name}.md", "payload": {**block, "claim": claim, "history": [recorded]}})
        else:
            payload = {**existing.payload, **block, "claim": claim or existing.payload.get("claim", ""), "history": [*existing.payload.get("history", []), recorded]}
            changes.append({"action": "update", "id": name, "payload": payload})
    return changes


def _anchors_moved(refs: Any, states: dict[str, str]) -> bool:
    return any(states.get(ref, "intact") != "intact" for ref in refs)


def _is_unverified(old: Any) -> bool:
    return (old.payload.get("verificacion") or (old.payload.get("attributes") or {}).get("verificacion")) == UNVERIFIED


def _payload_differs(old: Any, wanted: dict[str, Any], moved: bool) -> bool:
    return moved or not _same(old.payload, wanted) or not _same(old.payload.get("attributes") or {}, wanted.get("attributes") or {})


def _apply_planned(planned: Planned, states: dict[str, str], old: Any, report: ExtractionReport, changes: list[dict[str, Any]]) -> None:
    moved = _anchors_moved(anchor_refs(planned.facts), states)
    wanted = planned.payload()
    if old is None:
        changes.append({"action": "create", "id": planned.name, "model": planned.model, "path": planned.path, "payload": wanted})
        report.created.append(planned.export_id)
    elif not _is_unverified(old):
        (report.changed if moved else report.unchanged).append(planned.export_id)
    elif _payload_differs(old, wanted, moved):
        changes.append({"action": "update", "id": planned.name, "payload": wanted})
        report.changed.append(planned.export_id)
    else:
        report.unchanged.append(planned.export_id)


@dataclass(frozen=True)
class _ScanParams:
    """El contexto del barrido de documentos actuales que el plan ya no produce."""

    planned_ids: set[str]
    retire: str | None
    anchored: dict[str, Any]
    states: dict[str, str]
    report: ExtractionReport
    changes: list[dict[str, Any]]


def _retire_relation(key: tuple[str, str], old: Any, params: _ScanParams) -> bool:
    export_id = doc_node_id(f"{key[0]}:{key[1]}")
    if not (params.retire and key[0] == "RelationDoc" and export_id not in params.planned_ids and old.payload.get("relation_type") == params.retire):
        return False
    edge = old.payload.get("attributes") or {}
    if edge.get("origen") == "observado" and edge.get("verificacion") == UNVERIFIED:
        params.changes.append({"action": "delete", "id": key[1]})
        params.report.retired.append(export_id)
        return True
    return False


def _flag_moved_legacy(key: tuple[str, str], old: Any, params: _ScanParams) -> None:
    export_id = doc_node_id(f"{key[0]}:{key[1]}")
    fields = old.payload.get("attributes") or old.payload if key[0] == "RelationDoc" else old.payload
    if export_id in params.planned_ids or fields.get("origen") not in ("observado", "derivado"):
        return
    text = old.payload.get("description") or old.payload.get("notes") or ""
    refs = [params.anchored[n] for n in ANCHOR_NAME.findall(text) if n in params.anchored]
    # Written by the extractor and anchored to code that moved, and the new plan no longer produces it:
    # flagged, never deleted nor modified.
    if refs and _anchors_moved(refs, params.states):
        params.report.changed.append(export_id)


def _scan_current(current: dict[tuple[str, str], Any], params: _ScanParams) -> None:
    for key, old in sorted(current.items()):
        if _retire_relation(key, old, params):
            continue
        _flag_moved_legacy(key, old, params)


@dataclass(frozen=True)
class WritePlanParams:
    """Los parámetros de `write_plan` que viajan juntos desde cada extractor."""

    store: Path
    root: Path
    pythonpath: str
    nodes: list[Planned]
    edges: list[Planned]
    not_derived: list[str]
    retire: str | None = None


def _write_plan_params(params: WritePlanParams | Path, args: tuple[Any, ...], kwargs: dict[str, Any]) -> WritePlanParams:
    if isinstance(params, WritePlanParams):
        if args or kwargs:
            raise TypeError("write_plan: con WritePlanParams no van argumentos sueltos")
        return params
    # compatibilidad con la firma anterior (store, root, pythonpath, nodes, edges, not_derived[, retire])
    fields = ("root", "pythonpath", "nodes", "edges", "not_derived", "retire")
    values: dict[str, Any] = dict(zip(fields, args, strict=False))
    values.update(kwargs)
    return WritePlanParams(params, **values)


def _authority_of(change: dict[str, Any]) -> str | None:
    """The SLDB authority `change` is written with: by the origin of its node or relation; None
    (the model's own) for a declared one, an anchor or a removal."""
    payload = change.get("payload") or {}
    origen = payload.get("origen") or (payload.get("attributes") or {}).get("origen")
    return ORIGIN_AUTHORITY.get(origen)


def _apply_by_authority(store: Path, anchor_changes: list[dict[str, Any]], changes: list[dict[str, Any]], pythonpath: str | None) -> None:
    """Apply the anchors and the changes in one transaction, so a failed extraction leaves nothing
    behind. SLDB stamps one authority per transaction: the one every node and relation asks for by
    its origin when they agree (`theorem` for a derived extraction); `generated` when observed and
    derived are mixed (machine-made either way, never `authored`); the model's own when something
    is declared. The exact authority per change waits on SLDB (asked in its inbox, 2026-12-17)."""
    if not (anchor_changes or changes):
        return
    asked = {_authority_of(c) for c in changes if c.get("payload")}
    if None in asked:
        authority = None
    elif len(asked) == 1:
        authority = next(iter(asked))
    else:
        authority = "generated" if asked else None
    api.apply_batch(store, [*anchor_changes, *changes], pythonpath, authority=authority)


def write_plan(params: WritePlanParams | Path, *args: Any, **kwargs: Any) -> ExtractionReport:
    """Write the plan. `retire` names a relation type whose observed, unverified edges are removed when
    the plan no longer produces them (the fact they stood on is gone); anything else is never deleted.
    Acepta un `WritePlanParams` o, por compatibilidad, los campos sueltos como antes."""
    params = _write_plan_params(params, args, kwargs)
    store, root, pythonpath = params.store, params.root, params.pythonpath
    nodes, edges = params.nodes, params.edges
    facts = {ref_of(f): f for p in (*nodes, *edges) for f in p.facts}
    blocks = checked_blocks(root, facts)
    if not api.is_model_registered(store, ANCHOR_MODEL):
        api.add_model(store, ANCHOR_REF, pythonpath=pythonpath)
    states = {r.ref: r.state.value for r in check_anchors(store, pythonpath)}
    held = {d.name: d for d in api.load_runtime_documents(store, pythonpath) if d.model_name == ANCHOR_MODEL}
    current = {(d.model_name, d.name): d for d in api.load_runtime_documents(store, pythonpath) if d.model_name != ANCHOR_MODEL}
    report, changes = ExtractionReport(not_derived=list(params.not_derived)), []
    for planned in (*nodes, *edges):
        _apply_planned(planned, states, current.get((planned.model, planned.name)), report, changes)
    planned_ids = {p.export_id for p in (*nodes, *edges)}
    anchored = {d.name: d.payload.get("ref") for d in held.values()}
    _scan_current(current, _ScanParams(planned_ids, params.retire, anchored, states, report, changes))
    anchor_changes = _anchor_changes(_NewAnchorsParams(store, pythonpath, root, facts, blocks, states, held))
    _apply_by_authority(store, anchor_changes, changes, pythonpath)
    return report

FILE:src/specir/impact.py
"""Domain impact analysis (IR10): which nodes of the other layers a change to one node reaches, and why.

Nothing here walks the graph: the chains are sldb's explained paths (`sldb.api.graph_path`,
B3), asked once per candidate node over specIR's relation types. specIR adds only the domain
mapping: which nodes count as affected (every specIR node that depends on the changed one, or
that it depends on), what they are called (their type, layer and title), and the provenance of
each hop (`origen`, `verificacion` of the relation's `RelationDoc`, which is specIR's data), with
a path that crosses an `inferido` relation flagged as such.

Read-only, and it proposes no change: the answer says what is affected and the chain that
justifies it, never what to edit."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any, Literal

import sldb.api as api
from sldb.api import Address, AddressError, doc_node_id, format_address, graph_path, normalize_address
import yaml

from specir.models import DOMAIN_MODELS
from specir.models.domain import PROVENANCE_FIELDS, SpecIRNodeDoc

Direction = Literal["dependents", "dependencies"]


def relation_names() -> list[str]:
    """The relation types specIR distributes (`data/relation_types.yaml`): the only edges followed."""
    text = resources.files("specir").joinpath("data", "relation_types.yaml").read_text(encoding="utf-8")
    return [spec["name"] for spec in yaml.safe_load(text)]


def layer_of(model: type[SpecIRNodeDoc]) -> str:
    return model.__semantics__["layer"][0]


def export_id(node: str) -> str:
    """The canonical address (`st/Model/name`) of a node given in any spelling of its document's address."""
    address = _document_address(node)
    return node if address is None else format_address(address)


def _document_address(text: str) -> Address | None:
    """The address of the document `text` names, in any of its spellings; None when it names none."""
    try:
        address = normalize_address(text)
    except AddressError:
        return None
    return address if address.kind == "document" else None


def _canonical_document(text: str) -> str | None:
    address = _document_address(text)
    return None if address is None else doc_node_id(f"{address.model}:{address.document}")


def _edge(store_path: Any, edge: dict[str, Any]) -> dict[str, Any]:
    """One edge of an explained step with the provenance specIR keeps on its RelationDoc."""
    out = {"relation": edge["relation"], "direction": edge["direction"], "sldb_provenance": edge.get("provenance")}
    name = (edge.get("provenance") or {}).get("relation_doc")
    attributes: dict[str, Any] = {}
    if name:
        try:
            payload = api.serialize_document(api.runtime_document(store_path, None, f"RelationDoc/{name}"))["payload"]
            attributes = payload.get("attributes") or {}
        except Exception:  # an edge whose document cannot be read keeps sldb's provenance only
            attributes = {}
    out["relation_doc"] = name
    out.update({field: attributes.get(field) for field in PROVENANCE_FIELDS})
    return out


def _explained(store_path: Any, found: dict[str, Any]) -> dict[str, Any]:
    steps = [{"source": s["source"], "target": s["target"], "edges": [_edge(store_path, e) for e in s["edges"]]} for s in found["steps"]]
    inferred = any(e.get("origen") == "inferido" for s in steps for e in s["edges"])
    return {"nodes": found["path"], "steps": steps, "inferred": inferred}


def affected(store_path: Any, node: str, direction: Direction = "dependents", kinds: list[str] | None = None) -> list[dict[str, Any]]:
    """The specIR nodes affected by a change to `node`, each with the shortest explained path.

    `dependents`: nodes with a chain of relations leading to `node` (the interface above a table);
    `dependencies`: nodes `node` leads to. Ordered by layer of the domain types, then export id."""
    target = export_id(node)
    relations = relation_names()
    rows = []
    for model in DOMAIN_MODELS:
        if kinds is not None and model.__name__ not in kinds or not api.is_model_registered(store_path, model.__name__):
            continue
        for row in api.select_documents(store_path, {"model": model.__name__}):
            candidate = export_id(row["export_id"])
            if candidate == target:
                continue
            source, goal = (candidate, target) if direction == "dependents" else (target, candidate)
            found = graph_path(store_path, source, goal, relations=relations, directed=True, explain=True)
            if not found:
                continue
            payload = api.serialize_document(api.runtime_document(store_path, None, f"{row['model']}/{row['name']}"))["payload"]
            rows.append({"export_id": candidate, "address": candidate, "type": row["model"], "layer": layer_of(model), "title": payload.get("title"), "path": _explained(store_path, found)})
    return rows


# --- work documents that point at the affected nodes -------------------------------------------
#
# `specir impact <files...>`: the nodes a file change starts from are the specIR nodes whose code
# anchor (`CodeAnchorDoc`, named in the node's description by the extractor) anchors that file;
# sldb answers which anchors cover a file (`sldb.api.anchors_resolve`), specIR does not re-derive
# it. On top of the nodes, the work documents of the *other* stores (decisions, pills, tasks)
# that point at an affected node or at its layer are delivered too: their `pointers` are deskops'
# `doc:`/`tag:`/`code:` addresses (`deskops.models.pointers`), read through sldb's index
# (`indexed_payloads`, which resolves a model family through its bases without importing the
# other desk's classes), and the documents sldb itself reports as covering the file
# (`anchors_resolve` by target and by tag) are included with the `via` sldb gives. Read-only.

#: The work-document families delivered: decisions (`AtomAdrDoc`), pills and tasks, subtypes included.
WORK_MODEL_BASES = ("AtomAdrDoc", "PillDoc", "TaskDoc")

#: The desks whose `.sldb` stores are consulted by default, relative to the workspace root that
#: holds the specIR project (plus the passed `--store`s): deskops, sldb, the graph UI and specIR
#: itself, and `IR` where that older layout still exists.
DEFAULT_DESKS = ("deskops", "sldb", "UIs/graph_ui", "specir", "IR")

_ANCHOR_NAME = re.compile(r"\[(anchor-[0-9a-f]{16})\]|\[(anchor-[^\]]+)\]")


def _store_path(store: Any) -> Path:
    try:
        return Path(api.open_store(store, mode="readonly").store_path)
    except Exception:
        return Path(store)


def default_other_stores(store_path: Any) -> list[Path]:
    """The default other stores for `store_path`: the `.sldb` of each default desk in the workspace
    that holds this store's project, when that store exists. Derived from the store's own location
    (never from a fixed machine path), so a store outside that workspace simply has no defaults."""
    path = _store_path(store_path)
    workspace = path.parent.parent  # <workspace>/<project>/.sldb
    found = []
    for desk in DEFAULT_DESKS:
        candidate = workspace / desk / ".sldb"
        try:
            if api.store_exists(candidate):
                found.append(candidate)
        except Exception:
            if candidate.is_dir():
                found.append(candidate)
    return found


def _path_candidates(store_path: Any, file: str) -> list[str]:
    """The spellings of `file` an anchor ref may carry: as given, relative to the cwd, and relative
    to the store's project root (absolute inputs are the usual case outside the project)."""
    given = str(file).removeprefix("code:")
    path = Path(given.split("::", 1)[0])
    out = [path.as_posix()]
    roots = [Path.cwd(), _store_path(store_path).parent]
    if path.is_absolute():
        for root in roots:
            try:
                rel = path.relative_to(root.resolve())
            except ValueError:
                continue
            if rel.as_posix() not in out:
                out.append(rel.as_posix())
    return out


def _covering(store_path: Any, file: str, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """Every `{doc, via}` sldb reports as covering `file` in `store_path` (its `anchors_resolve` by
    target); empty when the store cannot be read that way (no anchors, models not importable...)."""
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for candidate in _path_candidates(store_path, file):
        try:
            answer = api.anchors_resolve(store_path, target=candidate, pythonpath=pythonpath)
        except Exception:
            continue
        for row in answer.get("documents") or []:
            found[(row["doc"], row["via"])] = {"doc": row["doc"], "via": row["via"]}
    return [found[key] for key in sorted(found)]


def _anchor_names_of(payload: dict[str, Any]) -> set[str]:
    text = str(payload.get("description") or "")
    return {m.group(1) or m.group(2) for m in _ANCHOR_NAME.finditer(text)}


def nodes_for_files(store_path: Any, files: list[str], pythonpath: str | None = None) -> dict[str, list[dict[str, Any]]]:
    """Per file, the specIR nodes anchored to it: a node counts when a `CodeAnchorDoc` covering the
    file (sldb's `anchors_resolve`, `direct`) is named in its description (the extractor's
    `[anchor-...]`), or when its description names the file as `path:line` of the fact it stands
    on. A file without nodes maps to an empty list, never to an error."""
    models = {model.__name__: model for model in DOMAIN_MODELS if api.is_model_registered(store_path, model.__name__)}
    payloads: list[dict[str, Any]] = []
    for name in models:
        try:
            payloads.extend(api.indexed_payloads(_store_path(store_path), name))
        except Exception:
            continue
    by_anchor, all_nodes = _nodes_by_anchor(payloads, models)
    return {file: _public_hits(_hits_for_file(store_path, file, pythonpath, by_anchor, all_nodes))
            for file in files}


def _nodes_by_anchor(payloads, models):
    by_anchor: dict[str, list[dict[str, Any]]] = {}
    all_nodes: list[dict[str, Any]] = []
    for row in payloads:
        node = {"export_id": doc_node_id(f"{row['model']}:{row['name']}"), "model": row["model"], "layer": layer_of(models[row["model"]]), "payload": row["payload"] or {}}
        all_nodes.append(node)
        for anchor in _anchor_names_of(node["payload"]):
            by_anchor.setdefault(anchor, []).append(node)
    return by_anchor, all_nodes


def _hits_for_file(store_path, file, pythonpath, by_anchor, all_nodes):
    hits: dict[str, dict[str, Any]] = {}
    for row in _covering(store_path, file, pythonpath):
        anchor = _document_address(row["doc"])
        if row["via"] == "direct" and anchor is not None and anchor.model == "CodeAnchorDoc":
            for node in by_anchor.get(anchor.document, []):
                hits[node["export_id"]] = node
    if hits:
        return hits
    # the description of an extracted node names its facts as `path:line symbol [anchor]`
    candidates = _path_candidates(store_path, file)
    for node in all_nodes:
        text = str(node["payload"].get("description") or "")
        if any(re.search(rf"(?<![\w./-]){re.escape(candidate)}:\d+", text) for candidate in candidates):
            hits[node["export_id"]] = node
    return hits


def _public_hits(hits) -> list[dict[str, Any]]:
    return [{key: value for key, value in hits[export].items() if key != "payload"} for export in sorted(hits)]


def _work_documents(store_path: Any) -> list[dict[str, Any]]:
    """The decision/pill/task documents of a store (subtypes included, via sldb's model families),
    as `{doc, model, name, payload}`; none when the store registers none of those families."""
    path = _store_path(store_path)
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for base in WORK_MODEL_BASES:
        try:
            indexed = api.indexed_payloads(path, base)
        except Exception:
            continue
        for row in indexed:
            rows[(row["model"], row["name"])] = {"doc": doc_node_id(f"{row['model']}:{row['name']}"), "model": row["model"], "name": row["name"], "payload": row["payload"] or {}}
    return [rows[key] for key in sorted(rows)]


def _tag_of_layer(pointer: str, layer: str) -> bool:
    """Whether a `tag:` pointer names `layer`: `tag:<layer>`, `tag:layer.<layer>`,
    `tag:layer:<layer>` or any namespaced tag whose value is the layer."""
    tag = pointer.removeprefix("tag:")
    return tag == layer or tag in (f"layer.{layer}", f"layer:{layer}") or tag.rsplit(":", 1)[-1] == layer or tag.rsplit(".", 1)[-1] == layer


def _tag_covers(store_cache: dict[str, Any], store_path: Any, tag: str, candidates: list[str], pythonpath: str | None) -> bool:
    if tag not in store_cache:
        try:
            answer = api.anchors_resolve(store_path, tag=tag, pythonpath=pythonpath)
            store_cache[tag] = {row["path"] for row in answer.get("code") or []}
        except Exception:
            store_cache[tag] = set()
    return bool(store_cache[tag] & set(candidates))


def _other_stores(store_path: Any, stores: list[Any] | None) -> list[Path]:
    others: list[Path] = []
    seen: set[str] = set()
    for candidate in [*(stores or []), *default_other_stores(store_path)]:
        resolved = str(_store_path(candidate).resolve())
        if resolved not in seen:
            seen.add(resolved)
            others.append(Path(resolved))
    return others


def _add_found(found: dict[tuple[str, str, str], dict[str, Any]], doc: str, model: str, via: str, node: str) -> None:
    found[(doc, via, node)] = {"doc": doc, "model": model, "via": via, "node": node}


@dataclass(frozen=True)
class _StoreDocumentsParams:
    """El contexto por store de la búsqueda de documentos de trabajo de un archivo."""

    other: Path
    file: str
    nodes: list[dict[str, Any]]
    candidates: list[str]
    pythonpath: str | None
    tag_cache: dict[str, Any] = field(default_factory=dict)


def _covering_documents(found: dict[tuple[str, str, str], dict[str, Any]], work_by_doc: dict[str, dict[str, Any]], params: _StoreDocumentsParams) -> None:
    for row in _covering(params.other, params.file, params.pythonpath):
        hit = work_by_doc.get(_canonical_document(row["doc"]) or row["doc"])
        if hit is None:
            continue
        for node in params.nodes:
            _add_found(found, hit["doc"], hit["model"], row["via"], node["export_id"])


def _pointer_via(pointer: str, node: dict[str, Any], params: _StoreDocumentsParams) -> str | None:
    export = node["export_id"]
    if pointer.startswith("doc:") and _canonical_document(pointer.removeprefix("doc:")) == export:
        return "direct"
    if pointer.startswith("code:"):
        return "direct" if pointer.removeprefix("code:").split("::", 1)[0] in params.candidates else None
    if pointer.startswith("tag:") and _tag_of_layer(pointer, node["layer"]):
        return pointer
    if pointer.startswith("tag:") and _tag_covers(params.tag_cache, params.other, pointer.removeprefix("tag:"), params.candidates, params.pythonpath):
        return pointer
    return None


def _pointer_documents(found: dict[tuple[str, str, str], dict[str, Any]], row: dict[str, Any], params: _StoreDocumentsParams) -> None:
    payload = row["payload"]
    pointers = [str(p) for p in (payload.get("pointers") or []) if isinstance(p, str)]
    # An ADR also names what it applies to in `references` (free text in deskops):
    # only an exact export id or code reference there counts as pointing at the node/file.
    references = [str(p) for p in (payload.get("references") or []) if isinstance(p, str)]
    cited = {c for r in references if (c := _canonical_document(r))}
    for node in params.nodes:
        export = node["export_id"]
        for pointer in pointers:
            via = _pointer_via(pointer, node, params)
            if via is not None:
                _add_found(found, row["doc"], row["model"], via, export)
        if export in cited or params.file in references or any(c in references for c in params.candidates):
            _add_found(found, row["doc"], row["model"], "direct", export)


def _store_documents(found: dict[tuple[str, str, str], dict[str, Any]], params: _StoreDocumentsParams) -> None:
    work = _work_documents(params.other)
    work_by_doc = {row["doc"]: row for row in work}
    _covering_documents(found, work_by_doc, params)
    for row in work:
        _pointer_documents(found, row, params)


@dataclass(frozen=True)
class _FileDocumentsParams:
    """El contexto por archivo (sin store) de la búsqueda en todos los otros stores."""

    store_path: Any
    file: str
    nodes: list[dict[str, Any]]
    pythonpath: str | None


def _file_documents(found: dict[tuple[str, str, str], dict[str, Any]], others: list[Path], params: _FileDocumentsParams) -> None:
    candidates = _path_candidates(params.store_path, params.file)
    for other in others:
        _store_documents(found, _StoreDocumentsParams(other, params.file, params.nodes, candidates, params.pythonpath))


def _by_file(nodes_by_file: dict[str, list[dict[str, Any]]], documents: list[dict[str, Any]]) -> dict[str, Any]:
    return {file: {"nodes": [n["export_id"] for n in rows], "documents": [d for d in documents if d["node"] in {n["export_id"] for n in rows}]} for file, rows in nodes_by_file.items()}


def work_documents_for_files(store_path: Any, files: list[str], stores: list[Any] | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """The impact of changing `files`: the specIR nodes anchored to them and the work documents of
    the other stores that point at those nodes (or at their layer), each `{doc, model, via, node}`
    sorted by doc. `via` is `direct` or `tag:<tag>`, as sldb's `anchors_resolve` spells it. A file
    without nodes contributes nothing and is not an error. Read-only."""
    nodes_by_file = nodes_for_files(store_path, files, pythonpath)
    others = _other_stores(store_path, stores)
    found: dict[tuple[str, str, str], dict[str, Any]] = {}
    for file in files:
        nodes = nodes_by_file[file]
        if not nodes:
            continue
        _file_documents(found, others, _FileDocumentsParams(store_path, file, nodes, pythonpath))
    documents = sorted(found.values(), key=lambda r: (r["doc"], r["node"], r["via"]))
    nodes = sorted({node["export_id"] for rows in nodes_by_file.values() for node in rows})
    return {"files": list(files), "nodes": nodes, "documents": documents, "by_file": _by_file(nodes_by_file, documents)}

FILE:tests/extract/test_essential_fields.py
"""M2a: the extractors write of each element only what ESENCIAL says (m2-lo-esencial.md)."""

from __future__ import annotations

from pathlib import Path

import pytest
from extraction import extracted, new_project

from specir.extract import ExtractionReport, extract
from specir.extract.plan import ESENCIAL, PROVENANCE

#: Fields of a document that are not the model's own (storage and edge envelope).
ENVELOPE = {"attributes"}
REMOVED = {"framework", "serializer", "component", "kind", "event", "statement"}


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, ExtractionReport]:
    root = new_project(tmp_path_factory.mktemp("essential"))
    return root, extract(root)


def test_no_extracted_node_carries_a_field_outside_the_essential_table(project) -> None:
    root, _ = project
    nodes = [d for d in extracted(root).values() if d.model_name != "RelationDoc"]
    assert nodes
    for doc in nodes:
        allowed = set(ESENCIAL[doc.model_name]) | set(PROVENANCE)
        # the store reads back the model's defaults, so "not written" means empty
        written = {k for k, v in doc.payload.items() if v not in ("", [], {}, None)}
        assert written <= allowed, (doc.name, sorted(written - allowed))
        assert not {k for k in REMOVED if doc.payload.get(k)}, doc.name
        assert doc.payload["title"], doc.name


def test_the_api_operation_keeps_method_and_route(project) -> None:
    root, _ = project
    operations = [d for d in extracted(root).values() if d.model_name == "ApiOperationDoc"]
    assert operations
    for doc in operations:
        assert doc.payload["method"] and doc.payload["route"], doc.name


def test_no_relation_carries_sitios(project) -> None:
    root, _ = project
    relations = [d for d in extracted(root).values() if d.model_name == "RelationDoc"]
    assert relations
    for doc in relations:
        assert not doc.payload["attributes"].get("sitios"), doc.name


def test_a_planned_relation_drops_sitios_and_a_planned_node_drops_the_rest() -> None:
    from specir.extract.plan import Planned

    edge = Planned("RelationDoc", "e", {"title": "t"}, "observado", "rule", [], {"sitios": ["a.py:1"], "field": "x"})
    assert "sitios" not in edge.payload()["attributes"] and edge.payload()["attributes"]["field"] == "x"
    node = Planned("HandlerDoc", "h", {"title": "t", "description": "d", "framework": "drf", "symbol": "A.b"}, "observado", "rule")
    assert "framework" not in node.payload() and node.payload()["symbol"] == "A.b"
    assert node.payload()["description"] == "d"  # it carries the anchor names until M2b

FILE:instruccion
Cold-bundle de la tarea task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
