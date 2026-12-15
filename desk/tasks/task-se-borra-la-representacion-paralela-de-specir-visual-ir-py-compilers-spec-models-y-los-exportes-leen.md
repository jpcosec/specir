---
sldb:
  by: agent
  at: '2026-12-15T02:43:53Z'
  authority: generated
  via: create_document
id: task-se-borra-la-representacion-paralela-de-specir-visual-ir-py-compilers-spec-models-y-los-exportes-leen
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

# se borra la representacion paralela de specIR (visual/ir.py, compilers, spec_models) y los exportes leen solo la vista resuelta

## Rationale

_Explain why this task exists or the business driver behind it._

Plan specir-plugin-de-sldb nodo R2: la tarea a38e20f paso los exportes a la vista resuelta, pero visual/ir.py, visual/compilers y spec_models.py siguen y 23 modulos los importan (auditoria e8-109).

## Goal

_Describe the concrete result this task must produce._

Ningun modulo de specIR importa visual/ir, compilers ni spec_models; esos archivos no existen; las salidas no cambian.

## Scope

_State what is in scope and what is out of scope._

src/specir/visual y sus tests.

## Implementation Path

_Outline the expected implementation route or affected surface._

Por cada importador, pasarlo a la vista resuelta (sldb.api.resolve_view) o a lo que ya use render_file.py:59; borrar al final.

## Validation

_List the checks required before this task can close._

- pytest tests/visual en rama y base; suite completa en la integracion.

## Done When

_Name the observable condition that makes the task complete._

test ! -e src/specir/visual/ir.py; grep sin imports; suite de visual igual que la base.
