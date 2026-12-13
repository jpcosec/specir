---
sldb:
  by: agent
  at: '2026-12-13T19:00:17Z'
  authority: generated
  via: create_document
id: task-la-prueba-de-lectura-de-mcp-falla-solo-dentro-de-la-suite-completa-de-specir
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# la prueba de lectura de MCP falla solo dentro de la suite completa de specIR

## Rationale

_Explain why this task exists or the business driver behind it._

Con sldb 10fe1b08c y el verificador corregido, la suite completa de main da 623 passed y 1 failed: test_reading_through_every_tool_leaves_every_store_untouched. Pasa sola, junto a test_capabilities_as_nodes y con todo test_mcp_extension.py: alguna prueba anterior deja un store modificado o un residente vivo.

## Goal

_Describe the concrete result this task must produce._

Encontrar la prueba que contamina y arreglar la causa (en la prueba o en sldb, por nota).

## Scope

_State what is in scope and what is out of scope._

Dentro: bisección por archivos de las pruebas que corren antes; leer el mensaje que dice qué archivo cambió. Fuera: excluir la comparación.

## Implementation Path

_Outline the expected implementation route or affected surface._

Bisección con pytest sobre subconjuntos de tests/ que terminan en test_mcp_extension.py, de a una corrida.

## Validation

_List the checks required before this task can close._

- pytest -q (suite completa)

## Done When

_Name the observable condition that makes the task complete._

La suite completa da 0 fallos.
