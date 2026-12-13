---
sldb:
  by: agent
  at: '2026-12-13T05:12:37Z'
  authority: generated
  via: create_document
id: task-specir-lee-event-y-cond-de-las-transiciones-de-state-en-vez-de-on-y-guard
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

# specIR lee event y cond de las transiciones de state en vez de on y guard

## Rationale

_Explain why this task exists or the business driver behind it._

sldb f25f58d24 pasó el modelo state a los términos de SCXML 1.0; la vista resuelta trae event y cond en attributes y, de forma transitoria, on y guard como alias. p2 retira los alias cuando specIR lea los nombres nuevos.

## Goal

_Describe the concrete result this task must produce._

Que los exportadores y lo que lea transiciones de state en specIR use event/cond (y type internal/external donde aplique), sin depender de on/guard.

## Scope

_State what is in scope and what is out of scope._

Dentro: renderers de state (view_plantuml, view_mermaid, view_d2 y los de IR que lean la vista), json, compilers/state si lee la vista, specs de prueba que escriban on/guard, y la ayuda que avisaba de entrecomillar on. Fuera: los exportadores SCXML (tarea aparte, sale del drawer después).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer sldb f25f58d24 (CHANGELOG, modelo state, vista resuelta) en origin/main. grep on/guard en src/specir.

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_state_exports.py

## Done When

_Name the observable condition that makes the task complete._

Con sldb main, los exportes de state salen iguales leyendo event/cond, y una vista sin on/guard (solo event/cond) también funciona.
