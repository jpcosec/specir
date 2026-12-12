---
sldb:
  by: agent
  at: '2026-12-12T21:44:59Z'
  authority: generated
  via: create_document
id: task-un-diagrama-de-anillos-concentricos-por-ejes-se-declara-como-notacion-o-vista-y-lo-dibuja-graph-ui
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

# un diagrama de anillos concéntricos por ejes se declara como notación o vista y lo dibuja graph_ui

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de sldb 20261127-211434 (pedido de JP): sldb/docs/spec/piezas.html es un diagrama hecho a mano en d3 que ordenó bien el spec: piezas en anillos concéntricos (el anillo da la posición radial por un eje ordenado), con color, forma y contorno de otros ejes, y dependencias como líneas. Por regla del workspace un diagrama se declara y lo dibuja graph_ui.

## Goal

_Describe the concrete result this task must produce._

Que ese tipo de diagrama salga de datos del store (átomos con tags por eje y RelationDoc de dependencias) declarado como notación o vista, sin código por diagrama.

## Scope

_State what is in scope and what is out of scope._

Dentro: decidir notación nueva o vista con layout radial; cómo una vista declara qué eje va a posición, color, forma y contorno; si graph_ui necesita un layout radial por anillos (pedido por su inbox). Fuera: dibujarlo en specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer sldb/docs/spec/piezas.md y piezas.html (14b25805a) y docs/architecture/notations-and-views.md.

## Validation

_List the checks required before this task can close._

- pendiente de diseño

## Done When

_Name the observable condition that makes the task complete._

Las piezas del spec de sldb se ven en anillos desde graph_ui a partir del store.
