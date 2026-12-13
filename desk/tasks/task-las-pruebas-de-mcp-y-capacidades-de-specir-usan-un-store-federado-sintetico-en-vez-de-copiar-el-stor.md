---
sldb:
  by: agent
  at: '2026-12-13T07:43:24Z'
  authority: generated
  via: create_document
id: task-las-pruebas-de-mcp-y-capacidades-de-specir-usan-un-store-federado-sintetico-en-vez-de-copiar-el-stor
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

# las pruebas de MCP y capacidades de specIR usan un store federado sintético en vez de copiar el store real de deskops

## Rationale

_Explain why this task exists or the business driver behind it._

tests/conftest.py (build_deskops_copy) copia el store real de deskops desde WORKSPACE/deskops. Fuera del checkout del workspace (worktrees en /dev/shm, CI) ese store no está y 22 pruebas (test_mcp_extension, test_mcp_undo, test_capabilities_as_nodes) dan error en el setup; además prueba contra un desk de trabajo, y las pruebas tienen que ser sintéticas con los modelos reales de la biblioteca.

## Goal

_Describe the concrete result this task must produce._

Que esas pruebas armen un store sintético con los modelos de deskops (instalados desde el paquete) y los vínculos que necesitan, sin leer ningún desk real, y pasen desde cualquier checkout.

## Scope

_State what is in scope and what is out of scope._

Dentro: tests/conftest.py (fixtures de copia y federación), las pruebas de MCP, undo y capacidades que dependan de contenido concreto del desk real (reemplazarlo por documentos sintéticos equivalentes). Fuera: código de src/.

## Implementation Path

_Outline the expected implementation route or affected surface._

Ver cómo sldb y deskops arman stores sintéticos en sus pruebas (sldb tests/api, deskops tests); usar sldb.api (init/add_model/install_package) y deskops como paquete.

## Validation

_List the checks required before this task can close._

- pytest tests/test_mcp_extension.py tests/test_mcp_undo.py tests/test_capabilities_as_nodes.py

## Done When

_Name the observable condition that makes the task complete._

Desde un worktree fuera del workspace (sin ../deskops), test_mcp_extension, test_mcp_undo y test_capabilities_as_nodes pasan, y ningún fixture lee WORKSPACE/deskops.
