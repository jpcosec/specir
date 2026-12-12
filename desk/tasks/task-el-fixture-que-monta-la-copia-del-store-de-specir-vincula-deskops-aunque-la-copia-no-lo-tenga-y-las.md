---
sldb:
  by: agent
  at: '2026-12-12T12:39:55Z'
  authority: generated
  via: create_document
id: task-el-fixture-que-monta-la-copia-del-store-de-specir-vincula-deskops-aunque-la-copia-no-lo-tenga-y-las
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

# El fixture que monta la copia del store de specIR vincula deskops aunque la copia no lo tenga, y las pruebas de MCP vuelven a correr

## Rationale

_Explain why this task exists or the business driver behind it._

tests/conftest.py:244 (mount_copy) llama sldb stores add <deskops> --name deskops --replace, y el sldb actual responde 'No store is linked as deskops': --replace exige un vínculo previo y la copia ya no lo trae. Por eso test_mcp_extension, test_mcp_undo y test_capabilities_as_nodes dan 22 errores en main y nunca corren; lo destapó la integración de 088dd82 (extensión MCP sobre sldb.api.mcp), que quedó sin esas pruebas.

## Goal

_Describe the concrete result this task must produce._

Que mount_copy vincule deskops tanto si la copia ya lo tiene como si no, y que las pruebas de MCP y de capacidades vuelvan a correr y pasar contra sldb de main.

## Scope

_State what is in scope and what is out of scope._

Dentro: tests/conftest.py (mount_copy) y lo que esas pruebas destapen en specIR. Fuera: cambios en sldb (si stores add debería aceptar --replace sin vínculo previo, nota a sldb).

## Implementation Path

_Outline the expected implementation route or affected surface._

Usar --replace solo si el vínculo existe (leer los stores de la copia por sldb.api o por sldb stores list) o quitarlo; correr test_mcp_extension, test_mcp_undo y test_capabilities_as_nodes desde un checkout cuyo ../deskops/.sldb exista; arreglar en specIR lo que fallen por la extensión de 088dd82.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_mcp_extension.py tests/test_mcp_undo.py tests/test_capabilities_as_nodes.py

## Done When

_Name the observable condition that makes the task complete._

test_mcp_extension, test_mcp_undo y test_capabilities_as_nodes corren sin errores de fixture y pasan con sldb y deskops de main.
