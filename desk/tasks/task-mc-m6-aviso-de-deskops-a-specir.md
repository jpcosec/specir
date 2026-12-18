---
sldb:
  by: agent
  at: '2026-12-18T13:00:18Z'
  authority: generated
  via: save_document_payload
id: task-mc-m6-aviso-de-deskops-a-specir
status: ready_for_closeout
summary: ''
tags: []
current_node: ritual-closeout
history:
- task_hands_to_testing
- task_hands_to_closeout
references:
- 60fad14e
- 50f57009
- tests/test_closeout_notice_e2e.py
- tests/test_closeout_notice.py
- desk/materializations/materialization-aviso-de-cierre-de-punta-a-punta.md
- task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element
- task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun
depends_on:
- task-mc-m1-estado-del-spec-y-anclas
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6 aviso de deskops a specir

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: al terminar la tarea deskops avisa, y specIR comprueba, ancla y cambia el estado

## Goal

_Describe the concrete result this task must produce._

Cerrar una tarea actualiza el estado del elemento del spec que implementa

## Scope

_State what is in scope and what is out of scope._

El contrato del aviso, acordado con deskops por su inbox, y del lado de specIR la comprobación de documentos y pruebas. Fuera: el código de deskops

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar mc-f5: el aviso dispara la puerta que define M1f. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- prueba de punta a punta con un desk de ejemplo

## Done When

_Name the observable condition that makes the task complete._

Cerrar una tarea de prueba deja el elemento implementado y anclado, o un motivo de por qué no
