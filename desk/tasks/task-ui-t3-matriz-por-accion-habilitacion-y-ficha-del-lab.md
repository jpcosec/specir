---
sldb:
  by: agent
  at: '2026-12-16T19:48:26Z'
  authority: generated
  via: save_document_payload
id: task-ui-t3-matriz-por-accion-habilitacion-y-ficha-del-lab
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- a365898
- tests/ux/test_interface_matrix.py
- rama ui-model (subida, sin integrar a main)
depends_on:
- task-ui-t2-notacion-ifml-y-vistas-de-interfaz
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T3 matriz por accion habilitacion y ficha del lab

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Del store salen la matriz por acción en JSON con esquema, la habilitación y la ficha del lab

## Scope

_State what is in scope and what is out of scope._

src/specir/ux, cli

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/ux/test_interface_matrix.py

## Done When

_Name the observable condition that makes the task complete._

La matriz cumple su esquema y existe, disponible y permitida se responden por separado
