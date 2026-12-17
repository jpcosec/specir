FILE:desk/tasks/task-mc-m1g-versiones-y-migraciones-de-un-elemento.md
---
sldb:
  by: agent
  at: '2026-12-17T14:26:29Z'
  authority: generated
  via: create_document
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

packages/specir/onto, packages/specir/views y tests del plugin. Fuera: hacer la migración del código.

## Implementation Path

_Outline the expected implementation route or affected surface._

Usar los términos ya compilados: prov/wasRevisionOf entre dos versiones del mismo elemento y dcterms/isReplacedBy cuando uno sustituye a otro. Una migración son dos elementos: el vigente, implementado, con isReplacedBy hacia el nuevo, por implementar. Forma: un elemento retirado dice qué lo reemplaza o por qué no hay reemplazo, y no se puede retirar mientras su reemplazo siga por implementar. Una vista lista las migraciones abiertas.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, dos versiones de una pantalla conviven, la vista muestra la migración abierta, y retirar la vieja antes de implementar la nueva sale como violación. Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1g-versiones-y-migraciones-de-un-elemento: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

