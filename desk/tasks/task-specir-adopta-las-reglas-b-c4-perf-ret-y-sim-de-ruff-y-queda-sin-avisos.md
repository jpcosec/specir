---
sldb:
  by: agent
  at: '2026-12-14T08:01:05Z'
  authority: generated
  via: create_document
id: task-specir-adopta-las-reglas-b-c4-perf-ret-y-sim-de-ruff-y-queda-sin-avisos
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

# specIR adopta las reglas B, C4, PERF, RET y SIM de ruff y queda sin avisos

## Rationale

_Explain why this task exists or the business driver behind it._

ruff --select B,SIM,PERF,PIE,RET,C4 da 35 avisos en src (PERF401 11, B905 6, C416/C420 8, B023 3 falsos positivos en bpmn/layout, B007 2, otros). Adoptarlas evita que entren bugs de esas clases.

## Goal

_Describe the concrete result this task must produce._

Las reglas activadas en pyproject y src sin avisos, con las salidas idénticas.

## Scope

_State what is in scope and what is out of scope._

Dentro: src y pyproject.toml. Fuera: tests.

## Implementation Path

_Outline the expected implementation route or affected surface._

Corregir cada aviso; los falsos positivos con noqa y su motivo; zip con strict explícito según el caso.

## Validation

_List the checks required before this task can close._

- pytest tests/visual tests/extract

## Done When

_Name the observable condition that makes the task complete._

ruff check src tests limpio con las reglas nuevas; renders idénticos; pruebas visual y extract iguales a la base.
