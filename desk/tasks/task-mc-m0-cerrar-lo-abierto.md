---
sldb:
  by: agent
  at: '2026-12-17T13:57:28Z'
  authority: generated
  via: create_document
id: task-mc-m0-cerrar-lo-abierto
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

desk; tests/ux/test_interface_models.py (su import solo funciona si otro test corrió antes); documentación de interfaz (T7). Fuera: modelos nuevos

## Implementation Path

_Outline the expected implementation route or affected surface._

Microtareas y orden en desk/drawer/plans/modelo-coherente/README.md, sección M0. Cada micro valida solo con el test que toca.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/ux/test_interface_models.py
- deskops list tasks --root .

## Done When

_Name the observable condition that makes the task complete._

T1 a T7 de interfaz están cerradas y cada nota del inbox tiene su ack o su tarea
