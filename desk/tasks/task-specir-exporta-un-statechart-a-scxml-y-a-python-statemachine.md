---
sldb:
  by: agent
  at: '2026-12-12T21:45:00Z'
  authority: generated
  via: create_document
id: task-specir-exporta-un-statechart-a-scxml-y-a-python-statemachine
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

# specIR exporta un statechart a SCXML y a python-statemachine

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de Chatbot_Infra 20261202-020219 (punto 5): usar el diagrama state para statecharts que se ejecutan, con exportadores ejecutables (SCXML y YAML de python-statemachine 3.x; opcional JSON de XState). Depende de que el modelo state de sldb tenga regiones paralelas, historia, entry/exit, final con resultado y transiciones internas o sin evento (pedido a sldb).

## Goal

_Describe the concrete result this task must produce._

Que un spec state se exporte a SCXML válido y a python-statemachine, ejecutable.

## Scope

_State what is in scope and what is out of scope._

Dentro: renderers scxml y python-statemachine desde la vista resuelta; pruebas que ejecutan la máquina. Fuera: el modelo state (sldb).

## Implementation Path

_Outline the expected implementation route or affected surface._

SCXML es W3C; validarlo contra su esquema. Esperar la nota de sldb sobre el modelo state.

## Validation

_List the checks required before this task can close._

- pendiente

## Done When

_Name the observable condition that makes the task complete._

Un statechart sintético con compuesto, paralelo e historia se exporta y se ejecuta en python-statemachine.
