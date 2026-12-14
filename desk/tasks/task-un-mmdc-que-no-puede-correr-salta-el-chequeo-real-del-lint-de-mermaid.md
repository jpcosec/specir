---
sldb:
  by: agent
  at: '2026-12-14T13:01:39Z'
  authority: generated
  via: create_document
id: task-un-mmdc-que-no-puede-correr-salta-el-chequeo-real-del-lint-de-mermaid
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

# un mmdc que no puede correr salta el chequeo real del lint de Mermaid

## Rationale

_Explain why this task exists or the business driver behind it._

Con robocop2 cargado, el Chromium headless de mmdc se queda sin tiempo y lint_mermaid devolvía 'mmdc could not run ...; skipping real-parser check' como problema: 7 pruebas de specIR fallaban en main sin que el diagrama tuviera nada.

## Goal

_Describe the concrete result this task must produce._

Timeout u OSError de mmdc = RuntimeWarning y lint sin ese problema, igual que sin mmdc.

## Scope

_State what is in scope and what is out of scope._

Dentro: visual/lint_mermaid.py y su prueba.

## Implementation Path

_Outline the expected implementation route or affected surface._

warnings.warn y return [] en el except.

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_lint_mermaid.py

## Done When

_Name the observable condition that makes the task complete._

Prueba nueva con TimeoutExpired y OSError pasa; ruff limpio.
