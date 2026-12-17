FILE:desk/tasks/task-mc-m0-cerrar-lo-abierto.md
---
sldb:
  by: agent
  at: '2026-12-17T14:27:44Z'
  authority: generated
  via: save_document_payload
id: task-mc-m0-cerrar-lo-abierto
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo
- task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia
- task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0 cerrar lo abierto

## Rationale

_Explain why this task exists or the business driver behind it._

Las tareas T1 a T6 de interfaz ya están en main y siguen abiertas, y el inbox tiene notas sin triar

## Goal

_Describe the concrete result this task must produce._

El desk queda sin tareas de interfaz ya integradas y sin notas sin triar

## Scope

_State what is in scope and what is out of scope._

El desk de specIR: cerrar ui T1 a T6, que ya están en main; M0a, M0b y ui T7; y las notas del inbox. Fuera: modelos nuevos y cambios en otros repos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. M0a y M0b, en paralelo: no comparten archivos. 2. Cerrar ui T1 a T6 con deskops closeout resolved-by, cada una con el commit que la integró y su test: T1 10a9bd41 tests/ux/test_interface_models.py (después de M0a), T2 c6310974 tests/notations/test_ifml_notation.py, T3 a365898d tests/ux/test_interface_matrix.py, T4 c061876c tests/ux/test_interface_tasks.py, T5 82fdf410 tests/ux/test_interface_contract.py, T6 f14db2a1 tests/extract/test_openapi_extraction.py. T4 va después de T3, y T3 después de T2, por sus dependencias. 3. ui T7. 4. Inbox: responder a deskops con docs/modelo/deskops.md y hacer ack de sus cuatro notas del 2026-12-16 sobre conocimiento, pills y análisis; la nota de BPMN desde el grafo y la de Hydra pasan a referencias de M4 y después ack. 5. Al cerrar la fase, redactar las micro de la fase siguiente si faltan.

## Validation

_List the checks required before this task can close._

- deskops list tasks --root .
- deskops message list --root .

## Done When

_Name the observable condition that makes the task complete._

No queda ninguna tarea ui abierta y deskops message list no muestra notas sin triar.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0-cerrar-lo-abierto: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

