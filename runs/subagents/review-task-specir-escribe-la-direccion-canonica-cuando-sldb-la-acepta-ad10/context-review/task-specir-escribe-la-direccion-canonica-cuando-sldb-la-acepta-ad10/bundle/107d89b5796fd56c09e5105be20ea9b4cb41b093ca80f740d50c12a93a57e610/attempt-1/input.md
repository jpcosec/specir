FILE:desk/tasks/task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10.md
---
sldb:
  by: agent
  at: '2026-12-18T03:05:32Z'
  authority: generated
  via: save_document_payload
id: task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-specir-usa-la-direccion-canonica-de-sldb
- e447cd7b
- 7cef6bd8
depends_on: []
pills: []
files:
- src/specir/extract/dependencies.py
- src/specir/extract/django_drf.py
- src/specir/extract/openapi.py
- src/specir/extract/plan.py
- src/specir/extract/routes.py
- src/specir/extract/write.py
- src/specir/extract/control_check.py
- src/specir/install.py
- src/specir/ux/graph.py
- src/specir/ux/dictionary.py
- src/specir/ux/matrix.py
- src/specir/impact.py
- src/specir/mcp_extension.py
- src/specir/data/views.yaml
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specIR escribe la dirección canónica cuando sldb la acepta (AD10)

## Rationale

_Explain why this task exists or the business driver behind it._

task-specir-usa-la-direccion-canonica-de-sldb (e447cd7b) dejó a specIR leyendo las dos formas, pero escribiendo Modelo:nombre: sldb rechazaba st/Modelo/nombre en DOC_REF_PATTERN y en la búsqueda de vistas y specs. sldb lo resuelve en AD10, rama ad10-canonical-doc-refs (nota 20261218-000008).

## Goal

_Describe the concrete result this task must produce._

Todo lo que specIR escribe en un store o compara con una salida de sldb usa la dirección canónica, armada con sldb.api.doc_node_id(f"{modelo}:{nombre}").

## Scope

_State what is in scope and what is out of scope._

Los archivos de files, que es la lista completa, y los tests de tests/extract, tests/ux, tests/test_install.py, tests/test_mcp_extension.py, tests/visual y tests/models que esperan Modelo:nombre en lo que specIR escribe. Si la suite completa muestra otro test así, entra también. Fuera: kimun-plugin-specir, que ya lee las dos formas (b49c971).

## Implementation Path

_Outline the expected implementation route or affected surface._

Precondición: AD10 en sldb main, comprobado con `git -C /home/jp/wt/sldb-main log origin/main --oneline | grep -i AD10`. Si AD10 sigue solo en su rama, la tarea no empieza y queda en draft.
Por "store" se entiende un store de sldb: lo que specIR escribe con sldb.api o el MCP, y los ids que compara con lo que sldb devuelve.
Lugares de escritura que 7cef6bd8 devolvió a Modelo:nombre, uno por línea:
- extract/dependencies.py, extract/django_drf.py, extract/openapi.py (incluido el id de los updates), extract/plan.py, extract/routes.py, extract/write.py y extract/control_check.py: los source_id, target_id y refs que escriben.
- install.py: los documentos que siembra.
- ux/graph.py: canonical() pasa a devolver la forma canónica.
- ux/dictionary.py y ux/matrix.py: los ids que escriben.
- impact.py y mcp_extension.py: export_id de las filas y subject de los hallazgos, solo si sldb ya los devuelve canónicos.
- data/views.yaml: el campo notation (NotationDoc:orca, NotationDoc:ifml) pasa a st/NotationDoc/orca y st/NotationDoc/ifml.
1. Cambiar cada escritura a doc_node_id(f"{modelo}:{nombre}").
2. Correr las dos carpetas de Validation. Si un test falla porque espera Modelo:nombre en algo que specIR escribe, se cambia la expectativa. Si falla en algo que devuelve sldb (hallazgos de reglas, export ids, búsquedas), primero mirar con sldb qué devuelve hoy: se cambia solo si ya es canónico; si no, esa escritura vuelve a Modelo:nombre y se anota en el informe de cierre.
3. Las lecturas siguen por normalize_address.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py tests/visual tests/models
- una vez al final: PYTHONHASHSEED=0 PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Las dos validaciones pasan con sldb main con AD10. En src, git grep -nE 'f"[A-Z][A-Za-z]+Doc:\{|f"\{[a-z_]+\}:\{[a-z_]+\}"' solo encuentra lecturas o llamadas a doc_node_id, ninguna dirección de escritura armada a mano. Toda escritura que siga en Modelo:nombre queda listada en el informe de cierre, con la salida de sldb que lo justifica.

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

FILE:src/specir/extract/dependencies.py
"""The dependencies between the pieces of a tree: a piece is a top-level package of a repo, and a piece
depends on another when a module of it imports the other's top-level package.

The imports come from the generic facts of sldb: `attrs.import_sites` (`{module, line}` per statement,
top-level and nested) when present, else `attrs.imports`/`attrs.nested_imports` with the line unknown.
An import resolves against the importing module: a relative one (`from ..core import ...`) may cross
into another piece, and an absolute one may carry the scanned root's own package name as prefix
(`from deskops.core import ...` when the root *is* the `deskops` package directory, whose modules are
named `core...` because the facts name modules from their path under the root). A conditional or nested
import counts. A module with no name (the root's own `__init__.py`) is no piece: its subpackages are.
A `depends_on` edge is `observado` (the facts show it as it is) and lists in `attributes.sitios` the
file and line of every import, so a rule over the edge can name them."""

from __future__ import annotations

from pathlib import Path

from sldb.api import code_facts

from specir.extract.facts import Fact, Facts
from specir.extract.plan import Planned, edge_name, node_name, sentence
from specir.extract.python_cli import _is_test
from specir.extract.write import ExtractionReport, WritePlanParams, write_plan
from specir.install import package_pythonpath

RULE = "module-imports-top-level-package-of-another-piece"
PIECE_RULE = "top-level-package-of-the-tree"
RELATION = "depends_on"


def top(module: str) -> str:
    return module.split(".", 1)[0]


def _piece_nodes(modules: list[Fact], pieces: set[str]) -> dict[str, Planned]:
    anchors: dict[str, Fact] = {}
    for module in modules:
        if module["path"].endswith("__init__.py") and "." not in module["attrs"]["module"]:
            anchors[top(module["attrs"]["module"])] = module
    nodes: dict[str, Planned] = {}
    for name in sorted(pieces):
        anchor = anchors.get(name)
        text = sentence(PIECE_RULE, [anchor], derived=False) if anchor else f"Observado por la regla {PIECE_RULE}: paquete de primer nivel {name} del árbol."
        planned = Planned("PieceDoc", node_name("PieceDoc", name), {"title": name, "description": text}, "observado", PIECE_RULE, [anchor] if anchor else [])
        nodes[planned.export_id] = planned
    return nodes


def _import_sites_of(module: Fact) -> list[tuple[str, int | None]]:
    """`(module, line)` of every import of a module fact: from `import_sites` when sldb carries it,
    else from the older `imports`/`nested_imports` strings (line unknown). One `import a, b` statement
    reaches the facts as a single comma-joined entry, so each name is an import of its own."""
    sites = module["attrs"].get("import_sites")
    if sites is not None:
        return [(name, site.get("line")) for site in sites for name in str(site.get("module", "")).split(",")]
    return [(name, None) for name in [*module["attrs"].get("imports", []), *module["attrs"].get("nested_imports", [])] for name in str(name).split(",")]


def _resolve(source_module: str, is_package: bool, imported: str) -> str | None:
    """The absolute module an import names: a relative one against the importing module's package
    (itself, for an `__init__`), `None` when it climbs above the scanned tree."""
    if not imported.startswith("."):
        return imported or None
    dots = len(imported) - len(imported.lstrip("."))
    package = source_module.split(".") if is_package else source_module.split(".")[:-1]
    if dots - 1 > len(package):
        return None
    base = package[: len(package) - (dots - 1)] if dots > 1 else package
    rest = imported[dots:]
    return ".".join([*base, *rest.split(".")]) if rest else ".".join(base) or None


def _piece_of(resolved: str, pieces: set[str], root_name: str | None) -> str | None:
    parts = [p for p in resolved.split(".") if p]
    if not parts or parts[0] not in pieces:
        # `from <root-package>.core import ...` scanned at that package's own directory: the facts
        # name its modules `core...`, so the piece is the component after the root's name.
        if not (root_name and len(parts) > 1 and parts[0] == root_name and parts[1] in pieces):
            return None
        return parts[1]
    return parts[0]


def _imports_between_pieces(modules: list[Fact], pieces: set[str], root_name: str | None = None) -> tuple[dict[tuple[str, str], list[tuple[Fact, str, int | None]]], list[str]]:
    uses: dict[tuple[str, str], list[tuple[Fact, str, int | None]]] = {}
    not_derived: list[str] = []
    for module in modules:
        name = module["attrs"]["module"]
        if not name:
            continue  # the root's own `__init__.py`: no piece, and its imports are the root package's
        source = top(name)
        is_package = module["path"].endswith("__init__.py")
        for imported, line in _import_sites_of(module):
            resolved = _resolve(name, is_package, imported.strip())
            target = _piece_of(resolved, pieces, root_name) if resolved else None
            if target is None or target == source:
                continue
            site = f"{module['path']}:{line}" if line is not None else f"{module['path']} (línea desconocida)"
            if line is None:
                not_derived.append(f"desconocido: la línea del import de {target} en {module['path']}; los hechos de sldb traen el módulo que importa pero no la línea (pedido a sldb en su inbox)")
            uses.setdefault((source, target), []).append((module, site, line))
    return uses, not_derived


def _dependency_edges(nodes: dict[str, Planned], uses: dict[tuple[str, str], list[tuple[Fact, str, int | None]]]) -> dict[str, Planned]:
    edges: dict[str, Planned] = {}
    for (source, target), sites in sorted(uses.items()):
        src, dst = nodes[f"PieceDoc:{node_name('PieceDoc', source)}"], nodes[f"PieceDoc:{node_name('PieceDoc', target)}"]
        used = list({m["id"]: m for m, _, _ in sites}.values())
        by_site = {site: (m["path"], line) for m, site, line in sites}
        listed = [site for site, _ in sorted(by_site.items(), key=lambda kv: (kv[1][1] is None, kv[1][0], kv[1][1] or 0, kv[0]))]
        name = edge_name(src, RELATION, dst)
        fields = {
            "title": f"{source} {RELATION} {target}", "source_id": src.export_id, "target_id": dst.export_id, "relation_type": RELATION, "condition": "",
            "notes": f"{sentence(RULE, used, derived=False)} Importa en: {'; '.join(listed)}.",
        }
        edges[f"RelationDoc:{name}"] = Planned("RelationDoc", name, fields, "observado", RULE, used, {"sitios": listed})
    return edges


def interpret_dependencies(facts: Facts, root_name: str | None = None) -> tuple[dict[str, Planned], dict[str, Planned], list[str]]:
    modules = [m for m in facts.of_kind("module") if m["path"].endswith(".py") and not _is_test(m["path"])]
    pieces = {top(m["attrs"]["module"]) for m in modules if m["attrs"]["module"]}
    nodes = _piece_nodes(modules, pieces)
    uses, not_derived = _imports_between_pieces(modules, pieces, root_name)
    return nodes, _dependency_edges(nodes, uses), not_derived


def extract_dependencies(root: str | Path, store: str | Path | None = None, paths: list[str] | None = None) -> ExtractionReport:
    """Extract the pieces (top-level Python packages) under `root` and the `depends_on` edges between
    them into `store` (default `<root>/.sldb`); idempotent. An edge whose import was removed is
    deleted if nobody verified it.

    Raises:
        ValueError: A fact's anchor does not match the fact; nothing is written.
    """
    root = Path(root).resolve()
    store_path = Path(store).resolve() if store is not None else root / ".sldb"
    result = code_facts(root, paths)
    nodes, edges, not_derived = interpret_dependencies(Facts(result["facts"]), root.name or None)
    report = write_plan(WritePlanParams(store_path, root, package_pythonpath(), list(nodes.values()), list(edges.values()), list(dict.fromkeys(not_derived)), retire=RELATION))
    report.skipped = [s for s in result.get("skipped", []) if s.endswith(".py")]
    return report

FILE:src/specir/extract/django_drf.py
"""The rules of Django and Django REST Framework over the generic facts of sldb: classes with their
`bases`, decorators with their kwargs, `calls`, assignments and calls of module and class level.

Each rule names the facts it reads. What a rule reads as it stands is `observado` (a class, a
method, a table); what it assembles from several facts is `derivado` (a route from `register` and
`@action`, `handled_by`, `executes`, `governed_by`, `writes`, `persisted_in`, `has_attribute`, `relates_to`). Nothing here is
`inferido` or `declarado`. What the facts do not show is returned as not derived, never invented."""

from __future__ import annotations

from dataclasses import dataclass, field

from specir.extract import sql
from specir.extract.facts import Fact, Facts, last, literal, literal_list
from specir.extract.plan import Planned, bounded_name, edge_name, node_name, sentence, slug

PREDICATE_PREFIXES = ("can_", "is_", "has_", "may_")
CHOICES = ("TextChoices", "IntegerChoices", "Choices")
VERBS = {"get", "post", "put", "patch", "delete", "head", "options"}
ENTITY = "django-model"
STATE = "django-textchoices-state"
TABLE_OF = "django-meta-db-table"
FIELD = "django-model-field"
HAS_ATTRIBUTE = "django-entity-has-attribute"
RELATES = "django-field-relates-entity"
#: The relational Django fields and the cardinality each declares, source entity to target.
RELATIONAL = {"ForeignKey": "many_to_one", "OneToOneField": "one_to_one", "ManyToManyField": "many_to_many"}
ROUTE = "drf-router-register-action"
EXECUTES = "drf-handler-calls-model-method"
GOVERNED = "django-method-calls-predicate"
WRITES = "django-method-calls-save"
TRANSITION = "django-method-assigns-choice"


@dataclass(frozen=True)
class EdgeParams:
    """Los parámetros de una relación (edge) que las reglas pasan a `Plan.edge`."""

    relation: str
    source: Planned
    target: Planned
    rule: str
    facts: list[Fact]
    what: str
    attributes: dict | None = None


@dataclass
class Plan:
    nodes: dict[str, Planned] = field(default_factory=dict)
    edges: dict[str, Planned] = field(default_factory=dict)
    not_derived: list[str] = field(default_factory=list)
    members: dict[str, str] = field(default_factory=dict)

    def node(self, planned: Planned) -> Planned:
        kept = self.nodes.setdefault(planned.export_id, planned)
        kept.facts.extend(f for f in planned.facts if f not in kept.facts)
        return kept

    def edge(self, params: EdgeParams) -> Planned:
        relation, source, target, rule, facts, what, attributes = (params.relation, params.source, params.target,
            params.rule, params.facts, params.what, params.attributes)
        name = edge_name(source, relation, target)
        if attributes and attributes.get("field"):
            # Two relational fields of one entity may point at the same entity: the field distinguishes the edges.
            name = bounded_name(f"{name}--{slug(str(attributes['field']))}")
        used = list(facts)
        fields = {
            "title": f"{source.fields['title']} {relation} {target.fields['title']}", "source_id": source.export_id,
            "target_id": target.export_id, "relation_type": relation, "condition": "",
            "notes": f"{sentence(rule, used, derived=True)} {what}".strip(),
        }
        return self.edges.setdefault(f"RelationDoc:{name}", Planned("RelationDoc", name, fields, "derivado", rule, used, dict(attributes or {})))


def interpret(facts: Facts) -> Plan:
    plan = Plan()
    tables = sql.tables(facts)
    for planned in tables.values():
        plan.node(planned)
    entities = {c["id"]: _entity(plan, facts, c) for c in facts.of_kind("class") if _is_model(facts, c)}
    table_of = {cid: _persist(plan, facts, facts.by_id[cid], entity, tables) for cid, entity in entities.items()}
    for cid, entity in entities.items():
        _states(plan, facts, facts.by_id[cid], entity)
        _attributes(plan, facts, facts.by_id[cid], entity, entities)
    operations = _routes(plan, facts, entities, table_of)
    _policies_writes_transitions(plan, facts, operations, entities, table_of)
    return plan


def _is_model(facts: Facts, cls: Fact) -> bool:
    return any(b in ("models.Model", "Model") for b in facts.bases(cls))


def _entity(plan: Plan, facts: Facts, cls: Fact) -> Planned:
    name = cls["qualified_name"]
    fields = {"title": name, "symbol": name, "description": sentence(ENTITY, [cls], derived=False)}
    return plan.node(Planned("DomainEntityDoc", node_name("DomainEntityDoc", name), fields, "observado", ENTITY, [cls]))


def _table_name(facts: Facts, cls: Fact) -> tuple[str | None, list[Fact]]:
    """The table a Django model is stored in: `Meta.db_table`, else Django's default `<app>_<model>`."""
    meta = facts.member(cls, "Meta", "class")
    declared = facts.member(meta, "db_table", "assignment") if meta else None
    if declared is not None and literal(declared["attrs"].get("value")):
        return literal(declared["attrs"]["value"]), [declared]
    app = cls["attrs"]["module"].split(".")[0]
    return f"{app}_{cls['qualified_name'].lower()}", []


def _persist(plan: Plan, facts: Facts, cls: Fact, entity: Planned, tables: dict[str, Planned]) -> tuple[Planned, list[Fact]] | None:
    table_name, used = _table_name(facts, cls)
    table = tables.get(table_name or "")
    if table is None:
        plan.not_derived.append(f"{entity.export_id} persisted_in: el SQL leído no tiene la tabla {table_name!r} de {cls['qualified_name']}")
        return None
    source = [cls, *used, table.facts[0]]
    plan.edge(EdgeParams("persisted_in", entity, table, TABLE_OF, source, f"La tabla sale de {'Meta.db_table' if used else 'la convención <app>_<modelo> de Django'}."))
    return table, [*used, table.facts[0]]


def _states(plan: Plan, facts: Facts, cls: Fact, entity: Planned) -> None:
    for nested in facts.members(cls, "class"):
        if not any(last(b) in CHOICES for b in facts.bases(nested)):
            continue
        for member in facts.members(nested, "assignment"):
            items = member["attrs"].get("items") or []
            label = literal(items[1]["value"]) if len(items) > 1 else None
            title = label or last(member["qualified_name"])
            used = [nested, member]
            fields = {"title": title, "entity": entity.export_id, "description": sentence(STATE, used, derived=False)}
            state = plan.node(Planned("StateDoc", node_name("StateDoc", member["qualified_name"]), fields, "observado", STATE, used))
            plan.members[state.export_id] = last(member["qualified_name"])


def _relational_target(assignment: Fact, entity: Planned, entities: dict[str, Planned]) -> tuple[Planned | None, str]:
    """The entity a relational field assignment points at, and how the destination is described
    (the written argument, plus sldb's `status`/`via`/`target` when the fact carries them).

    When the fact carries `attrs.django_relation` (sldb's resolved destination) it is authoritative:
    a `resolved` target is the fact id of the model class (a direct or imported reference, `self`)
    or an `'app.Model'` literal (written or read from a `settings.py` via `settings.<NAME>`), and is
    matched to the extracted entity by that id, else by app + model name, else by a model name only
    one extracted entity bears; an `unresolved` destination is never guessed from the written
    argument. Without that fact (older facts) the destination is read as before from the `to` kwarg
    or the first argument: a string literal, `self`, or a bare or qualified model name, and a
    swappable reference (`settings.AUTH_USER_MODEL`) resolves to no extracted entity."""
    relation = assignment.get("attrs", {}).get("django_relation")
    if isinstance(relation, dict):
        return _resolved_relational_target(relation, entity, entities)
    return _written_relational_target(assignment, entity, entities)


def _resolved_relational_target(relation: dict, entity: Planned, entities: dict[str, Planned]) -> tuple[Planned | None, str]:
    status, via, target_name = relation.get("status"), relation.get("via"), relation.get("target")
    source = relation.get("source") or "<sin destino>"
    described = f"{source} (status={status}, via={via}, target={target_name})"
    if status == "unresolved" or not target_name:
        return None, described
    if via == "self":
        return entity, described
    if target_name in entities:
        return entities[target_name], described
    by_app = [candidate for cid, candidate in entities.items()
              if last(candidate.fields.get("symbol") or "") == last(target_name) and cid.split(".")[0] == target_name.split(".")[0]]
    if len(by_app) == 1:
        return by_app[0], described
    by_name = [candidate for candidate in entities.values() if last(candidate.fields.get("symbol") or "") == last(target_name)]
    return (by_name[0], described) if len(by_name) == 1 else (None, described)


def _written_relational_target(assignment: Fact, entity: Planned, entities: dict[str, Planned]) -> tuple[Planned | None, str]:
    call = assignment.get("attrs", {}).get("call") or {}
    raw = (call.get("kwargs") or {}).get("to") or ((call.get("args") or [None])[0])
    if raw is None:
        return None, "<sin destino>"
    if raw == "self" or literal(raw) == "self":
        return entity, raw
    written = literal(raw) or raw
    if written.startswith("settings."):
        return None, raw
    for candidate in entities.values():
        if candidate.fields.get("symbol") in (written, last(written)) or last(candidate.fields.get("symbol") or "") == last(written):
            return candidate, raw
    return None, raw


def _attributes(plan: Plan, facts: Facts, cls: Fact, entity: Planned, entities: dict[str, Planned]) -> None:
    """One `EntityAttributeDoc` per model field assignment (a class-level assignment whose
    call is a `*Field`, or `ForeignKey`), linked by `has_attribute`; a relational field (`ForeignKey`,
    `OneToOneField`, `ManyToManyField`) also links its entity to the target entity by
    `relates_to`, the edge carrying the field and the cardinality the field class declares.
    A relational destination the facts do not resolve to an extracted entity is reported as
    not derived, never invented. `TableDoc.columns` (the SQL view) is not read here."""
    for assignment in facts.members(cls, "assignment"):
        call = assignment.get("attrs", {}).get("call") or {}
        field_type = last(call.get("func") or "")
        if not (field_type.endswith("Field") or field_type in RELATIONAL):
            continue
        fields = {"title": assignment["qualified_name"], "entity": entity.export_id, "field_type": field_type,
                  "description": sentence(FIELD, [assignment], derived=False)}
        attribute = plan.node(Planned("EntityAttributeDoc", node_name("EntityAttributeDoc", assignment["qualified_name"]), fields, "observado", FIELD, [assignment]))
        plan.edge(EdgeParams("has_attribute", entity, attribute, HAS_ATTRIBUTE, [assignment], f"El modelo declara el campo {assignment['qualified_name']} como {field_type}."))
        if field_type not in RELATIONAL:
            continue
        target, written = _relational_target(assignment, entity, entities)
        if target is None:
            plan.not_derived.append(
                f"{entity.export_id} relates_to: el campo relacional {assignment['qualified_name']} apunta a {written}, "
                f"que no es una entidad extraída de los facts; sin destino resuelto a una entidad extraída "
                f"la relación no se deriva y no se inventa.")
            continue
        plan.edge(EdgeParams("relates_to", entity, target, RELATES, [assignment],
                  f"El campo {assignment['qualified_name']} ({field_type}) apunta a {target.fields['title']}.",
                  {"field": assignment["qualified_name"], "cardinality": RELATIONAL[field_type]}))


# -- routes: urlpatterns, router.register, @action ------------------------------------------------

def _prefixes(facts: Facts, module: str, seen: tuple[str, ...] = ()) -> list[tuple[str, list[Fact]]]:
    """The URL prefixes `module` is mounted under by `path(prefix, include('<module>'))` in the
    `urlpatterns` of other modules (with the facts they come from); `[("", [])]` for a root module."""
    mounts: list[tuple[str, list[Fact]]] = []
    for fact in facts.of_kind("assignment"):
        if fact["qualified_name"] != "urlpatterns" or fact["attrs"]["module"] in seen:
            continue
        for item in fact["attrs"].get("items") or []:
            args = item.get("args") or []
            if item.get("func", "").endswith("path") and len(args) > 1 and args[1] in (f"include('{module}')", f'include("{module}")'):
                for above, used in _prefixes(facts, fact["attrs"]["module"], (*seen, module)):
                    mounts.append((join(above, literal(args[0]) or ""), [*used, fact]))
    return mounts or [("", [])]


def join(*parts: str) -> str:
    return "/".join(p.strip("/") for p in parts if p.strip("/"))


def _router(facts: Facts, register: Fact) -> tuple[Fact | None, list[Fact]]:
    """The router variable of `<router>.register(...)`, the `<router>.urls` assignment of its
    module that exposes it, and the router's own assignment (for `trailing_slash`)."""
    var = register["attrs"]["call"]["func"].rsplit(".", 1)[0]
    module = register["attrs"]["module"]
    router = next((f for f in facts.of_kind("assignment") if f["qualified_name"] == var and f["attrs"]["module"] == module and f["attrs"].get("call")), None)
    exposed = [f for f in facts.of_kind("assignment") if f["qualified_name"] == "urlpatterns" and f["attrs"]["module"] == module and _mentions(f, f"{var}.urls")]
    return router, exposed


def _mentions(patterns: Fact, text: str) -> bool:
    attrs = patterns["attrs"]
    return attrs.get("value") == text or any(text in a for i in attrs.get("items") or [] for a in i.get("args") or [])


def _viewset(facts: Facts, name: str, module: str) -> Fact | None:
    imported = facts.by_id.get(module, {}).get("attrs", {}).get("imports", [])
    found = [c for c in facts.classes(name) if any(last(b).endswith("ViewSet") for b in facts.bases(c))]
    near = [c for c in found if c["attrs"]["module"] in imported]
    return (near or found)[0] if len(near or found) == 1 else None


def _action(method: Fact) -> dict | None:
    return next((d for d in method["attrs"].get("decorators") or [] if last(d["name"]) == "action"), None)


def _model_of(facts: Facts, viewset: Fact, entities: dict[str, Planned]) -> tuple[Fact, list[Fact]] | None:
    """The model class a viewset serves: the `X` of `queryset = X.objects...`, else the
    `Meta.model` of its `serializer_class`."""
    by_name = {e.fields["symbol"]: cid for cid, e in entities.items()}
    queryset = facts.member(viewset, "queryset", "assignment")
    func = (queryset["attrs"].get("call") or {}).get("func", "") if queryset else ""
    if func.split(".")[0] in by_name and ".objects" in func:
        return facts.by_id[by_name[func.split(".")[0]]], [queryset]
    serializer = facts.member(viewset, "serializer_class", "assignment")
    named = serializer["attrs"].get("value") if serializer else None
    for cls in facts.classes(named) if named else []:
        meta = facts.member(cls, "Meta", "class")
        model = facts.member(meta, "model", "assignment") if meta else None
        if model and model["attrs"].get("value") in by_name:
            return facts.by_id[by_name[model["attrs"]["value"]]], [serializer, cls, meta, model]
    return None


def _routes(plan: Plan, facts: Facts, entities: dict[str, Planned], table_of: dict) -> list[tuple[Planned, Fact, Fact]]:
    """ApiOperationDoc, HandlerDoc, DomainOperationDoc and `handled_by`/`executes` of each
    `@action` of each viewset registered on a router; the domain operations found, with their entity."""
    operations: list[tuple[Planned, Fact, Fact]] = []
    for register in facts.of_kind("call"):
        call = register["attrs"].get("call") or {}
        args = call.get("args") or []
        if not call.get("func", "").endswith(".register") or len(args) < 2 or literal(args[0]) is None:
            continue
        viewset = _viewset(facts, args[1], register["attrs"]["module"])
        router, exposed = _router(facts, register)
        if viewset is None:
            plan.not_derived.append(f"{register['path']}:{register['span']['start_line']} register({args[1]}): no hay un viewset único con ese nombre entre los facts")
            continue
        if router is None or not exposed:
            plan.not_derived.append(f"{viewset['qualified_name']}: ningún urlpatterns del módulo expone el router de {register['path']}:{register['span']['start_line']}")
            continue
        slash = "" if (router["attrs"]["call"].get("kwargs") or {}).get("trailing_slash") == "False" else "/"
        model = _model_of(facts, viewset, entities)
        plan.not_derived.append(f"{viewset['qualified_name']}: rutas CRUD heredadas de {', '.join(facts.bases(viewset))}: sin método handler en los facts")
        for method in facts.members(viewset, "method"):
            action = _action(method)
            if action is None:
                continue
            for prefix, mount in _prefixes(facts, register["attrs"]["module"]):
                operations += _action_routes(_ActionRouteParams(plan, facts, viewset, method, action, register, router, exposed, mount, prefix, slash, model, entities))
    return operations


@dataclass(frozen=True)
class _ActionRouteParams:
    """Todo lo que una ruta de `@action` necesita de su register, router y viewset."""

    plan: Plan
    facts: Facts
    viewset: Fact
    method: Fact
    action: dict
    register: Fact
    router: Fact
    exposed: list
    mount: list
    prefix: str
    slash: str
    model: tuple | None
    entities: dict


def _action_routes(params: _ActionRouteParams):
    plan, facts, method, action, register, router, exposed, mount, prefix, slash, model, entities = (
        params.plan, params.facts, params.method, params.action, params.register, params.router,
        params.exposed, params.mount, params.prefix, params.slash, params.model, params.entities)
    kwargs = action.get("kwargs") or {}
    verbs = [v.upper() for v in (literal_list(kwargs.get("methods")) or ["get"]) if v.lower() in VERBS]
    detail = kwargs.get("detail") == "True"
    segment = literal(kwargs.get("url_path")) or last(method["qualified_name"])
    route = "/" + join(prefix, literal(register["attrs"]["call"]["args"][0]), "{id}" if detail else "", segment) + slash
    handler_facts = [method]
    handler = plan.node(Planned("HandlerDoc", node_name("HandlerDoc", method["qualified_name"]), {
        "title": method["qualified_name"], "framework": "django-rest-framework", "symbol": method["qualified_name"],
        "description": sentence("drf-viewset-method", handler_facts, derived=False)}, "observado", "drf-viewset-method", handler_facts))
    sources = [register, router, *exposed, *mount, method]
    found: list = []
    for verb in verbs:
        title = f"{verb} {route}"
        fields = {"title": title, "method": verb, "route": route, "description": sentence(ROUTE, sources, derived=True)}
        api = plan.node(Planned("ApiOperationDoc", node_name("ApiOperationDoc", title), fields, "derivado", ROUTE, sources))
        plan.edge(EdgeParams("handled_by", api, handler, ROUTE, [register, method], ""))
    if model is not None:
        found = _executes(_ExecutesParams(plan, facts, method, handler, model, entities))
    return found


@dataclass(frozen=True)
class _ExecutesParams:
    plan: Plan
    facts: Facts
    method: Fact
    handler: Planned
    model: tuple
    entities: dict


def _executes(params: _ExecutesParams):
    plan, facts, method, handler, model = params.plan, params.facts, params.method, params.handler, params.model
    cls, served = model
    found = []
    for call in method["attrs"].get("calls") or []:
        owner, _, name = call["name"].rpartition(".")
        target = facts.member(cls, name, "method") if owner and "." not in owner and owner not in ("self", "cls") else None
        if target is None:
            continue
        fields = {"title": target["qualified_name"], "symbol": target["qualified_name"], "description": sentence("django-model-method", [target], derived=False)}
        operation = plan.node(Planned("DomainOperationDoc", node_name("DomainOperationDoc", target["qualified_name"]), fields, "observado", "django-model-method", [target]))
        plan.edge(EdgeParams("executes", handler, operation, EXECUTES, [method, *served, target], f"La llamada {call['name']} (línea {call['line']}) es a un método del modelo servido por el viewset."))
        found.append((operation, target, cls))
    return found


def _policies_writes_transitions(plan: Plan, facts: Facts, operations: list, entities: dict, table_of: dict) -> None:
    done: set[str] = set()
    for operation, method, cls in operations:
        if operation.export_id in done:
            continue
        done.add(operation.export_id)
        module = method["attrs"]["module"]
        for call in method["attrs"].get("calls") or []:
            if "." not in call["name"]:
                if call["name"].startswith(PREDICATE_PREFIXES):
                    for function in facts.functions(module, call["name"]):
                        _policy(plan, operation, method, function, call)
                else:
                    _unfiltered(_UnfilteredParams(plan, facts, operation, method, module, call))
            if call["name"] in ("self.save", "self.delete") and table_of.get(cls["id"]):
                table, used = table_of[cls["id"]]
                plan.edge(EdgeParams("writes", operation, table, WRITES, [method, *used], f"La llamada {call['name']} (línea {call['line']}) escribe en la tabla del modelo."))
        _transitions(_TransitionsParams(plan, facts, operation, method, cls, entities))


@dataclass(frozen=True)
class _UnfilteredParams:
    plan: Plan
    facts: Facts
    operation: Planned
    method: Fact
    module: str
    call: dict


def _unfiltered(params: _UnfilteredParams) -> None:
    """A call to a module function of the analyzed tree (this module or one it imports) that the
    predicate-prefix convention does not take as a policy is reported, never dropped in silence."""
    plan, facts, operation, method, module, call = params.plan, params.facts, params.operation, params.method, params.module, params.call
    imported = facts.by_id.get(module, {}).get("attrs", {}).get("imports", [])
    for function in [f for m in (module, *imported) for f in facts.functions(m, call["name"])]:
        note = (f"{operation.export_id} governed_by: llamada a función del proyecto sin señal de política: {call['name']} "
                f"({function['path']}:{function['span']['start_line']}, llamada en {method['qualified_name']} línea {call['line']}); "
                f"solo se toman como política las funciones con prefijo {'/'.join(PREDICATE_PREFIXES)}")
        if note not in plan.not_derived:
            plan.not_derived.append(note)


def _policy(plan: Plan, operation: Planned, method: Fact, function: Fact, call: dict) -> None:
    statement = function.get("doc") or None
    fields = {
        "title": function["qualified_name"], "statement": statement,
        "description": sentence("django-predicate-function", [function], derived=False),
    }
    if statement is None:
        fields["desconocidos"] = {"statement": "la función no tiene docstring"}
    policy = plan.node(Planned("PolicyDoc", node_name("PolicyDoc", function["qualified_name"]), fields, "observado", "django-predicate-function", [function]))
    what = (f"La llamada {call['name']} (línea {call['line']}) es a una función predicado por la convención de specIR de que un nombre con prefijo {'/'.join(PREDICATE_PREFIXES)} "
            "es un predicado de política (no es un fact del código); "
            "los facts no dan la condición que decide el raise, así que la regla usa solo la llamada.")
    plan.edge(EdgeParams("governed_by", operation, policy, GOVERNED, [method, function], what))


@dataclass(frozen=True)
class _TransitionsParams:
    plan: Plan
    facts: Facts
    operation: Planned
    method: Fact
    cls: Fact
    entities: dict


def _transitions(params: _TransitionsParams) -> None:
    """`transitions` only when a fact shows the operation assigning a member of the entity's choices;
    the facts of assignment are of module and class level, so a body assignment is not one."""
    plan, facts, operation, method, cls, entities = params.plan, params.facts, params.operation, params.method, params.cls, params.entities
    entity = entities[cls["id"]]
    states = [n for n in plan.nodes.values() if n.model == "StateDoc" and n.fields["entity"] == entity.export_id]
    shown = list(facts.members(method, "assignment"))
    if not states:
        return
    reached = [(f, s) for f in shown for s in states if (f["attrs"].get("value") or "").endswith(f".{plan.members[s.export_id]}")]
    if not reached:
        plan.not_derived.append(f"{operation.export_id} transitions: ningún fact de assignment dentro de {method['qualified_name']} muestra el estado al que pasa ({', '.join(s.fields['title'] for s in states)})")
        return
    for fact, state in reached:
        plan.edge(EdgeParams("transitions", operation, state, TRANSITION, [method, fact], ""))

FILE:src/specir/extract/openapi.py
"""The operations of an OpenAPI document into a store: an `ApiOperationDoc` per path and method,
with its service, permission and the address of its schemas, `owned_by` the service's `PieceDoc`.

The document may be a snapshot that nests it under a key (`openapi`). What is written is
`derivado` and `sin_verificar`: verifying that the operation works is the product's check, which
writes `verificacion`, `verificado_por` and `evidencia`; extracting again keeps them while the
extracted fields do not change."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import sldb.api as api

from specir.extract.plan import node_name
from specir.install import package_pythonpath

_METHODS = ("get", "put", "post", "delete", "patch")
_DIRECTORY = "specir/openapi"


def _document(path: Path) -> tuple[dict[str, Any], str]:
    """(the OpenAPI object, the pointer to it inside the file)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if "paths" in data:
        return data, ""
    for key, value in data.items():
        if isinstance(value, dict) and "paths" in value:
            return value, f"/{key}"
    raise ValueError(f"{path} holds no OpenAPI document (no 'paths')")


def _schema_address(file: str, pointer: str, content: dict[str, Any] | None) -> str | None:
    reference = ((content or {}).get("content", {}).get("application/json", {}).get("schema") or {}).get("$ref")
    return f"{file}#{pointer}{reference.removeprefix('#')}" if reference else None


def _lookup(operation: dict[str, Any], key: str) -> Any:
    node: Any = operation
    for part in key.split("."):
        node = node.get(part) if isinstance(node, dict) else None
    return node


def _operations(data: dict[str, Any], file: str, pointer: str, service: str, version: str, permission_key: str) -> dict[str, dict[str, Any]]:
    found = {}
    for route, methods in data["paths"].items():
        for method, operation in methods.items():
            if method not in _METHODS:
                continue
            name = operation.get("operationId") or f"{method} {route}"
            success = next((r for code, r in sorted(operation.get("responses", {}).items()) if code.startswith("2")), None)
            fields = {
                "title": operation.get("summary") or name, "method": method.upper(), "route": route, "service": service,
                "version": version, "operation": name, "permission": _lookup(operation, permission_key),
                "request_schema": _schema_address(file, pointer, operation.get("requestBody")),
                "response_schema": _schema_address(file, pointer, success),
            }
            found[node_name("ApiOperationDoc", f"{service}.{name}")] = {k: v for k, v in fields.items() if v is not None}
    return found


def _create(model: str, name: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {"action": "create", "model": model, "id": name, "path": f"{_DIRECTORY}/{name}.md", "payload": payload}


def _new(title_payload: dict[str, Any]) -> dict[str, Any]:
    return {"origen": "derivado", "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", "description": "", **title_payload}


def _changes(existing: dict[str, Any], operations: dict[str, dict[str, Any]], piece: str, service: str) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    report: dict[str, list[str]] = {"created": [], "updated": [], "unchanged": []}
    changes = []
    piece_address = f"PieceDoc:{piece}"
    if piece_address not in existing:
        changes.append(_create("PieceDoc", piece, _new({"title": service, "kind": "service"})))
    for name, fields in sorted(operations.items()):
        export_id = f"ApiOperationDoc:{name}"
        current = existing.get(export_id)
        if current is None:
            changes.append(_create("ApiOperationDoc", name, _new(fields)))
            changes.append(_create("RelationDoc", f"edge-{name}-owned-by", {
                "title": f"{name} owned_by {piece}", "source_id": export_id, "target_id": piece_address, "relation_type": "owned_by",
                "attributes": {"origen": "derivado", "verificacion": "sin_verificar"}, "description": "", "notes": ""}))
            report["created"].append(export_id)
        elif any(current.get(k) != v for k, v in fields.items()):
            stale = {"verificacion": "sin_verificar", "verificado_por": "", "evidencia": ""}
            changes.append({"action": "update", "id": export_id, "payload": {**current, **fields, **stale}})
            report["updated"].append(export_id)
        else:
            report["unchanged"].append(export_id)
    return changes, report


def extract_openapi(root: str | Path, file: str, service: str, version: str, store: str | Path | None = None,
                    permission_key: str = "x-permission") -> dict[str, list[str]]:
    """`{created, updated, unchanged}` export ids (`Model:name`). `file` is relative to `root`; `permission_key`
    is the dotted key of an operation that holds its permission."""
    base = Path(root)
    target = Path(store) if store else base / ".sldb"
    data, pointer = _document(base / file)
    existing = {f"{d.model_name}:{d.name}": d.payload for d in api.load_runtime_documents(target, package_pythonpath())}
    operations = _operations(data, file, pointer, service, version, permission_key)
    changes, report = _changes(existing, operations, node_name("PieceDoc", service), service)
    if changes:
        api.apply_batch(target, changes, pythonpath=package_pythonpath())
    return report

FILE:src/specir/extract/plan.py
"""What the rules of specIR plan to write: nodes and edges, each with the rule that made it and
the facts it stands on (the facts are anchored when the plan is written, `write.py`)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any


#: Where a planned document lands in the store's project, relative to its root.
DOCUMENT_DIR = "specir/extracted"
ANCHOR_DIR = "specir/anchors"

#: Name prefix by model: document names are unique in a store whatever their model.
PREFIXES = {
    "ApiOperationDoc": "api", "ApiFieldDoc": "field", "HandlerDoc": "handler", "DomainOperationDoc": "op", "PolicyDoc": "policy",
    "StateDoc": "state", "InterfaceScreenDoc": "screen", "InterfaceControlDoc": "control", "InterfaceActionDoc": "action", "DomainEntityDoc": "entity", "EntityAttributeDoc": "attribute", "TableDoc": "table", "RelationDoc": "edge", "PieceDoc": "piece",
}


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
        return f"{self.model}:{self.name}"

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
            return {**self.fields, "attributes": attributes}
        return {"origen": self.origen, "verificacion": "sin_verificar", "verificado_por": "", "evidencia": "", **self.fields}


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

FILE:src/specir/extract/routes.py
"""The API operations of a backend that is not DRF, from a table of routes declared in YAML.

    routes:
      - {method: POST, route: /api/save, title: optional}

Each entry becomes an ApiOperationDoc with origen `declarado` and no facts (nothing anchors it), so
`extract_frontend` can link the `invokes` of the frontend to it. The only writer of `declarado` in the extractor."""

from __future__ import annotations

from pathlib import Path

import sldb.api as api
import yaml

from specir.extract.plan import Planned, node_name
from specir.extract.write import ExtractionReport, WritePlanParams, write_plan
from specir.install import package_pythonpath

METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
RULE = "routes-yaml"


def read_routes(yaml_path: str | Path) -> list[Planned]:
    """The declared routes as Planned ApiOperationDoc. `ValueError` naming the entry that is not valid."""
    path = Path(yaml_path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise ValueError(f"{path}: cannot read the routes table: {error}") from error
    entries = data.get("routes") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise ValueError(f"{path}: the table needs a 'routes' list")
    planned: dict[str, Planned] = {}
    for index, entry in enumerate(entries, 1):
        label = f"{path} routes[{index}] {entry!r}"
        if not isinstance(entry, dict):
            raise ValueError(f"{label}: an entry must be a mapping with method and route")
        method, route, title = entry.get("method"), entry.get("route"), entry.get("title")
        if not isinstance(method, str) or method not in METHODS:
            raise ValueError(f"{label}: method {method!r} is not one of {', '.join(METHODS)} (uppercase)")
        if not isinstance(route, str) or not route.startswith("/"):
            raise ValueError(f"{label}: route {route!r} must be a string starting with '/'")
        if title is not None and not isinstance(title, str):
            raise ValueError(f"{label}: title must be a string")
        title = title or f"{method} {route}"
        name = node_name("ApiOperationDoc", title)
        if name in planned:
            raise ValueError(f"{label}: duplicates the entry that already makes {name}")
        description = f"Declarado en la tabla de rutas {path.name}: {method} {route}."
        planned[name] = Planned("ApiOperationDoc", name, {"title": title, "method": method, "route": route, "description": description}, "declarado", RULE)
    return list(planned.values())


def extract_routes(yaml_path: str | Path, store: str | Path) -> ExtractionReport:
    """Write one ApiOperationDoc (origen `declarado`) per route of the YAML into `store`; idempotent.
    Declared operations that left the table are listed in `stale_declared`, never deleted.

    Raises:
        ValueError: An entry is not valid, or its name is already an ApiOperationDoc of another origen
            (DRF derives the same `METHOD route` names); nothing is written.
    """
    store_path = Path(store).resolve()
    nodes = read_routes(yaml_path)
    held = {d.name: d for d in api.load_runtime_documents(store_path, package_pythonpath()) if d.model_name == "ApiOperationDoc"}
    for node in nodes:
        old = held.get(node.name)
        if old is not None and old.payload.get("origen") != "declarado":
            raise ValueError(f"{node.export_id} ({node.fields['title']}): already exists with origen {old.payload.get('origen')!r}; nothing written")
    report = write_plan(WritePlanParams(store_path, store_path.parent, package_pythonpath(), nodes, [], []))
    wanted = {n.name for n in nodes}
    report.stale_declared = [f"ApiOperationDoc:{n}" for n, d in sorted(held.items()) if d.payload.get("origen") == "declarado" and n not in wanted]
    return report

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
    export_id = f"{key[0]}:{key[1]}"
    if not (params.retire and key[0] == "RelationDoc" and export_id not in params.planned_ids and old.payload.get("relation_type") == params.retire):
        return False
    edge = old.payload.get("attributes") or {}
    if edge.get("origen") == "observado" and edge.get("verificacion") == UNVERIFIED:
        params.changes.append({"action": "delete", "id": key[1]})
        params.report.retired.append(export_id)
        return True
    return False


def _flag_moved_legacy(key: tuple[str, str], old: Any, params: _ScanParams) -> None:
    export_id = f"{key[0]}:{key[1]}"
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

FILE:src/specir/extract/control_check.py
"""Checking the controls of a store against the page they render on, with Playwright.

`check_controls(store, url)` opens `url` in headless Chromium, looks up every
`InterfaceControlDoc` that carries a locator (`test_id`, or `accessible_name` narrowed by
its `role`) and writes the outcome into the control's verification fields: `verificado`
when the page has it, `refutado` when it does not, both with `verificado_por`
`check:playwright-control-locator` and the lookup as `evidencia`. A control without a
locator is not looked up and is not touched.

Playwright is an optional extra (`specir[playwright]`); without it the check raises
`ImportError` naming it, and nothing is written.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sldb.api import normalize_address
import sldb.api as api

from specir.extract.control_locator import describe_locator, has_locator, locator_counts
from specir.install import package_pythonpath

#: Who verified a control when the Playwright check found (or missed) it on the page.
CHECKER = "check:playwright-control-locator"


@dataclass
class ControlCheckReport:
    """The outcome of a Playwright check: export ids verified, refuted and left alone
    (no locator), and the page they were looked up on."""

    url: str = ""
    verified: list[str] = field(default_factory=list)
    refuted: list[str] = field(default_factory=list)
    without_locator: list[str] = field(default_factory=list)

    @property
    def with_locator(self) -> int:
        return len(self.verified) + len(self.refuted)


def playwright_locator(page: Any, fields: dict[str, Any]) -> Any:
    """The Playwright locator of a control: `get_by_test_id` when it has one, else
    `get_by_role(role, name=accessible_name)` when it has a role, else the accessible
    name as an `aria-label`/`title` attribute lookup."""
    if fields.get("test_id"):
        return page.get_by_test_id(fields["test_id"])
    name = fields.get("accessible_name")
    if fields.get("role"):
        return page.get_by_role(fields["role"], name=name)
    return page.locator(f'[aria-label="{name}"], [title="{name}"]')


def _found(page: Any, fields: dict[str, Any], timeout_ms: int) -> bool:
    """Whether the page has the control. Running out of time is not an answer, so the page is
    looked at once more; any other failure (a closed page, a dead browser) is raised, because
    a page nobody could look at refutes nothing."""
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    locator = playwright_locator(page, fields)
    try:
        locator.first.wait_for(state="attached", timeout=timeout_ms)
    except PlaywrightTimeout:
        pass
    return locator.count() > 0


def _substitute(name: str) -> str:
    return name.replace("\\", "\\\\").replace('"', '\\"')


def evaluate_page(page: Any, controls: list[tuple[str, dict[str, Any]]], timeout_ms: int = 2000) -> dict[str, bool]:
    """{export_id: found} of the given (export_id, payload) controls on an open page."""
    # Attribute values with a double quote would break the CSS fallback selector; escape them.
    out = {}
    for export_id, fields in controls:
        safe = dict(fields)
        if safe.get("accessible_name") and not safe.get("test_id") and not safe.get("role"):
            safe["accessible_name"] = _substitute(safe["accessible_name"])
        out[export_id] = _found(page, safe, timeout_ms)
    return out


def store_locator_counts(store: str | Path, pythonpath: str | None = None) -> tuple[int, int]:
    """(with, without) a locator among the InterfaceControlDoc of a store."""
    docs = api.load_runtime_documents(Path(store), pythonpath or package_pythonpath())
    return locator_counts([d.payload for d in docs if d.model_name == "InterfaceControlDoc"])


def check_controls(store: str | Path, url: str, pythonpath: str | None = None, timeout_ms: int = 2000) -> ControlCheckReport:
    """Open `url` in headless Chromium, look up each control of `store` that has a locator
    and write `verificado`/`refutado` (with this checker and the lookup as evidence) into
    the ones looked up. Controls without a locator are reported and left untouched."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise ImportError("el chequeo de controles necesita Playwright: instala specir[playwright]") from error
    store_path = Path(store)
    pythonpath = pythonpath or package_pythonpath()
    controls = [(d.name, d.payload) for d in api.load_runtime_documents(store_path, pythonpath) if d.model_name == "InterfaceControlDoc"]
    report = ControlCheckReport(url=url)
    looked: list[tuple[str, dict[str, Any]]] = []
    for name, payload in controls:
        export_id = f"InterfaceControlDoc:{name}"
        if has_locator(payload):
            looked.append((export_id, payload))
        else:
            report.without_locator.append(export_id)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(url, wait_until="domcontentloaded")
            found = evaluate_page(page, looked, timeout_ms)
        finally:
            browser.close()
    changes = []
    for export_id, payload in looked:
        name = normalize_address(export_id).document
        hit = found[export_id]
        (report.verified if hit else report.refuted).append(export_id)
        updated = {
            **payload,
            "verificacion": "verificado" if hit else "refutado",
            "verificado_por": CHECKER,
            "evidencia": f"Playwright (chromium headless) en {url}: {describe_locator(payload)} -> {'encontrado' if hit else 'no encontrado'}",
        }
        changes.append({"action": "update", "id": name, "payload": updated})
    if changes:
        api.apply_batch(store_path, changes, pythonpath)
    return report

FILE:src/specir/install.py
"""Install specIR's domain types in an SLDB store, as a package of sldb.

`package_declaration()` is the whole contribution as data (a `sldb.api.PackageDeclaration`,
the contract of sldb's `docs/architecture/packages.md`): specIR's domain models and the SLDB
models its data needs, and seeds for its relation
types, rules and views (`specir/data/*.yaml`, `managed` document seeds a store keeps as its
own editable copy) and for its twelve notations (`specir/data/notations/*.yml`: the layers
notation, one glyph per domain type, the eight UML notations it owns, `ifml`, `orca` and the
BPMN notation over activity specs), loaded and validated by SLDB's loader and seeded with the
payloads SLDB's `sync_notation` writes (`sldb.api`): one `NotationDoc`, its
`GlyphDoc` and `LinkDoc` documents and the `RelationTypeDoc` of its relations. The diagram
spec classes stay in SLDB (see `sldb.api`): SLDB's own `load_spec`/
`validate_spec` union is bound to them, so specIR only re-exports them.

SLDB's builtin relation types are sldb's own: `install_package` seeds them itself
(`init_relations` after the build, reported in `relation_types_seeded`), so this package
never declares them as predicates or seeds and never imports
`sldb.models.builtin_relation_types`. Where a notation declares a builtin relation
(`contains`, `references`) its `if_missing` notation seed creates the file in the build
and `init_relations` then refreshes it to sldb's builtin payload, so a store installed
by `sldb stores install-package specir` has the same documents as one installed by
`specir install` (both go through `install_package`).

`specir.plugin:PLUGIN` exposes this declaration and the MCP extension under the `sldb.plugins`
entry point, and `install()` below is a thin adapter over `sldb.api.install_package`: same
store, same documents, same report counts as the installer it replaces. Nothing here
validates, renders or tracks a document: SLDB does. Running it twice changes nothing the
second time.

    python -m specir.install --store PATH/.sldb
    sldb stores install-package specir --store PATH --apply
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

import sldb.api as api
import yaml

from sldb.api import glyph_payload, link_payload, notation_payload, palette_payload, relation_type_payload
from sldb.api import NOTATION_MODEL_REFS, NOTATIONS_DIR, PALETTES_DIR
from sldb.api import RELATION_TYPES_DIR as NOTATION_RELATION_TYPES_DIR

from specir.models.catalog_composition import CatalogCompositionDoc, GRAPH_VIEW, SELECTED_NODE, TEXT_VIEW, categories_from_items
from specir.models import DOMAIN_MODELS
from specir.own_notations import notations_dir, notation_paths
from specir.visual.notation_style import load_notation, notation_palette

#: Where the seeds land in the store's project, relative to its root.
RELATION_TYPES_DIR = "specir/relation-types"
RULES_DIR = "specir/rules"
VIEWS_DIR = "specir/views"
CATALOG_COMPOSITION_PATH = "specir/catalog-composition.md"

#: SLDB's own models specIR's data needs, by name and model ref.
SLDB_MODELS = {
    "RuleDoc": "sldb.models.rule_doc:RuleDoc",
    "ViewDoc": "sldb.models.notation_models:ViewDoc",
    # The owned notations (`specir-layers`, `ifml`, `orca`, `bpmn` and the eight UML ones) are seeded as NotationDoc/GlyphDoc/LinkDoc documents.
    **{name: NOTATION_MODEL_REFS[name] for name in ("NotationDoc", "GlyphDoc", "LinkDoc", "PaletteDoc")},
    # The acceptance test of a capability is one of deskops's materializations (`accepted_by`).
    "MaterializationContractDoc": "deskops.models:MaterializationContractDoc",
}

#: The path that class had while deskops kept its models in `deskops.core` (until R8, 2026-12-17):
#: stores declared then still name it.
OLD_MATERIALIZATION_REF = "deskops.core.models:MaterializationContractDoc"


def package_pythonpath() -> str:
    """The directory `specir` is imported from: what SLDB needs to import the model classes."""
    return str(Path(__file__).resolve().parents[1])


def model_ref(model: type) -> str:
    return f"{model.__module__}:{model.__name__}"


def _data(name: str) -> list[dict[str, Any]]:
    return yaml.safe_load(resources.files("specir").joinpath("data", name).read_text(encoding="utf-8"))


def relation_type_seeds() -> list[api.Seed]:
    """One managed document seed per relation type of `relation_types.yaml`."""
    seeds = []
    for spec in _data("relation_types.yaml"):
        payload = {"direction": "directed", "condition": "", **spec}
        name = f"type-{spec['name']}"
        seeds.append(api.Seed(path=f"{RELATION_TYPES_DIR}/{name}.md", mode="managed", document={"model": "RelationTypeDoc", "name": name, "payload": payload}, track=True))
    return seeds


def rule_seeds() -> list[api.Seed]:
    """One managed document seed per rule of `rules.yaml`."""
    seeds = []
    for spec in _data("rules.yaml"):
        name = spec["name"]
        payload = {"where": "", "message": "", **{k: v for k, v in spec.items() if k != "name"}}
        seeds.append(api.Seed(path=f"{RULES_DIR}/{name}.md", mode="managed", document={"model": "RuleDoc", "name": name, "payload": payload}, track=True))
    return seeds


def view_seeds() -> list[api.Seed]:
    """One managed document seed per view of `views.yaml` (the view's name is also its payload's `name`)."""
    return [api.Seed(path=f"{VIEWS_DIR}/{spec['name']}.md", mode="managed", document={"model": "ViewDoc", "name": spec["name"], "payload": spec}, track=True) for spec in _data("views.yaml")]


def catalog_composition_seed() -> api.Seed:
    """The catalog screen's composition as a managed `CatalogCompositionDoc` seed.

    The catalog data specIR already has at install time is its twelve owned notations, one
    diagram each, grouped by `diagram_type` (their category) with the same grouping the catalog
    applies to its items (`categories_from_items`). The panels name surface's existing views
    (`diagram`, `source`); the text panel binds to the selected node."""
    items = [
        {"id": notation.name, "title": notation.title, "category": notation.diagram_type, "diagram_type": notation.diagram_type}
        for notation in owned_notations()
    ]
    composition = CatalogCompositionDoc(
        title="Catalog",
        categories=categories_from_items(items),
        graph_editor={"view": GRAPH_VIEW, "binds_to": "selected_diagram"},
        text_editor={"view": TEXT_VIEW, "binds_to": SELECTED_NODE},
        description="Catalog screen composition: categories and diagrams, the graph editor and the text editor of the selected node.",
    )
    return api.Seed(
        path=CATALOG_COMPOSITION_PATH, mode="managed",
        document={"model": "CatalogCompositionDoc", "name": "catalog-composition", "payload": composition.model_dump(mode="json")},
        track=True,
    )


def owned_notations():
    """The owned notations, loaded and validated by SLDB's loader."""
    return [load_notation(path) for path in notation_paths()]


def layers_notation_path() -> Path:
    """The path of the layers notation specIR distributes (`specir/data/notations/specir-layers.yml`)."""
    return notations_dir() / "specir-layers.yml"


def layers_notation():
    """The layers notation, loaded and validated by SLDB's loader (`sldb.notations.load_notation`)."""
    return load_notation(layers_notation_path())


def notation_seeds() -> list[api.Seed]:
    """Managed document seeds of every owned notation, with SLDB's `sync_notation` payloads."""
    seeds: dict[str, api.Seed] = {}

    def add(model: str, name: str, path: Path, payload: dict[str, Any], mode: str = "managed") -> None:
        seeds.setdefault(f"{model}:{name}", api.Seed(path=path.as_posix(), mode=mode, document={"model": model, "name": name, "payload": payload}, track=True))

    # specIR's own relation types (`relation_types.yaml`, seeded as `type-*` with source and target
    # types) already declare some of these relations; seeding SLDB's empty `reltype-*` beside them
    # would shadow them in the edge check, which allows any types. Only a relation specIR does not
    # declare gets one here — including a builtin one (`contains`, `references`): that seed is
    # `if_missing` and generic, and `install_package`'s `init_relations` refreshes it to sldb's
    # builtin payload right after the build.
    declared = {spec["name"] for spec in _data("relation_types.yaml")}
    for path in notation_paths():
        notation = load_notation(path)
        palette = notation_palette(notation, path.parent)
        if palette is not None:
            add("PaletteDoc", palette.name, PALETTES_DIR / f"{palette.name}.md", palette_payload(palette))
        for relation in notation.relations:
            if relation in declared:
                continue
            description = f"Relacion `{relation}` declarada por la notacion `{notation.name}`."
            add("RelationTypeDoc", f"reltype-{relation}", NOTATION_RELATION_TYPES_DIR / f"{relation}.md", relation_type_payload(relation, description), mode="if_missing")
        out = NOTATIONS_DIR / notation.name
        for glyph in notation.glyphs:
            add("GlyphDoc", f"{notation.name}.{glyph.id}", out / "glyphs" / f"{glyph.id}.md", glyph_payload(notation, glyph))
        for link in notation.links:
            add("LinkDoc", f"{notation.name}.{link.id}", out / "links" / f"{link.id}.md", link_payload(notation, link))
        add("NotationDoc", notation.name, out / "notation.md", notation_payload(notation, palette))
    return list(seeds.values())


#: SLDB's relation models, in the order the old installer registered (and reported) them.
RELATION_MODEL_REFS = (
    "sldb.models.relation_doc:RelationDoc",
    "sldb.models.relation_type_doc:RelationTypeDoc",
)


def package_declaration() -> api.PackageDeclaration:
    """specIR as a package of sldb, as data: models and every seed (no builtin predicates).

    The twelve notations travel as seeds, not as `notations:` syncs: `sync_notation` would
    also create a `reltype-*` RelationTypeDoc beside each declared `type-*` of
    `relation_types.yaml`, which the seeded payloads here avoid on purpose. SLDB's builtin
    relation types are not declared here at all: `install_package` seeds them itself."""
    return api.PackageDeclaration(
        name="specir",
        models=[model_ref(model) for model in DOMAIN_MODELS] + list(RELATION_MODEL_REFS) + list(SLDB_MODELS.values()) + [model_ref(CatalogCompositionDoc)],
        seeds=[*relation_type_seeds(), *rule_seeds(), *view_seeds(), *notation_seeds(), catalog_composition_seed()],
    )


def _declaration_for(store_path: Path) -> api.PackageDeclaration:
    """`package_declaration()`, with the old deskops path where the store already declares it: SLDB
    takes one model under two paths as a conflict. Any other path stays a conflict."""
    declaration = package_declaration()
    if not api.store_exists(store_path):
        return declaration
    declared = {model.get("name"): model.get("model_ref") for model in api.load_store_declaration(store_path).models}
    if declared.get("MaterializationContractDoc") == OLD_MATERIALIZATION_REF:
        for model in declaration.models:
            if model.ref == SLDB_MODELS["MaterializationContractDoc"]:
                model.ref = OLD_MATERIALIZATION_REF
    return declaration


@dataclass
class InstallReport:
    store: str
    registered: list[str] = field(default_factory=list)
    notations: list[str] = field(default_factory=list)
    created: list[str] = field(default_factory=list)
    rewritten: list[str] = field(default_factory=list)
    present: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def install(store: str | Path) -> InstallReport:
    """Install `package_declaration()` in the store: `sldb.api.install_package`, reported as before.

    The scaffold lists need no filtering to keep the historical counts (a second install
    still reports the same 171 present): the builtin relation types are no longer seeds of
    this package, so the build's scaffold never counted the builtin-only ones, and
    `install_package` seeds those itself outside the scaffold (its report names them in
    `relation_types_seeded`). The notation seeds for builtin relations (`contains`,
    `references`) are ordinary seeds here, counted as they always were."""
    given = Path(store).resolve()
    store_path = given if given.name == ".sldb" else given / ".sldb"
    result = api.install_package(store_path.parent, _declaration_for(store_path), apply=True)
    scaffold = result.build.get("scaffold") or {}
    return InstallReport(
        store=str(store_path),
        registered=list(result.models_added),
        notations=sorted(notation.name for notation in owned_notations()),
        created=list(scaffold.get("created") or []),
        rewritten=list(scaffold.get("rewritten") or []),
        present=list(scaffold.get("present") or []),
        conflicts=list(result.seeds_conflicts),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="specir-install", description="Install specIR's domain models, relation types, rules, views and notations in an SLDB store.")
    parser.add_argument("--store", required=True, help="The store (its .sldb directory or its project).")
    args = parser.parse_args(argv)
    report = install(args.store)
    print(json.dumps(asdict(report), indent=2, ensure_ascii=False))
    return 1 if report.conflicts else 0


if __name__ == "__main__":
    sys.exit(main())

FILE:src/specir/ux/graph.py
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

FILE:src/specir/ux/dictionary.py
"""The dictionary of interface controls, projected from a store (plan node T8).

`build_dictionary(store)` reads the store with `sldb.api` and answers, grouped by view
(the `InterfaceScreenDoc` each control `belongs_to`), every `InterfaceControlDoc` with
its locator (`test_id`, `accessible_name`, `role`: see `specir.extract.control_locator`),
the `InterfaceActionDoc` it `triggers` and the `ApiOperationDoc` each action `invokes`.
A control with no screen is listed under no view (`id: None`), never dropped. The answer
is JSON-shaped plain data, ordered deterministically (views, controls, actions and
operations by export id); `render_dictionary` formats it as md or json. Nothing is
written: the command `specir ux dictionary` and a future MCP tool are two callers of
this one projection.

The `view` filter names a screen by address (`InterfaceScreenDoc:posts-screen`, or `st/InterfaceScreenDoc/posts-screen`), bare
name (`posts-screen`), title, route (`/posts`) or component (`PostsPage`); a view that
matches no screen is a `ValueError` naming the available ones.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import sldb.api as api
from sldb.api import normalize_address

from specir.extract.control_locator import describe_locator
from specir.install import package_pythonpath
from specir.ux.graph import canonical

#: The document models the projection reads, besides the relations between them.
_MODELS = ("InterfaceControlDoc", "InterfaceScreenDoc", "InterfaceActionDoc", "ApiOperationDoc")
_SCREEN = "InterfaceScreenDoc"


def _export_id(document: Any) -> str:
    return f"{document.model_name}:{document.name}"


def _screen_matches(screen: dict[str, Any], wanted: str) -> bool:
    """Whether `wanted` names this screen by export id, bare name, title, route or component."""
    candidates = {
        screen["id"],
        normalize_address(screen["id"]).document,
        screen["title"],
        screen["route"],
        screen["component"],
    }
    return wanted in candidates


def _entry(documents: dict[str, Any], export_id: str, fields: tuple[str, ...]) -> dict[str, Any]:
    """`{id, <fields>}` of a related document; a dangling edge keeps the id with null fields."""
    payload = (documents.get(export_id) or {}).payload if export_id in documents else {}
    return {"id": export_id, **{field: payload.get(field) for field in fields}}


class _Graph:
    """The control documents of a store and the relations between them, by export id."""

    def __init__(self, docs: list[Any]) -> None:
        self.by_id = {_export_id(d): d for d in docs if d.model_name in _MODELS}
        self.relations = [
            d.payload for d in docs
            if d.model_name == "RelationDoc" and d.payload.get("relation_type") in ("belongs_to", "triggers", "invokes")
        ]

    def targets(self, source: str, relation: str) -> list[str]:
        return sorted({canonical(p["target_id"]) for p in self.relations if canonical(p.get("source_id") or "") == source and p.get("relation_type") == relation})

    def action(self, action_id: str) -> dict[str, Any]:
        action = _entry(self.by_id, action_id, ("title", "event"))
        action["invokes"] = [_entry(self.by_id, op_id, ("title", "method", "route")) for op_id in self.targets(action_id, "invokes")]
        return action

    def control(self, export_id: str) -> dict[str, Any]:
        payload = self.by_id[export_id].payload
        return {
            "id": export_id,
            "title": payload.get("title"),
            "kind": payload.get("kind"),
            "component": payload.get("component"),
            "locator": {
                "test_id": payload.get("test_id"),
                "accessible_name": payload.get("accessible_name"),
                "role": payload.get("role"),
                "description": describe_locator(payload),
            },
            "origen": payload.get("origen"),
            "verificacion": payload.get("verificacion"),
            "actions": [self.action(a) for a in self.targets(export_id, "triggers")],
        }

    def screens(self) -> dict[str, dict[str, Any]]:
        return {
            export_id: {
                "id": export_id,
                "title": document.payload.get("title"),
                "route": document.payload.get("route"),
                "component": document.payload.get("component"),
                "controls": [],
            }
            for export_id, document in sorted(self.by_id.items())
            if document.model_name == _SCREEN
        }


def _select_views(screens: dict[str, dict[str, Any]], viewless: dict[str, Any], view: str | None) -> list[dict[str, Any]]:
    if view is None:
        views = [s for s in screens.values() if s["controls"]]
        return views + [viewless] if viewless["controls"] else views
    wanted = view.strip()
    wanted = canonical(wanted)
    matched = [s for s in screens.values() if _screen_matches(s, wanted)]
    if not matched:
        available = ", ".join(sorted(screens)) or "(none)"
        raise ValueError(f"view {view!r} not found; available views: {available}")
    return matched


def build_dictionary(store: str | Path, view: str | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """The controls of `store` grouped by view, each with locator, actions and invokes.

    `{views: [{id, title, route, component, controls: [{id, title, kind, component,
    locator, origen, verificacion, actions: [{id, title, event, invokes: [{id, title,
    method, route}]}]}]}]}`, ordered by export id (the viewless group, `id: None`, last).
    With `view`, only the screen(s) it names; an unmatched `view` raises `ValueError`."""
    graph = _Graph(api.load_runtime_documents(Path(store), pythonpath or package_pythonpath()))
    screens = graph.screens()
    viewless: dict[str, Any] = {"id": None, "title": "(sin vista)", "route": None, "component": None, "controls": []}
    for export_id in sorted(e for e, d in graph.by_id.items() if d.model_name == "InterfaceControlDoc"):
        belongs = [s for s in graph.targets(export_id, "belongs_to") if s in screens]
        (screens[belongs[0]] if belongs else viewless)["controls"].append(graph.control(export_id))
    views = _select_views(screens, viewless, view)
    views.sort(key=lambda s: (s["id"] is None, s["id"] or ""))
    return {"views": views}


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _md_heading(view: dict[str, Any]) -> str:
    heading = view["title"] or view["id"] or "(sin vista)"
    if view["id"] is None:
        return f"## {heading}"
    if view["route"]:
        return f"## {_cell(heading)} — `{_cell(view['route'])}`"
    return f"## {_cell(heading)}"


def _md_action(action: dict[str, Any]) -> str:
    return f"`{action['id']}` ({action['event']})" if action["event"] else f"`{action['id']}`"


def _md_invoke(op: dict[str, Any]) -> str:
    label = " ".join(part for part in (op["method"], op["route"]) if part)
    return f"`{op['id']}` ({label})" if label else f"`{op['id']}`"


def _md_row(control: dict[str, Any]) -> str:
    actions = "; ".join(_md_action(a) for a in control["actions"]) or "—"
    invokes = "; ".join(_md_invoke(op) for a in control["actions"] for op in a["invokes"]) or "—"
    return (
        f"| `{control['id']}` ({_cell(control['title'])}) | {_cell(control['kind'] or '—')} | "
        f"{_cell(control['locator']['description'])} | {actions} | {invokes} |"
    )


def _render_md(data: dict[str, Any]) -> str:
    lines = ["# Diccionario de controles por vista", ""]
    for view in data["views"]:
        lines += [_md_heading(view), "", "| Control | Tipo | Localizador | Acción | Invoca |", "| --- | --- | --- | --- | --- |"]
        lines += [_md_row(control) for control in view["controls"]]
        lines.append("")
    return "\n".join(lines)


def render_dictionary(data: dict[str, Any], format: str = "md") -> str:
    """`data` (from `build_dictionary`) as markdown (`md`, the default) or JSON (`json`)."""
    if format == "json":
        return json.dumps(data, indent=2, ensure_ascii=False)
    if format == "md":
        return _render_md(data)
    raise ValueError(f"unknown format {format!r}: use 'md' or 'json'")

FILE:src/specir/ux/matrix.py
"""The action matrix of a product's interface and whether each action is enabled.

`build_matrix(store)` gives one row per action, shaped as `data/schemas/action-matrix.schema.json`
says. Three questions are kept apart: does the destination exist (the store's own facts), is it
available in an environment (`deploys`/`activates`) and does a level reach it. Nothing here is a
declared state: it is all derived from the documents."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from specir.ux.graph import Graph, canonical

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
    """`EnvironmentDoc:<name>` of an environment given as a bare name or as an address in any spelling."""
    if ":" in environment or "/" in environment:
        return canonical(environment)
    return f"EnvironmentDoc:{environment}"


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
from sldb.api import Address, AddressError, doc_node_id, graph_path, normalize_address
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
    """`Model:name` of a node given in any spelling of its document's address."""
    return _canonical_document(node) or node


def _document_address(text: str) -> Address | None:
    """The address of the document `text` names, in any of its spellings; None when it names none."""
    try:
        address = normalize_address(text)
    except AddressError:
        return None
    return address if address.kind == "document" else None


def _canonical_document(text: str) -> str | None:
    address = _document_address(text)
    return None if address is None else f"{address.model}:{address.document}"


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
    target = doc_node_id(export_id(node))
    relations = relation_names()
    rows = []
    for model in DOMAIN_MODELS:
        if kinds is not None and model.__name__ not in kinds or not api.is_model_registered(store_path, model.__name__):
            continue
        for row in api.select_documents(store_path, {"model": model.__name__}):
            candidate = doc_node_id(row["export_id"])
            if candidate == target:
                continue
            source, goal = (candidate, target) if direction == "dependents" else (target, candidate)
            found = graph_path(store_path, source, goal, relations=relations, directed=True, explain=True)
            if not found:
                continue
            payload = api.serialize_document(api.runtime_document(store_path, None, f"{row['model']}/{row['name']}"))["payload"]
            rows.append({"export_id": row["export_id"], "address": candidate, "type": row["model"], "layer": layer_of(model), "title": payload.get("title"), "path": _explained(store_path, found)})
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
        node = {"export_id": f"{row['model']}:{row['name']}", "model": row["model"], "layer": layer_of(models[row["model"]]), "payload": row["payload"] or {}}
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
            rows[(row["model"], row["name"])] = {"doc": f"{row['model']}:{row['name']}", "model": row["model"], "name": row["name"], "payload": row["payload"] or {}}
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

FILE:src/specir/mcp_extension.py
"""specIR's tools on the MCP server of sldb: `sldb mcp --store <project>/.sldb --extension specir.mcp_extension:register`.

The server, its levels, its paging, its guard and its signal log are sldb's (`sldb.api.mcp`); specIR
adds only what is its own, over its domain types (`specir.models.domain`, IR06):

- `specir_types` (every level, read-only): the domain types, the layer of each, and whether the
  store registers it and how many documents it tracks.
- `specir_nodes` (every level, read-only): the specIR nodes of the store with their provenance
  (IR05 D1-B), filtered by type, layer, origen and verificacion, as a page.
- `specir_controls` (every level, read-only): the interface controls of the store grouped by view
  (the screen each belongs to), each with its locator, the actions it triggers and the API
  operations they invoke — the same projection as `specir ux dictionary`
  (`specir.ux.dictionary.build_dictionary`), flattened to one control per item as a page,
  optionally filtered to one `view`.
- `specir_rules` (every level, read-only): the findings of specIR's cross-layer rules (IR10:
  broken chains between interface, API, operation and data), evaluated by sldb's rule engine
  (`sldb.api.rules_check`), each with its severity, the rule that produced it and the document.
- `specir_impact` (every level, read-only): the nodes of the other layers a change to one node
  (a field, an endpoint, a rule, a table) affects, each with the explained path sldb gives
  (`sldb.api.graph_path`) and the provenance of every hop; a path through an `inferido`
  relation says so. With `files` instead of `node` it is the `specir impact <files...>` command:
  the work documents (decisions, pills, tasks) of the other stores that point at a node anchored
  to one of those files (or at its layer), each `{doc, model, via, node}` with `via` `direct` or
  `tag:<tag>`. It proposes no change.
- From level 1, a batch validator (`context.add_batch_validator` of sldb) refuses a change that
  writes `verificacion: verificado` (IR05 D2-E: an agent does not verify through the MCP; only a
  human outside it or a deterministic check does). sldb runs it on `propose_changes` (over the
  typed changes: a tool error naming IR05 D2-E) and on `apply_changes` (over the proposal's batch
  changes: a `domain` rejection), nothing written either way; the description of `propose_changes` says the rule. The write tools, their proposal and the undo of the session
  are sldb's, served unchanged: this module creates none of them.

This is the only module of specIR that reaches `sldb.api.mcp`; the rest uses `sldb.api` alone.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import sldb.api as api
from sldb.api import AddressError, doc_node_id, normalize_address
from sldb.api.mcp import AssertEdge, BatchChange, CreateDocument, UpdateDocument, extend_tool_description
from sldb.api.mcp import DEFAULT_LIMIT, page
from sldb.api.mcp import READ_ONLY

from specir.impact import affected, export_id, work_documents_for_files
from specir.models import DOMAIN_MODELS
from specir.models.domain import PROVENANCE_FIELDS, Origen, SpecIRNodeDoc, Verificacion
from specir.ux.dictionary import build_dictionary

RULE_PREFIX = "rules/rule-specir-"
KINDS = {model.__name__: model for model in DOMAIN_MODELS}
VERIFIES = "an agent does not write verificacion: verificado through the MCP; only a human outside the MCP or a deterministic check verifies (IR05 D2-E)"


def layer_of(model: type[SpecIRNodeDoc]) -> str:
    return model.__semantics__["layer"][0]


def own_fields(model: type[SpecIRNodeDoc]) -> list[str]:
    """The fields a type adds to the provenance and the title and description every node has."""
    return [name for name in model.model_fields if name not in SpecIRNodeDoc.model_fields]


def _says_verified(values: Any) -> bool:
    return isinstance(values, dict) and values.get("verificacion") == "verificado"


def _payload_verified(payload: dict[str, Any] | None) -> bool:
    return _says_verified(payload) or _says_verified((payload or {}).get("attributes"))


def claims_verified(change: Any, store_path: Any = None) -> bool:
    """Whether a change writes `verificacion: verificado` on a node or in an edge's attributes.

    It reads the typed changes of `propose_changes` and the `BatchChange`s of `apply_changes`. A
    batch update carries the whole payload, so it claims it only if the stored document is not
    verified already (a human's verification stays; editing another field of it is not a claim)."""
    if isinstance(change, CreateDocument):
        return _payload_verified(change.payload)
    if isinstance(change, UpdateDocument):
        fields = change.fields
        return _payload_verified(fields) or fields.get("attributes.verificacion") == "verificado"
    if isinstance(change, AssertEdge):
        return _says_verified(change.attributes)
    if isinstance(change, BatchChange) and change.action in ("create", "update"):
        return _batch_claims_verified(change, store_path)
    return False


def _batch_claims_verified(change: Any, store_path: Any = None) -> bool:
    if not _payload_verified(change.payload):
        return False
    if change.action == "update" and store_path is not None:
        current = api.serialize_document(api.runtime_document(store_path, None, f"{change.model}/{change.id}"))["payload"]
        return not _payload_verified(current)
    return True


def change_name(change: Any) -> str:
    return getattr(change, "name", None) or getattr(change, "id", "")


@dataclass(frozen=True)
class _ImpactNodeParams:
    store_path: Any
    node: str
    field: str | None
    direction: str
    layer: str | None
    offset: int
    limit: int


class DomainTools:
    """The read tools of specIR over the store of a server context."""

    def __init__(self, context: Any) -> None:
        self.store_path = context.store_path

    def _registered(self) -> list[type[SpecIRNodeDoc]]:
        return [model for model in DOMAIN_MODELS if api.is_model_registered(self.store_path, model.__name__)]

    def specir_types(self, offset: int = 0, limit: int = DEFAULT_LIMIT) -> dict[str, Any]:
        """specIR's domain types (one per kind of element a software system is described with,
        from the interface control down to the table): the layer of each, its own fields, and
        whether this store registers it and how many documents it tracks."""
        registered = set(self._registered())
        rows = []
        for model in DOMAIN_MODELS:
            tracked = len(api.select_documents(self.store_path, {"model": model.__name__})) if model in registered else 0
            summary = (model.__doc__ or "").strip().split("\n")[0]
            rows.append({"type": model.__name__, "layer": layer_of(model), "description": summary, "fields": own_fields(model), "registered": model in registered, "documents": tracked})
        explanation = None if registered else "the store does not register specIR's domain types; `python -m specir.install --store <store>` installs them"
        return {**page(rows, offset, limit), **({"explanation": explanation} if explanation else {})}

    def specir_nodes(  # noqa: PLR0913 - firma pública MCP: un parámetro por campo del esquema de la herramienta
        self,
        kind: str | None = None,
        layer: Literal["interface", "api", "backend", "domain", "data"] | None = None,
        origen: Origen | None = None,
        verificacion: Verificacion | None = None,
        offset: int = 0,
        limit: int = DEFAULT_LIMIT,
    ) -> dict[str, Any]:
        """The specIR nodes of this store with their provenance (origen, verificacion,
        verificado_por, evidencia, desconocidos), filtered by domain type (`kind`, e.g. ApiOperationDoc),
        `layer`, `origen` and `verificacion`, as a page ordered by type and path."""
        if kind is not None and kind not in KINDS:
            return {**page([], offset, limit), "explanation": f"{kind!r} is not a domain type of specIR; specir_types lists them", "signal": {"class": "unknown_model", "name": kind, "candidates": sorted(KINDS)}}
        models = [m for m in self._registered() if kind in (None, m.__name__) and layer in (None, layer_of(m))]
        where = " and ".join(f'{name} = "{value}"' for name, value in (("origen", origen), ("verificacion", verificacion)) if value)
        rows = []
        for model in models:
            for row in api.select_documents(self.store_path, {"model": model.__name__, **({"where": where} if where else {})}):
                document = api.serialize_document(api.runtime_document(self.store_path, None, f"{row['model']}/{row['name']}"))
                payload = document["payload"]
                provenance = {name: payload.get(name) for name in PROVENANCE_FIELDS}
                rows.append({"export_id": row["export_id"], "address": doc_node_id(row["export_id"]), "type": row["model"], "layer": layer_of(model), "title": payload.get("title"), "path": row["path"], **provenance})
        explanation = None
        if not rows:
            explanation = "the store does not register specIR's domain types" if not self._registered() else "no specIR node matches these filters"
        return page(rows, offset, limit, explanation)

    def specir_controls(self, view: str | None = None, offset: int = 0, limit: int = DEFAULT_LIMIT) -> dict[str, Any]:
        """The interface controls of this store, grouped by view, as a page of one control per item:
        each carries its `view` (the screen it belongs to: id, title, route, component; a control
        with no screen goes under a view with `id: None`), its locator (`test_id`,
        `accessible_name`, `role` and a `description` of how to query it), the actions it triggers
        and the API operations each action invokes — the projection of `specir ux dictionary`
        (`specir.ux.dictionary.build_dictionary`). `view` names a screen by export id, bare name,
        title, route or component; a view that matches no screen answers an empty page that names
        the available views. Nothing is written."""
        try:
            data = build_dictionary(self.store_path, view=view)
        except ValueError as error:
            return {**page([], offset, limit), "explanation": str(error), "signal": {"class": "unknown_view", "name": view}}
        rows = [
            {**control, "view": {"id": screen["id"], "title": screen["title"], "route": screen["route"], "component": screen["component"]}}
            for screen in data["views"]
            for control in screen["controls"]
        ]
        return page(rows, offset, limit, None if rows else "no interface control in this store")

    def specir_rules(self, severity: Literal["error", "alert"] | None = None, offset: int = 0, limit: int = DEFAULT_LIMIT) -> dict[str, Any]:
        """The findings of specIR's cross-layer rules over this store (a control that triggers no
        action, an action that invokes no operation, an interface field the serializer lacks, an
        operation without handler, an entity without table, a policy no control reaches), as a page.
        Each has its `severity`, the `rule` that produced it, the `subject` document and its path,
        and what is missing. sldb's engine evaluates them; nothing is written and nothing is proposed."""
        if not any(api.is_model_registered(self.store_path, model.__name__) for model in DOMAIN_MODELS):
            return {**page([], offset, limit), "explanation": "the store does not register specIR's domain types; `python -m specir.install --store <store>` installs them"}
        rows = []
        for finding in api.rules_check(self.store_path):
            if not finding.code.startswith(RULE_PREFIX) or severity not in (None, finding.level):
                continue
            rows.append({"severity": finding.level, "rule": finding.code.removeprefix("rules/"), "subject": finding.subject, "address": doc_node_id(finding.subject), "path": finding.document, "what": finding.what})
        rows.sort(key=lambda r: (r["severity"], r["rule"], r["subject"]))
        return page(rows, offset, limit, None if rows else "no specIR rule reports a finding")

    def specir_impact(  # noqa: PLR0913 - firma pública MCP: un parámetro por campo del esquema de la herramienta
        self,
        node: str | None = None,
        field: str | None = None,
        direction: Literal["dependents", "dependencies"] = "dependents",
        layer: Literal["interface", "api", "backend", "domain", "data"] | None = None,
        files: list[str] | None = None,
        stores: list[str] | None = None,
        pythonpath: str | None = None,
        offset: int = 0,
        limit: int = DEFAULT_LIMIT,
    ) -> dict[str, Any]:
        """The specIR nodes a change to `node` (`Model:name`, e.g. TableDoc:posts, ApiOperationDoc:...,
        PolicyDoc:...; the address `st/Model/name` is read too) affects, in the other layers: with `direction` dependents (default) the nodes
        whose chain of relations leads to it (the interface above a table or an endpoint),
        with dependencies the nodes it leads to. `field` names the changed field or column of the
        node (a column of a TableDoc, a field of the document) and must exist. Each affected node
        carries the explained path from sldb: every hop with its relation, direction and
        provenance (origen, verificacion, evidencia); `inferred` is true when a hop is `inferido`.
        It reports what is affected and why, never a change to make.

        With `files` (and no `node`) it answers the `specir impact <files...>` contract instead:
        the specIR nodes anchored to those files and the work documents of the other stores
        (`stores`, plus the desks' stores by default) that point at one of those nodes or at its
        layer (`pointers`: `doc:<node>` or `code:<path>::` is `direct`, `tag:<layer>` is
        `tag:<layer>`), each `{doc, model, via, node}` sorted by doc, as a page; a file without
        nodes contributes nothing."""
        if files is not None:
            answer = work_documents_for_files(self.store_path, list(files), stores=list(stores or []), pythonpath=pythonpath)
            page_rows = page(answer["documents"], offset, limit, None if answer["documents"] else "no work document points at a node anchored to those files")
            return {"changed": {"files": list(files)}, "nodes": answer["nodes"], **page_rows}
        if node is None:
            return {**page([], offset, limit), "explanation": "specir_impact takes a node (Model:name) or files (paths); specir_nodes lists the nodes"}
        return self._impact_for_node(_ImpactNodeParams(self.store_path, node, field, direction, layer, offset, limit))

    def _impact_for_node(self, params: _ImpactNodeParams) -> dict[str, Any]:
        node, field, direction, layer = params.node, params.field, params.direction, params.layer
        offset, limit = params.offset, params.limit
        ref = export_id(node)
        try:
            located = normalize_address(ref)
        except AddressError:
            located = None
        model_name = located.model if located is not None and located.kind == "document" else ref
        if model_name not in KINDS or not api.is_model_registered(params.store_path, model_name):
            return {**page([], offset, limit), "explanation": f"{node!r} is not a node of a specIR type registered in this store; specir_nodes lists them", "signal": {"class": "unknown_model", "name": model_name, "candidates": sorted(KINDS)}}
        try:
            payload = api.serialize_document(api.runtime_document(params.store_path, None, f"{located.model}/{located.document}"))["payload"]
        except Exception:
            return {**page([], offset, limit), "explanation": f"the store has no document {ref}; specir_nodes lists the nodes", "signal": {"class": "unknown_document", "name": ref}}
        if field is not None and field not in (payload.get("columns") or []) and field not in payload:
            return {**page([], offset, limit), "explanation": f"{ref} has no field or column {field!r}", "signal": {"class": "unknown_field", "name": field}}
        rows = [r for r in affected(params.store_path, ref, direction) if layer in (None, r["layer"])]
        rows.sort(key=lambda r: (len(r["path"]["steps"]), r["layer"], r["export_id"]))
        answer = page(rows, offset, limit, None if rows else f"no node of another layer {'depends on' if direction == 'dependents' else 'is reached from'} {ref}")
        return {"changed": {"node": ref, "field": field, "direction": direction}, **answer}


def register(server: Any, context: Any) -> None:
    """Register specIR's tools on a server of `sldb mcp` (the `--extension` contract of sldb)."""
    tools = DomainTools(context)
    server.add_tool(tools.specir_types, annotations=READ_ONLY)
    server.add_tool(tools.specir_nodes, annotations=READ_ONLY)
    server.add_tool(tools.specir_controls, annotations=READ_ONLY)
    server.add_tool(tools.specir_rules, annotations=READ_ONLY)
    server.add_tool(tools.specir_impact, annotations=READ_ONLY)
    if context.level < 1:
        return

    def verification_is_not_written(changes: list[Any], validating: Any) -> list[dict[str, Any]]:
        """sldb's `BatchValidator`: one error finding per change that writes `verificacion: verificado`.

        In `propose_changes` sldb hands it the typed changes: the proposal is refused as a tool
        error that names IR05 D2-E. In `apply_changes` it hands it the batch changes: a `domain`
        rejection with the findings, nothing written."""
        findings = [
            {"code": "specir_agent_verifies", "level": "error", "what": f"{change_name(change)}: {VERIFIES}", "subject": change_name(change)}
            for change in changes
            if claims_verified(change, validating.store_path)
        ]
        if findings and not any(isinstance(change, BatchChange) for change in changes):
            raise ValueError("; ".join(f["what"] for f in findings))
        return findings

    context.add_batch_validator(verification_is_not_written)
    # The tool stays sldb's (one WriteTools, one undo stack); only its description says the rule.
    extend_tool_description(server, "propose_changes", f"specIR: {VERIFIES}.")


def serve(store: Any, level: int | None = None, actor: str | None = None) -> None:
    """Serve sldb's MCP server on `store` with this extension loaded (read-only unless `level` is given)."""
    from sldb.api.mcp import READ
    from sldb.api.mcp import serve as serve_mcp

    serve_mcp(store, level=READ if level is None else level, actor=actor, extensions=("specir.mcp_extension:register",))

FILE:src/specir/data/views.yaml
# The views specIR distributes: ViewDoc payloads (composed views, sldb docs/architecture/views.md),
# installed in a store by `specir.install` as SLDB document seeds.
- name: view-specir-capabilities
  id: view-specir-capabilities
  title: Capabilities of the domain, who they are for and their acceptance test
  params: []
  sections:
    - key: capabilities
      select: {model: CapabilityDoc}
      fields: [title, audience]
      edges:
        - {relation: accepted_by, direction: out, as: test}
    - key: tests
      select: {model: MaterializationContractDoc, path_glob: 'specir/capabilities/*'}
      fields: [title, target_identity, source_atoms]
- name: view-specir-orca
  id: view-specir-orca
  title: Objetos, atributos, relaciones y acciones (ORCA) del sistema
  nodes:
    - {model: DomainEntityDoc}
    - {model: EntityAttributeDoc}
    - {model: DomainOperationDoc}
    - {model: InterfaceActionDoc}
    - {model: ApiOperationDoc}
    - {model: HandlerDoc}
    - {model: TableDoc}
  relations: [has_attribute, relates_to, persisted_in, writes, invokes, handled_by, executes]
  notation: 'NotationDoc:orca'
  direction: both
- name: view-specir-screens
  id: view-specir-screens
  title: Pantallas y navegacion IFML de la interfaz
  nodes:
    - {model: InterfaceScreenDoc}
    - {model: InterfaceViewDoc}
    - {model: InterfaceControlDoc}
    - {model: InterfaceFieldDoc}
    - {model: InterfaceActionDoc}
  relations: [belongs_to, triggers, navigates_to]
  notation: 'NotationDoc:ifml'
  direction: both
- name: view-specir-view-states
  id: view-specir-view-states
  title: Estados, eventos y piezas de las vistas
  nodes:
    - {model: InterfaceViewDoc}
    - {model: InterfaceMachineDoc}
    - {model: InterfaceStateDoc}
    - {model: InterfaceActionDoc}
    - {model: InterfaceInstanceDoc}
    - {model: InterfaceComponentDoc}
  relations: [belongs_to, uses_machine, triggers, navigates_to, appears_in, instance_of]
  notation: 'NotationDoc:ifml'
  direction: both
- name: view-specir-bindings
  id: view-specir-bindings
  title: Acciones y operaciones que atan las vistas
  nodes:
    - {model: InterfaceViewDoc}
    - {model: InterfaceActionDoc}
    - {model: ApiOperationDoc}
  relations: [belongs_to, invokes, navigates_to]
  notation: 'NotationDoc:ifml'
  direction: both

FILE:instruccion
Cold-bundle de la tarea task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
