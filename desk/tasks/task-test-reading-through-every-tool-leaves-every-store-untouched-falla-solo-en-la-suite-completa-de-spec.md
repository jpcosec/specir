---
sldb:
  by: agent
  at: '2026-12-13T11:30:30Z'
  authority: generated
  via: create_document
id: task-test-reading-through-every-tool-leaves-every-store-untouched-falla-solo-en-la-suite-completa-de-spec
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

# test_reading_through_every_tool_leaves_every_store_untouched falla solo en la suite completa de specIR

## Rationale

_Explain why this task exists or the business driver behind it._

Con el store deskops sintético (2ab0040), la suite completa en robocop2 dio 1 fallo en esa prueba; sola pasa, y test_mcp_extension + test_mcp_undo + test_capabilities_as_nodes juntos pasan 27/27; todo tests/ sin tests/visual pasa 183/183. Parece dependiente de carga o de algo que escribe en un .sldb/ (residente, refresh de índice) entre los dos digests.

## Goal

_Describe the concrete result this task must produce._

Que la prueba pase de forma estable en la suite completa, o que el digest excluya con criterio lo que sldb escribe legítimamente al leer (y decirlo).

## Scope

_State what is in scope and what is out of scope._

Dentro: obtener el mensaje del fallo (qué archivo cambió en el digest), y arreglar la causa en la prueba o pedir a sldb por nota si una lectura escribe. Fuera: borrar la aserción.

## Implementation Path

_Outline the expected implementation route or affected surface._

Correr la suite completa con el mensaje entero (-rfE sin recortar) o reproducir bajo carga; mirar tree_digest y qué difiere.

## Validation

_List the checks required before this task can close._

- pytest tests/test_mcp_extension.py

## Done When

_Name the observable condition that makes the task complete._

Dos suites completas seguidas pasan esa prueba.
