---
sldb:
  by: agent
  at: '2026-12-13T04:03:23Z'
  authority: generated
  via: create_document
id: task-la-notacion-activity-de-specir-declara-contains-como-nest-para-que-la-vista-traiga-la-contencion-gru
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

# la notación activity de specIR declara contains como nest para que la vista traiga la contención grupo-paso

## Rationale

_Explain why this task exists or the business driver behind it._

Al pasar los exportes de actividad a la vista resuelta (ember/text-exports-rest, 74d4ff4b), la contención grupo→paso no llega como link nest: la notación activity de specIR (src/specir/data/notations/activity.yml) no declara contains, así que esos links quedan en view['skipped'] y los exportes la reconstruyen desde data.group. La notación es de specIR, no de sldb.

## Goal

_Describe the concrete result this task must produce._

Que activity.yml declare el link contains con draw: nest (como component.yml) y los exportes de actividad lean la contención de la vista en vez de data.group.

## Scope

_State what is in scope and what is out of scope._

Dentro: activity.yml; view_activity.py deja de reconstruir desde data.group si la vista la trae; pruebas de exportes de actividad; medir el cambio en el render de graph_ui y en reader-html (un HTML de actividad con grupos antes y después) y decirlo. Fuera: specs de ftcourier u otros repos.

## Implementation Path

_Outline the expected implementation route or affected surface._

Ver component.yml (link contains, draw: nest) y cómo llega nest en la vista resuelta.

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_view_text_exports_rest.py

## Done When

_Name the observable condition that makes the task complete._

Una actividad sintética con grupos resuelve sus grupos como nest en la vista, los exportes la leen de ahí con la misma salida, y el informe dice si cambia el reader-html.
