---
sldb:
  by: agent
  at: '2026-12-16T19:49:36Z'
  authority: generated
  via: save_document_payload
id: task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- rama ui-model (subida, sin integrar a main)
- 'pendiente: actualizar las aserciones de tests/test_package_declaration.py, tests/test_install.py
  y tests/models/test_screens_and_navigation.py (tipos, relaciones y glifos nuevos)'
- 'pendiente: comandos en la CLI para matriz, ficha, tareas, contrato y OpenAPI; docs
  y skills/use-specir'
- 'pendiente: suite completa, rebase sobre main, squash y cierre de T1-T7'
depends_on:
- task-ui-t2-notacion-ifml-y-vistas-de-interfaz
- task-ui-t4-tareas-de-pantalla-desde-el-modelo
- task-ui-t5-contrato-de-los-datos-de-demo
- task-ui-t6-extractor-de-operaciones-desde-openapi
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T7 fase final suite completa y documentacion de interfaz

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

La suite completa pasa y el uso desde otro repo queda documentado

## Scope

_State what is in scope and what is out of scope._

tests, docs, skills/use-specir

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 tests

## Done When

_Name the observable condition that makes the task complete._

La suite completa pasa sobre el resultado integrado
