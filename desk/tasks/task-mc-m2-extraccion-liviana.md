---
sldb:
  by: agent
  at: '2026-12-18T08:21:38Z'
  authority: generated
  via: save_document_payload
id: task-mc-m2-extraccion-liviana
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m1-estado-del-spec-y-anclas
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2 extraccion liviana

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: se copia solo lo esencial y el detalle se lee de lo anclado en O(N)

## Goal

_Describe the concrete result this task must produce._

Lo extraído del código guarda identidad y ancla; el detalle se lee del código

## Scope

_State what is in scope and what is out of scope._

src/specir/extract y readers de kimun-plugin-specir. Definir lo esencial por clase y sacar lo extraído de git

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar mc-f5: qué es lo esencial de cada clase depende del ancla de M1e. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_impact_reaches_work_documents.py

## Done When

_Name the observable condition that makes the task complete._

Nada extraído se versiona y el análisis de impacto del blog da lo mismo que antes
