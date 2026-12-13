---
sldb:
  by: agent
  at: '2026-12-13T12:31:32Z'
  authority: generated
  via: create_document
id: task-specir-queda-sin-avisos-de-ruff-en-src-imports-sin-uso-variable-muerta-en-impact-e701-e741-e402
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

# specIR queda sin avisos de ruff en src (imports sin uso, variable muerta en impact, E701, E741, E402)

## Rationale

_Explain why this task exists or the business driver behind it._

ruff check src da 43 avisos: F401 en install.py y renderers/__init__.py, F841 nodes sin uso en impact.nodes_for_files, F541, 22 E701, 7 E741, 7 E402.

## Goal

_Describe the concrete result this task must produce._

ruff check src sin avisos, sin cambiar comportamiento.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/. Fuera: cambiar reglas de ruff para silenciar.

## Implementation Path

_Outline the expected implementation route or affected surface._

ruff check --output-format concise src; arreglar a mano lo que no sea --fix seguro; revisar que F841 en impact no esconda un bug.

## Validation

_List the checks required before this task can close._

- ruff check src

## Done When

_Name the observable condition that makes the task complete._

ruff check src sale limpio y las pruebas del área tocada pasan igual que en la base.
