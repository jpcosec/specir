---
sldb:
  by: agent
  at: '2026-12-16T19:49:05Z'
  authority: generated
  via: save_document_payload
id: task-ui-t5-contrato-de-los-datos-de-demo
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references:
- 82fdf41
- tests/ux/test_interface_contract.py
- rama ui-model (subida, sin integrar a main)
depends_on:
- task-ui-t3-matriz-por-accion-habilitacion-y-ficha-del-lab
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T5 contrato de los datos de demo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Los ejemplos se validan contra el esquema de cada operación

## Scope

_State what is in scope and what is out of scope._

src/specir/ux

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/ux/test_interface_contract.py

## Done When

_Name the observable condition that makes the task complete._

Un ejemplo incompleto falla y el completo pasa
