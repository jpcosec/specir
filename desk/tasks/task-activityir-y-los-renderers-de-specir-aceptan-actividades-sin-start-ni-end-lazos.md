---
sldb:
  by: agent
  at: '2026-12-12T07:52:31Z'
  authority: generated
  via: create_document
id: task-activityir-y-los-renderers-de-specir-aceptan-actividades-sin-start-ni-end-lazos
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

# ActivityIR y los renderers de specIR aceptan actividades sin start ni end (lazos)

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de sldb 20261211-224752: sldb 2498be811 hizo opcionales start y end en ActivityData; una spec en lazo valida en sldb pero falla al compilar o dibujar en specIR (specir/visual/compilers/activity.py, ActivityIR start: str/end: str).

## Goal

_Describe the concrete result this task must produce._

Que ActivityIR acepte start y end ausentes y que los renderers mermaid, d2, plantuml y bpmn omitan los nodos inicial y final cuando faltan.

## Scope

_State what is in scope and what is out of scope._

Dentro: ActivityIR, el compilador de actividad y los cuatro renderers, con un test de un lazo. Fuera: specs existentes (no cambian) y otros tipos de diagrama.

## Implementation Path

_Outline the expected implementation route or affected surface._

Hacer start/end opcionales en ActivityIR; en cada renderer, emitir los nodos inicial/final solo si existen; test con una actividad en lazo que compila y se dibuja en los cuatro formatos.

## Validation

_List the checks required before this task can close._

- python -m pytest -q

## Done When

_Name the observable condition that makes the task complete._

Una actividad en lazo sin start ni end compila y se dibuja en mermaid, d2, plantuml y bpmn sin nodos inicial/final, y las pruebas existentes siguen pasando.
