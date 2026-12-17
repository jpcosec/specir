---
sldb:
  by: agent
  at: '2026-12-17T23:44:23Z'
  authority: generated
  via: save_document_payload
id: task-mc-m6-aviso-de-deskops-a-specir
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- 'Contrato acordado con deskops el 2026-12-17 (propuesta: nota 20261217-204248 en
  deskops; respuesta: nota 20261217-204352 en specIR, 5ac9ccd8): una tarea nombra
  en references spec:<id> los elementos que implementa; al cerrarla (closeout commit
  o closeout resolved-by), deskops manda una nota al inbox de specIR, título implementa:
  <id>, con la tarea, el sha de cierre y los elementos, una por cierre; si el aviso
  falla, el cierre no se deshace. specIR corre kimun declare anchors --since <verified-at>
  y las formas de M1f; si cumple, escribe verified-at y avanza con kimun next <id>
  --advance --event implement; si no, contesta por el inbox de deskops qué falta.
  deskops no escribe en kimun ni decide el estado.'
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
