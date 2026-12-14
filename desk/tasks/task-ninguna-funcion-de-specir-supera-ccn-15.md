---
sldb:
  by: agent
  at: '2026-12-14T00:30:48Z'
  authority: generated
  via: create_document
id: task-ninguna-funcion-de-specir-supera-ccn-15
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

# ninguna función de specIR supera CCN 15

## Rationale

_Explain why this task exists or the business driver behind it._

lizard -C 15 -w src marca 19 funciones (extract, renderers de vista, d2/plantuml, proyecciones, state export, mcp_extension, impact). El umbral 25 ya está limpio.

## Goal

_Describe the concrete result this task must produce._

lizard -C 15 -w src vacío, sin cambiar ninguna salida.

## Scope

_State what is in scope and what is out of scope._

Dentro: extraer helpers, despacho por tabla, objetos de datos. Fuera: cambiar salidas de render, extract o MCP.

## Implementation Path

_Outline the expected implementation route or affected surface._

Medir con lizard; partir; comparar byte a byte las salidas de todos los renderers para todas las fixtures contra una base; pruebas de área en rama y base.

## Validation

_List the checks required before this task can close._

- pytest tests/visual tests/extract tests/test_mcp_extension.py

## Done When

_Name the observable condition that makes the task complete._

lizard -C 15 vacío, ruff limpio, salidas iguales, pruebas de área iguales a la base.
