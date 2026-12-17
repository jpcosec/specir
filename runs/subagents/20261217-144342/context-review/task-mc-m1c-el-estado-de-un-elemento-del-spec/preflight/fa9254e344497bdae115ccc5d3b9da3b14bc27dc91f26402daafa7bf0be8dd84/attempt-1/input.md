FILE:desk/tasks/task-mc-m1c-el-estado-de-un-elemento-del-spec.md
---
sldb:
  by: agent
  at: '2026-12-17T14:38:16Z'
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

Modelo a seguir: kimun/desk.clj del repo kimun, relación desk/status y esquema SKOS desk/TaskStatus. 1. Declarar en onto.clj la relación spec-status, el skos/ConceptScheme SpecStatus con los conceptos por-implementar, implementado y retirado, y una máquina SCXML ligada con sh/targetClass SpecElement y sh/path spec-status. 2. Transiciones: implement (por-implementar a implementado), reopen (implementado a por-implementar) y retire (cualquiera de las dos a retirado, que es final). 3. Formas: a lo más un estado, y del esquema SpecStatus (Violation); un elemento con origen declarado y sin estado es Warning. Los de origen observado o derivado salen del código y no necesitan estado. 4. El estado se declara en un .clj del proyecto sobre el término del elemento, que es el nombre de su documento en sldb: (spec-status op-post-publish por-implementar).

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, kimun next sobre un elemento por implementar ofrece implement, --advance lo deja implementado, un estado fuera del esquema es violación y un declarado sin estado es advertencia. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como kimun-plugin-specir:<sha>; (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1c-el-estado-de-un-elemento-del-spec: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

