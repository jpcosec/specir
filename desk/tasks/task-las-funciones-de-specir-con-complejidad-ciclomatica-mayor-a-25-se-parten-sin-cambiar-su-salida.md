---
sldb:
  by: agent
  at: '2026-12-13T13:00:18Z'
  authority: generated
  via: create_document
id: task-las-funciones-de-specir-con-complejidad-ciclomatica-mayor-a-25-se-parten-sin-cambiar-su-salida
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# las funciones de specIR con complejidad ciclomática mayor a 25 se parten sin cambiar su salida

## Rationale

_Explain why this task exists or the business driver behind it._

lizard -C 25 src marca work_documents_for_files (impact.py, CCN 38), state_export_from_view (state_export_model.py, 34), view_d2._activity (29) y scxml._state_el (28), entre otras. Medido con la herramienta, no a ojo (instrucción del usuario).

## Goal

_Describe the concrete result this task must produce._

Que lizard -l python -C 25 -w src no marque ninguna función, con la salida de cada exporte y de impact idéntica.

## Scope

_State what is in scope and what is out of scope._

Dentro: partir esas funciones (extraer por caso o tabla de despacho donde la medición muestre cadenas de if por tipo). Fuera: cambiar salidas o formatos.

## Implementation Path

_Outline the expected implementation route or affected surface._

lizard -l python -C 25 -w src para la lista; refactor con las pruebas del área como red.

## Validation

_List the checks required before this task can close._

- lizard -l python -C 25 -w src

## Done When

_Name the observable condition that makes the task complete._

lizard -l python -C 25 -w src sale vacío y las pruebas de impact, state, scxml y d2 pasan igual que en la base.
