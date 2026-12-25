FILE:desk/tasks/task-mc-m6-aviso-de-deskops-a-specir.md
---
sldb:
  by: agent
  at: '2026-12-18T12:57:43Z'
  authority: generated
  via: save_document_payload
id: task-mc-m6-aviso-de-deskops-a-specir
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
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

FILE:instruccion
Cold-bundle de la tarea task-mc-m6-aviso-de-deskops-a-specir: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
