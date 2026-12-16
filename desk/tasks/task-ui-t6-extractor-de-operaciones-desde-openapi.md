---
sldb:
  by: agent
  at: '2026-12-16T19:49:20Z'
  authority: generated
  via: save_document_payload
id: task-ui-t6-extractor-de-operaciones-desde-openapi
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- f14db2a
- tests/extract/test_openapi_extraction.py
- rama ui-model (subida, sin integrar a main)
depends_on:
- task-ui-t1-modelos-relaciones-y-reglas-de-interfaz
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T6 extractor de operaciones desde OpenAPI

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Las operaciones de un OpenAPI entran al store con servicio, permiso y esquemas

## Scope

_State what is in scope and what is out of scope._

src/specir/extract, cli

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/extract/test_openapi_extraction.py

## Done When

_Name the observable condition that makes the task complete._

Extraer dos veces no cambia nada
