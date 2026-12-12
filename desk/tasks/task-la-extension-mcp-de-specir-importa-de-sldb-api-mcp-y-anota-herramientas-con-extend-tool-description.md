---
sldb:
  by: agent
  at: '2026-12-12T11:47:38Z'
  authority: generated
  via: create_document
id: task-la-extension-mcp-de-specir-importa-de-sldb-api-mcp-y-anota-herramientas-con-extend-tool-description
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
task_type: task.refactor
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# La extensión MCP de specIR importa de sldb.api.mcp y anota herramientas con extend_tool_description, sin tocar _tool_manager

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 8c7f0c407 abrió sldb.api.mcp (serve/build_server con extensions=, READ/CONTENT/RULES, READ_ONLY/PROPOSES/WRITES, DEFAULT_LIMIT/page, AssertEdge/BatchChange/CreateDocument/UpdateDocument, Extension/ServerContext y extend_tool_description). src/specir/mcp_extension.py importa de sldb.mcp.changes, .paging, .registry, .mutability y sldb.mcp.server, y en la línea 215 toca server._tool_manager para anotar propose_changes.

## Goal

_Describe the concrete result this task must produce._

Que specIR llegue a la API MCP de sldb solo por sldb.api.mcp, sin atributos privados.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/mcp_extension.py y tests/test_imports.py (la excepción de EXTENSION pasa a sldb.api.mcp; nadie llega a sldb.mcp). Fuera: el resto de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Reemplazar los imports de sldb.mcp.* por sldb.api.mcp (import perezoso, sldb.api.mcp no está en sldb.api.__all__); usar extend_tool_description(server, 'propose_changes', extra) en vez de server._tool_manager; ajustar la regla de capas; correr las pruebas de MCP contra sldb de main con el extra mcp.

## Validation

_List the checks required before this task can close._

- ! grep -rnE 'from sldb\.mcp|_tool_manager' src/specir
- python -m pytest -q tests/test_imports.py tests/test_cli_mcp.py

## Done When

_Name the observable condition that makes the task complete._

grep -rn 'sldb.mcp\b\|_tool_manager' src/specir devuelve vacío salvo sldb.api.mcp, y las pruebas de MCP y de imports pasan sin fallos nuevos.
