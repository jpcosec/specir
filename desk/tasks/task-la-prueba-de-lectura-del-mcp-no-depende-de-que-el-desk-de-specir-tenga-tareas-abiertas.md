---
sldb:
  by: agent
  at: '2026-12-15T15:26:25Z'
  authority: generated
  via: create_document
id: task-la-prueba-de-lectura-del-mcp-no-depende-de-que-el-desk-de-specir-tenga-tareas-abiertas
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

# la prueba de lectura del MCP no depende de que el desk de specir tenga tareas abiertas

## Rationale

_Explain why this task exists or the business driver behind it._

tests/test_mcp_extension.py::test_reading_through_every_tool_leaves_every_store_untouched toma la primera TaskDoc de la copia del store del repo; con el desk de specir sin tareas abiertas (las cerradas se borran) select_documents da [] y la prueba falla con IndexError (suite completa 2026-12-15 contra sldb 8aa8e447e: 544 passed, 1 failed). Las pruebas son sintéticas, nunca dependen de los archivos de trabajo.

## Goal

_Describe the concrete result this task must produce._

La copia sobre la que lee la prueba trae una TaskDoc sintética sembrada antes de medir el digest, o la prueba usa un store sintético.

## Scope

_State what is in scope and what is out of scope._

tests/conftest.py (store_copy o mount_copy) y tests/test_mcp_extension.py.

## Implementation Path

_Outline the expected implementation route or affected surface._

Sembrar con sldb.api (create_document o apply_batch) una TaskDoc mínima en la copia dentro del fixture, antes de copy_digest_before.

## Validation

_List the checks required before this task can close._

- pytest tests/test_mcp_extension.py contra sldb main.

## Done When

_Name the observable condition that makes the task complete._

La prueba pasa con el desk de specir sin tareas; las demás de test_mcp_extension igual que la base.
