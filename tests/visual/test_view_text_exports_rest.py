"""Los exportes de texto que quedaban (`class`, `activity`, matriz y BPMN) desde la vista
resuelta de sldb (`view_plantuml`/`view_mermaid`/`view_d2`/`view_vega`/`BpmnRenderer` con
dict), sobre specs reales sincronizados con `SpecSync` y resueltos con `resolve_view`.

La aceptacion es la de la tarea: el texto nombra los nodos, miembros y relaciones del
diagrama y, donde la IR ya tenia exporte, coincide con el de la IR salvo dos correcciones
declaradas: la direccion de clase sale del layout de la vista (la vista no trae el
`data.direction` del spec) y el paseo PlantUML de actividad toma las ramas por orden
(la IR buscaba las claves `yes`/`no` y perdia las de otro rotulo).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import sldb.api as sldb_api
import yaml
from sldb.api.notations import SpecSync, load_spec, resolve_view
from specir.own_notations import default_notation_for_spec

from specir.visual.compilers import compile_ir
from specir.visual.renderers import render
from specir.visual.renderers.bpmn import BpmnRenderer
from specir.visual.renderers.d2 import D2Renderer
from specir.visual.renderers.mermaid import MermaidRenderer
from specir.visual.renderers.plantuml import PlantUMLRenderer
from specir.visual.renderers.vega import VegaRenderer
from specir.visual.renderers.view_d2 import view_to_d2
from specir.visual.renderers.view_mermaid import view_to_mermaid_activity, view_to_mermaid_class
from specir.visual.renderers.view_plantuml import view_to_plantuml
from specir.visual.renderers.view_vega import view_to_vega

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"


def resolved_view(tmp_path: Path, spec: Path) -> dict:
    root = tmp_path / "scratch"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    copy = Path(shutil.copy(spec, root / "docs" / spec.name))
    report = SpecSync(root / ".sldb").sync(copy, notation=default_notation_for_spec(copy))
    return resolve_view(root / ".sldb", report.spec_id)


def view_of_spec(tmp_path: Path, spec: dict) -> dict:
    root = tmp_path / "synthetic"
    sldb_api.init_store(root)
    (root / "docs").mkdir()
    path = root / "docs" / "spec.yml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    notation = default_notation_for_spec(path)
    report = SpecSync(root / ".sldb").sync(path, notation=notation)
    return resolve_view(root / ".sldb", report.spec_id)


CLASS_SPEC = {
    "id": "zoo", "title": "Zoo", "type": "class", "version": "1",
    "data": {
        "packages": {"animals": {"label": "Animals", "contains": ["Animal", "Dog", "Mood"]}},
        "classes": {
            "Animal": {
                "kind": "abstract",
                "attributes": [
                    {"name": "name", "type": "str"},
                    {"name": "count", "type": "int", "visibility": "private", "static": True},
                ],
                "methods": [
                    {"name": "speak", "returns": "str"},
                    {"name": "move", "visibility": "protected", "abstract": True},
                    {"name": "create", "visibility": "package", "static": True, "returns": "Animal"},
                ],
            },
            "Dog": {"kind": "class"},
            "Mood": {"kind": "enum"},
        },
        "relations": [
            {"from": "Dog", "to": "Animal", "relation": "inheritance"},
            {"from": "Animal", "to": "Mood", "relation": "association", "label": "feels",
             "from_multiplicity": "1", "to_multiplicity": "*"},
        ],
    },
}


def _ir(spec: Path):
    return compile_ir(load_spec(spec))


# ── class ─────────────────────────────────────────────────────────────────────


def test_plantuml_class_from_view_nests_packages_and_members(tmp_path):
    out = view_to_plantuml(resolved_view(tmp_path, FIXTURES / "class.packages.yml"))
    assert 'package "Core" as core {' in out
    assert 'package "Billing" as billing #fff1c2 {' in out  # fill de style.kinds ya resuelto
    assert 'class "Invoice" as Invoice {' in out and "+id: int" in out
    assert "Payment --> Invoice : pays" in out
    assert "AuditLog ..> User" in out
    assert "left to right direction" not in out  # la vista trae el layout TB (declarado)


def test_mermaid_class_from_view_is_a_classdiagram_with_namespaces(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "class.packages.yml")
    out = view_to_mermaid_class(view)
    assert out.startswith("classDiagram\n    direction TB")
    assert "namespace Core.Billing {" in out and "namespace Shared {" in out
    assert "+int id" in out and "+Decimal total" in out
    assert "Payment --> Invoice : pays" in out
    assert "classDef pkg0 fill:#fff1c2,stroke:#7a5c00" in out
    assert 'cssClass "Invoice,Payment" pkg0' in out
    # el renderer de texto despacha la clase a classDiagram; el flowchart generico
    # de `view_to_mermaid` (el del catalogo) no cambia
    assert MermaidRenderer().render(view) == out
    from specir.visual.renderers.view_mermaid import view_to_mermaid

    assert "flowchart" in view_to_mermaid(view)


def test_class_members_carry_visibility_static_abstract_defaults(tmp_path):
    view = view_of_spec(tmp_path, CLASS_SPEC)
    puml = view_to_plantuml(view)
    assert 'abstract class "Animal" as Animal {' in puml
    assert "+name: str" in puml and "{static} -count: int" in puml
    assert "+speak(): str" in puml and "{abstract} #move(): " in puml
    assert "{static} ~create(): Animal" in puml
    assert 'enum "Mood" as Mood {' in puml or "enum \"Mood\"" in puml
    assert 'Dog --|> Animal' in puml
    assert 'Animal "1" --> "*" Mood : feels' in puml

    mmd = view_to_mermaid_class(view)
    assert "<<abstract>>" in mmd and "<<enumeration>>" in mmd
    assert "+str name" in mmd and "-int count$" in mmd
    assert "+speak() str" in mmd and "#move()* " in mmd
    assert "cssClass" not in mmd  # sin style.kinds de paquetes


def test_d2_class_from_view_names_packages_classes_and_relations(tmp_path):
    view = view_of_spec(tmp_path, CLASS_SPEC)
    out = view_to_d2(view)
    assert 'animals: "Animals"' in out
    assert 'animals.Animal: "Animal"' in out
    assert 'animals.Animal.name: "+name: str"' in out
    assert "animals.Dog -> animals.Animal" in out
    assert 'animals.Animal -> animals.Mood: "feels"' in out
    assert D2Renderer().render(view) == out


def test_class_from_view_matches_ir_except_direction(tmp_path):
    spec = FIXTURES / "class.packages.yml"
    view = resolved_view(tmp_path, spec)
    assert view_to_plantuml(view).replace("skinparam classAttributeIconSize 0\n", "", 1) == \
        render(_ir(spec), "plantuml").replace(
            "skinparam classAttributeIconSize 0\nleft to right direction\n", "", 1)
    assert view_to_mermaid_class(view).replace("direction TB", "direction LR") == \
        render(_ir(spec), "mermaid")


# ── activity ──────────────────────────────────────────────────────────────────


def test_activity_from_view_matches_ir_in_plantuml_mermaid_d2_and_bpmn(tmp_path):
    for name in ("activity.validation.yml", "activity.lanes.yml", "activity.complex.yml"):
        spec = FIXTURES / name
        view = resolved_view(tmp_path / name, spec)
        ir = _ir(spec)
        assert view_to_plantuml(view) == render(ir, "plantuml"), name
        assert view_to_mermaid_activity(view) == render(ir, "mermaid"), name
        assert view_to_d2(view) == render(ir, "d2"), name
        assert BpmnRenderer().render(view) == render(ir, "bpmn"), name


def test_activity_from_view_lanes_notes_and_start_end(tmp_path):
    view = resolved_view(tmp_path, FIXTURES / "activity.lanes.yml")
    mmd = view_to_mermaid_activity(view)
    assert 'subgraph __lane0 ["Dev"]' in mmd and 'subgraph __lane1 ["Approver"]' in mmd
    assert 'review__note["Two approvals for production"]:::note' in mmd
    assert 'review -->|"yes"| deploy' in mmd and "__start([Start])" in mmd and "__end([End])" in mmd
    d2 = view_to_d2(view)
    assert '__lane0: "Dev"' in d2 and "__lane1.review__note.shape: page" in d2
    assert "__lane0.open_pr" in d2 and "-> __end" in d2


def test_activity_view_carries_group_containment_as_nest(tmp_path):
    # la notacion activity declara `contains` con draw nest: la vista resuelta trae
    # la contencion grupo->paso como links (nada de `contains` en `skipped`)
    from specir.visual.renderers.view_activity import activity_from_view

    view = resolved_view(tmp_path, FIXTURES / "activity.groups.yml")
    assert not [s for s in view.get("skipped") or [] if "contains" in s]
    nest = {
        (link["source"].rsplit(".", 1)[-1], link["target"].rsplit(".", 1)[-1])
        for link in view["links"]
        if link.get("relation") == "contains" and link.get("draw") == "nest"
    }
    assert nest == {
        ("admission", "intake"), ("admission", "check_docs"),
        ("admission", "request_docs"), ("admission", "wait_docs"),
        ("analysis", "evaluate"), ("analysis", "decide"),
        ("analysis", "approve"), ("analysis", "review"),
    }
    # ... y los exportes leen el grupo de ahi, no de data.group: sin ese dato en los
    # pasos la estructura de actividad sigue asignando cada paso a su grupo
    for node in view["nodes"]:
        (node.get("data") or {}).pop("group", None)
    data = activity_from_view(view)
    assert {s.id: s.group for s in data.steps} == {
        "intake": "admission", "check_docs": "admission",
        "request_docs": "admission", "wait_docs": "admission",
        "classify": None, "evaluate": "analysis", "decide": "analysis",
        "approve": "analysis", "review": "analysis", "notify": None,
    }
    assert set(data.groups) == {"admission", "analysis"}


def test_plantuml_activity_from_view_walks_non_yes_no_branches(tmp_path):
    # las ramas se toman por orden (la IR buscaba `yes`/`no` y las perdia): el paseo
    # con rotulos `si`/`no` ahora recorre ambas ramas, como en mermaid/d2/bpmn
    view = resolved_view(tmp_path, FIXTURES / "activity.groups.yml")
    out = view_to_plantuml(view)
    assert "if (¿Documentos completos??) then (yes)" in out
    assert ":Clasificar solicitud;" in out and ":Evaluar reglas;" in out
    assert ":Pedir documentos faltantes;" in out
    assert out.count("endif") == 2


def test_bpmn_from_view_builds_subprocesses_from_groups(tmp_path):
    spec = FIXTURES / "activity.groups.yml"
    view = resolved_view(tmp_path, spec)
    xml = BpmnRenderer().render(view)
    assert xml == render(_ir(spec), "bpmn")
    assert '<bpmn:subProcess id="SubProcess_admission" name="Admisión">' in xml
    assert "Se valida la solicitud antes de derivarla" in xml  # detail del grupo


def test_activity_without_start_end_from_view(tmp_path):
    view = view_of_spec(tmp_path, {
        "id": "loop", "title": "Loop", "type": "activity", "version": "1",
        "data": {"steps": {"a": {"label": "A", "next": "b"}, "b": {"label": "B", "next": "a"}}},
    })
    puml = view_to_plantuml(view)
    assert "start" not in puml.splitlines() and "stop" not in puml.splitlines()
    assert ":A;" in puml and ":B;" in puml
    assert "__start" not in view_to_mermaid_activity(view)
    assert "startEvent" not in BpmnRenderer().render(view)


# ── matriz ────────────────────────────────────────────────────────────────────


def test_vega_matrix_from_view_matches_ir(tmp_path):
    spec = FIXTURES / "matrix.quotation-view.yml"
    view = resolved_view(tmp_path, spec)
    out = view_to_vega(view)
    assert out == render(_ir(spec), "vega")
    assert out["data"][0]["values"] == [
        {"id": stage, "index": i, "label": stage, "view": "Quotation View"}
        for i, stage in enumerate(["browse", "client", "basket", "validation", "completed"])
    ]
    rows = out["data"][4]["values"]
    assert rows[0] == {"id": "QuotationFlow", "label": "QuotationFlow", "row": 0, "depth": 0}
    assert rows[3]["depth"] == 2
    spans = out["data"][5]["values"]
    assert spans[0] == {"component": "QuotationFlow", "row": 0, "start": 0, "end": 5,
                        "kind": "core", "depth": 0}
    assert VegaRenderer().render(view) == out
