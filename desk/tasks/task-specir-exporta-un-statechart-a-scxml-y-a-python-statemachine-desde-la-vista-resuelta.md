---
sldb:
  by: agent
  at: '2026-12-13T05:23:10Z'
  authority: generated
  via: create_document
id: task-specir-exporta-un-statechart-a-scxml-y-a-python-statemachine-desde-la-vista-resuelta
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

# specIR exporta un statechart a SCXML y a python-statemachine desde la vista resuelta

## Rationale

_Explain why this task exists or the business driver behind it._

Sale del drawer (task-specir-exporta-un-statechart-a-scxml-y-a-python-statemachine; nota de Chatbot_Infra 20261202-020219, punto 5): statecharts que se ejecutan. Desbloqueada por sldb f25f58d24, que pasó el modelo state a SCXML 1.0 (parallel, initial, final con donedata, history, onentry/onexit, event/cond/target, type internal/external).

## Goal

_Describe the concrete result this task must produce._

Que un spec state se exporte a SCXML 1.0 válido y a la definición de python-statemachine 3.x, ejecutable.

## Scope

_State what is in scope and what is out of scope._

Dentro: renderers scxml y python-statemachine que leen la vista resuelta (event/cond/type), registrados en render; validación contra el esquema SCXML del W3C; prueba que ejecuta la máquina en python-statemachine. Fuera: el modelo state (sldb); XState JSON (opcional, solo si es trivial).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer sldb f25f58d24 (modelo state) y kimun resources/kimun/vocab/scxml.clj y src/kimun/lib/scxml/machine.cljc como referencia de semántica. Usar la vista resuelta, como view_plantuml.

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_scxml_export.py

## Done When

_Name the observable condition that makes the task complete._

Un statechart sintético con compuesto, paralelo e historia se exporta a SCXML que valida contra el esquema y a python-statemachine, y la máquina se ejecuta pasando por esos estados.
