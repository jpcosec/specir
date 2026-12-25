FILE:desk/tasks/task-mc-m1c-el-estado-de-un-elemento-del-spec.md
---
sldb:
  by: agent
  at: '2026-12-17T19:29:52Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1c-el-estado-de-un-elemento-del-spec
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/README.md
- docs/modelo/deskops.md
depends_on:
- task-mc-m0-cerrar-lo-abierto
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f1
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1c el estado de un elemento del spec

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: el spec se declara antes que el código, en estado por implementar, y pasa a implementado cuando se comprueba.

## Goal

_Describe the concrete result this task must produce._

Un elemento del spec tiene un estado, y kimun sabe qué transiciones admite.

## Scope

_State what is in scope and what is out of scope._

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto y tests/test_plugin.py. Fuera: qué exige cada transición (M1f), anclas (M1e) y versiones (M1g). No se agregan campos a los modelos de Python de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Probado en un proyecto temporal el 2026-12-17: compila y da lo que dice Done When. Todo va al final de packages/specir/onto/src/specir/onto.clj; hay que agregar [vocab.scxml :as scxml] al :require, y vocab/scxml "1.0.0" al :requires de packages/specir/onto/pkg.edn. Modelo a copiar: components/scxml/test/kimun/scxml/item_lifecycle.clj del repo kimun. Pasos: 1. (relation spec-status "Where the element is in its life." {:kind :object}). 2. Los conceptos specir.onto/por-implementar, implementado y retirado: cada uno con (rdf/type X skos/Concept) y (skos/inScheme X specir.onto/SpecStatus); y (rdf/type specir.onto/SpecStatus skos/ConceptScheme). 3. La máquina: (rdf/type specir.onto/SpecLifecycle scxml/scxml), (sh/targetClass specir.onto/SpecLifecycle specir.onto/SpecElement), (sh/path specir.onto/SpecLifecycle specir.onto/spec-status), (scxml/datamodel specir.onto/SpecLifecycle "datalog"), scxml/initial en por-implementar, scxml/state para por-implementar e implementado, y scxml/final para retirado. 4. Cuatro transiciones; cada una son tres hechos: (scxml/transition ORIGEN T), (scxml/event T "evento"), (scxml/target T DESTINO). Son implement (por-implementar a implementado), reopen (implementado a por-implementar) y retire dos veces, una desde cada estado, con un T distinto. 5. Forma SpecStatusIsKnown sobre SpecElement: sh/path spec-status, sh/maxCount 1, sh/in [los tres conceptos]; queda como Violation. 6. Forma DeclaredElementHasAStatus sobre SpecElement: sh/severity sh/Warning y sh/or [specir.onto/IsNotDeclared specir.onto/HasAStatus]. IsNotDeclared es una forma con nombre, sin targetClass: sh/path origen con sh/in ["observado" "derivado" "inferido"]. HasAStatus es otra: sh/path spec-status con sh/minCount 1. 7. python3 scripts/refresh_manifests.py. 8. El test nuevo en tests/test_plugin.py usa _declared_workspace y _shape_findings, que ya existen. El estado se declara en el .clj del proyecto: (s/spec-status op-ok s/por-implementar). kimun next op-ok --advance --event implement escribe el cambio en kimun/specir/onto.clj del proyecto, no en el paquete.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, kimun next sobre un elemento por implementar ofrece implement, --advance lo deja implementado, un estado fuera del esquema es violación y un declarado sin estado es advertencia. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como repo-kimun-plugin-specir:<sha> (el id del registro del desk; sin repo- el cierre no lo encuentra); (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1c-el-estado-de-un-elemento-del-spec: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

