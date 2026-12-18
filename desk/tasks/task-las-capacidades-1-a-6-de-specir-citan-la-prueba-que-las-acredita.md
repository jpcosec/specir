---
sldb:
  by: agent
  at: '2026-12-18T00:32:54Z'
  authority: generated
  via: create_document
id: task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files:
- specir/capabilities/capacidad-1-ver-los-8-tipos-de-diagrama.md
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# las capacidades 1 a 6 de specIR citan la prueba que las acredita

## Rationale

_Explain why this task exists or the business driver behind it._

Desde que deskops 0.2.0 corre las reglas de specIR, deskops doctor da error en las capacidades 1 a 6 de specir/capabilities: no tienen accepted_by hacia un MaterializationContractDoc (regla rule-specir-capability-has-an-acceptance-test). Nunca lo tuvieron, porque se cumplen dibujando en graph_ui.

## Goal

_Describe the concrete result this task must produce._

Cada una de las seis capacidades tiene su prueba de aceptación citada, o se retira con su motivo.

## Scope

_State what is in scope and what is out of scope._

specir/capabilities, specir/edges y desk/materializations de specIR. Fuera: escribir las pruebas de graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Por cada capacidad, buscar en UIs/graph_ui/tests una prueba que haga lo que dice su título. 2. Si existe: una materialización hacia ese test, con target_identity graph_ui:<ruta del test>, y un RelationDoc accepted_by como specir/edges/capacidad-7-...-accepted-by.md. 3. Si no existe: pedírsela a graph_ui por su inbox y dejar la capacidad por implementar. Cuando M3 mude las capacidades a kimun, esto viaja con ellas.

## Validation

_List the checks required before this task can close._

- deskops doctor --root .

## Done When

_Name the observable condition that makes the task complete._

deskops doctor no da rule-specir-capability-has-an-acceptance-test.
