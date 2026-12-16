---
sldb:
  by: agent
  at: '2026-12-16T03:19:48Z'
  authority: generated
  via: create_document
id: task-la-prueba-de-lectura-del-mcp-vuelve-a-pasar-leer-por-todas-las-herramientas-no-cambia-ningun-store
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

# la prueba de lectura del mcp vuelve a pasar leer por todas las herramientas no cambia ningun store

## Rationale

_Explain why this task exists or the business driver behind it._

tests/test_mcp_extension.py::test_reading_through_every_tool_leaves_every_store_untouched falla en dos suites completas (sobre ember/sldb-api-root-c con sldb 3bad011f5 y sobre 946355c con sldb 11f8a7dc4): leer por todas las herramientas del server cambia el digest de la copia o de un store enlazado. Ninguna de las dos ramas tocó lógica de mcp, así que el cambio viene de sldb o de la prueba.

## Goal

_Describe the concrete result this task must produce._

Saber qué archivo cambia y por qué; si sldb escribe al leer, nota a sldb con el caso mínimo; si es la prueba (p. ej. un archivo derivado que no debería contar), arreglarla sin esconder escrituras reales.

## Scope

_State what is in scope and what is out of scope._

tests/test_mcp_extension.py, tests/conftest.py (copy_digest).

## Implementation Path

_Outline the expected implementation route or affected surface._

Correr solo esa prueba contra sldb origin/main, imprimir qué rutas difieren entre copy_digest antes y después.

## Validation

_List the checks required before this task can close._

- pytest de tests/test_mcp_extension.py.

## Done When

_Name the observable condition that makes the task complete._

La prueba pasa contra sldb main sin dejar de detectar una escritura real, o hay nota en sldb con el caso mínimo y la prueba queda xfail con la referencia.
