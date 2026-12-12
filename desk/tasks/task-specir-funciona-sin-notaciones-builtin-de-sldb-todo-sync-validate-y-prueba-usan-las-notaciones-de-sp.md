---
sldb:
  by: agent
  at: '2026-12-12T20:10:40Z'
  authority: generated
  via: create_document
id: task-specir-funciona-sin-notaciones-builtin-de-sldb-todo-sync-validate-y-prueba-usan-las-notaciones-de-sp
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

# specIR funciona sin notaciones builtin de sldb: todo sync, validate y prueba usan las notaciones de specIR por ruta

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 30b8df2ae retiró sus 8 notaciones builtin. Con sldb main, la suite de specIR main tiene 35 fallos nuevos (base de int/stack4): SpecSync.sync sin notation deja el SpecDoc sin notación ('has no notation'), el validate/sync del catálogo pasa nombres (activity, deployment) que sldb ya no resuelve (UnknownNotationError) y una prueba parchea sldb.notations.builtin_notations, que ya no existe. 8b55128 (rama int/no-builtin) arregla render_file y las pruebas de vista: quedan 11.

## Goal

_Describe the concrete result this task must produce._

Que specIR main pase su suite con sldb main sin notaciones builtin: ningún camino pide a sldb una notación por nombre que specIR no le haya dado por ruta o sembrado.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir (catálogo: validate/sync con nombres de notación -> ruta de specIR o NotationDoc sembrado; projections; cualquier SpecSync o sldb notations sync sin notación) y tests (helpers de sync, la prueba que parchea builtin_notations). Fuera: cambiar sldb.

## Implementation Path

_Outline the expected implementation route or affected surface._

Base: int/no-builtin (8b55128). Los 11 restantes: tests/visual/test_visual_projections.py (5), test_catalog.py (4), test_render_cases.py (2). Usar specir.own_notations (own_notation_path, default_notation_for_spec).

## Validation

_List the checks required before this task can close._

- pytest tests/visual

## Done When

_Name the observable condition that makes the task complete._

tests/visual completa sin fallos que no estén también en la base con sldb anterior a 30b8df2ae; ningún import de builtin_notations ni DEFAULT_NOTATIONS de sldb.
