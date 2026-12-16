---
sldb:
  by: agent
  at: '2026-12-16T19:48:06Z'
  authority: generated
  via: save_document_payload
id: task-ui-t2-notacion-ifml-y-vistas-de-interfaz
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- c631097
- tests/notations/test_ifml_notation.py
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

# ui T2 notacion IFML y vistas de interfaz

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

La notación IFML dibuja vistas, estados e instancias

## Scope

_State what is in scope and what is out of scope._

data/notations/ifml.yml, data/views.yaml

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_ifml_notation.py

## Done When

_Name the observable condition that makes the task complete._

Las vistas se resuelven sin documentos sin glifo
