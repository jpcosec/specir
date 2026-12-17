FILE:desk/tasks/task-mc-m0-cerrar-lo-abierto.md
---
sldb:
  by: agent
  at: '2026-12-17T14:41:06Z'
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

1. M0a y M0b, en paralelo: no comparten archivos. 2. Cerrar ui T1 a T6, en ese orden por sus dependencias, con deskops closeout resolved-by --root . --task <id> --reason "integrada en main con el merge 106d42e0" --ref <sha> --test <test>: T1 10a9bd41 tests/ux/test_interface_models.py (después de M0a); T2 c6310974 tests/notations/test_ifml_notation.py; T3 a365898d tests/ux/test_interface_matrix.py; T4 c061876c tests/ux/test_interface_tasks.py; T5 82fdf410 tests/ux/test_interface_contract.py; T6 f14db2a1 tests/extract/test_openapi_extraction.py. 3. ui T7, que depende de T2, T4, T5 y T6. 4. Inbox, seis notas. A deskops se le manda una nota que resume docs/modelo/deskops.md y apunta a él; después se hace deskops message ack --reason de 20261216-213816, 20261216-221118, 20261216-221923 y 20261216-221935. Las notas 20261216-173153 (BPMN desde el grafo) y 20261217-111336 (Hydra) son trabajo de M4: su contenido se resume en el campo references y scope de M4, y después ack.

## Validation

_List the checks required before this task can close._

- deskops list tasks --root .
- deskops message list --root .

## Done When

_Name the observable condition that makes the task complete._

Las siete tareas ui T1 a T7, M0a y M0b están cerradas, y deskops message list muestra cero notas de las seis.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0-cerrar-lo-abierto: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

