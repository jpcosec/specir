---
sldb:
  by: agent
  at: '2026-12-16T19:13:29Z'
  authority: generated
  via: create_document
id: task-ui-t4-tareas-de-pantalla-desde-el-modelo
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-ui-t3-matriz-por-accion-habilitacion-y-ficha-del-lab
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T4 tareas de pantalla desde el modelo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Cada pantalla produce su tarea con Validation mínima, más una fase final

## Scope

_State what is in scope and what is out of scope._

src/specir/ux

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/ux/test_interface_tasks.py

## Done When

_Name the observable condition that makes the task complete._

Los payloads los acepta deskops add task y ninguna micro trae comandos de la fase final
