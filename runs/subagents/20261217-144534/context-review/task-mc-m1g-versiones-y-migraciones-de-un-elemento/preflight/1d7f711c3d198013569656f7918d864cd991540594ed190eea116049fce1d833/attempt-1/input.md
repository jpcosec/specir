FILE:desk/tasks/task-mc-m1g-versiones-y-migraciones-de-un-elemento.md
---
sldb:
  by: agent
  at: '2026-12-17T14:40:15Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1g-versiones-y-migraciones-de-un-elemento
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
- task-mc-m1f-implementado-exige-comprobacion
pills:
- pill-guardrail-el-spec-no-repite-el-codigo
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f5
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1g versiones y migraciones de un elemento

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: hay que poder declarar que una función está en un lugar y va a migrar a otro, o documentar distintas versiones de una interfaz.

## Goal

_Describe the concrete result this task must produce._

El spec dice qué versión está vigente, cuál viene y qué reemplaza a qué.

## Scope

_State what is in scope and what is out of scope._

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, packages/specir/views y tests/test_plugin.py. Fuera: hacer la migración del código.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Usar términos que ya están en kimun resources/kimun/vocab: prov/wasRevisionOf entre dos versiones del mismo elemento, y dcterms/isReplacedBy del que se va al que lo sustituye. 2. Una migración abierta son dos elementos: el vigente, implementado, con isReplacedBy hacia uno por implementar. 3. En onto.clj, la propiedad retirement-reason (texto) y dos formas de severidad Violation: un elemento retirado tiene isReplacedBy o retirement-reason; y si tiene isReplacedBy, el reemplazo está implementado. 4. En views.clj, la vista open-migrations, con el mismo tipo de declaración que piece-deps.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, dos versiones de una InterfaceScreen conviven, open-migrations las muestra, y retirar la vieja con la nueva por implementar sale como shapes/Violation en kimun doctor. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como kimun-plugin-specir:<sha>; (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1g-versiones-y-migraciones-de-un-elemento: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

