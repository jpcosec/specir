---
sldb:
  by: agent
  at: '2026-12-13T23:30:58Z'
  authority: generated
  via: create_document
id: task-las-pruebas-de-specir-quedan-sin-avisos-de-ruff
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

# las pruebas de specIR quedan sin avisos de ruff

## Rationale

_Explain why this task exists or the business driver behind it._

ruff check tests da 43 avisos: 22 F401 imports sin uso, 18 E741 nombres ambiguos (l, I, O), 2 F841 variables sin uso y 1 E731 lambda asignada. src ya está limpio.

## Goal

_Describe the concrete result this task must produce._

ruff check tests limpio sin cambiar lo que comprueba ninguna prueba.

## Scope

_State what is in scope and what is out of scope._

Dentro: quitar imports y variables sin uso, renombrar variables ambiguas, lambda a def. Fuera: cambiar aserciones o borrar pruebas.

## Implementation Path

_Outline the expected implementation route or affected surface._

ruff --fix para F401; a mano el resto; correr las pruebas tocadas en rama y base.

## Validation

_List the checks required before this task can close._

- ruff check tests; pytest de los archivos tocados

## Done When

_Name the observable condition that makes the task complete._

ruff check tests limpio y las pruebas tocadas dan lo mismo que la base.
