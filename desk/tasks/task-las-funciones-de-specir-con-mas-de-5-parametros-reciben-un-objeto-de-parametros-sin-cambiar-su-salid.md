---
sldb:
  by: agent
  at: '2026-12-13T15:31:12Z'
  authority: generated
  via: create_document
id: task-las-funciones-de-specir-con-mas-de-5-parametros-reciben-un-objeto-de-parametros-sin-cambiar-su-salid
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

# las funciones de specir con más de 5 parámetros reciben un objeto de parámetros sin cambiar su salida

## Rationale

_Explain why this task exists or the business driver behind it._

ruff PLR0913 marca 35 funciones con más de 5 argumentos (sobre la pila de complejidad int/s8): extract/write.py, react_tsx.py y django_drf.py (5 cada uno), bpmn.py e impact.py (4), cli.py (3), entre otros. Listas largas repetidas son el síntoma de Fowler para Introduce Parameter Object.

## Goal

_Describe the concrete result this task must produce._

Que ruff check --select PLR0913 src no marque nada, sin cambiar salidas ni la API pública (CLI, sldb.plugins, mcp_extension).

## Scope

_State what is in scope and what is out of scope._

Dentro: dataclasses de contexto para los parámetros que viajan juntos; agrupar por las listas repetidas que muestre la medición. Fuera: cambiar firmas públicas del CLI o de la extensión MCP (ahí se usa noqa con motivo si no cabe).

## Implementation Path

_Outline the expected implementation route or affected surface._

ruff PLR0913 para la lista; las pruebas de extract, impact, renderers y CLI como red; salidas de render byte a byte.

## Validation

_List the checks required before this task can close._

- ruff check --select PLR0913 src

## Done When

_Name the observable condition that makes the task complete._

ruff PLR0913 vacío (o noqa justificado en firmas públicas) y las pruebas del área dan igual que en la base.
