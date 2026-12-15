---
sldb:
  by: agent
  at: '2026-12-15T02:43:45Z'
  authority: generated
  via: create_document
id: task-specir-expone-la-tool-mcp-de-solo-lectura-specir-controls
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

# specIR expone la tool MCP de solo lectura specir_controls

## Rationale

_Explain why this task exists or the business driver behind it._

Plan desk/drawer/plans/graph-ui-diccionario-de-componentes, nodo T10 (VIVO): mcp_extension.register solo registra specir_types/nodes/rules/impact.

## Goal

_Describe the concrete result this task must produce._

Tool specir_controls (solo lectura) que lista controles con localizador por vista, paginada como las demas.

## Scope

_State what is in scope and what is out of scope._

src/specir/mcp_extension.py y tests/test_mcp_extension.py.

## Implementation Path

_Outline the expected implementation route or affected surface._

Seguir el patron de specir_nodes; reusar la proyeccion de ux dictionary si ya existe.

## Validation

_List the checks required before this task can close._

- pytest tests/test_mcp_extension.py en rama y base.

## Done When

_Name the observable condition that makes the task complete._

La tool aparece en list_tools y devuelve los controles de un store sintetico; el test de lectura que no escribe la incluye.
