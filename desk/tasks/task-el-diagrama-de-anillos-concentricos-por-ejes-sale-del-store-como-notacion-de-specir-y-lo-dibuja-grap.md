---
sldb:
  by: agent
  at: '2026-12-15T02:22:59Z'
  authority: generated
  via: create_document
id: task-el-diagrama-de-anillos-concentricos-por-ejes-sale-del-store-como-notacion-de-specir-y-lo-dibuja-grap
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

# el diagrama de anillos concentricos por ejes sale del store como notacion de specIR y lo dibuja graph_ui

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de JP via nota de sldb 20261127-211434: sldb/docs/spec/piezas.html es un diagrama d3 hecho a mano (piezas en anillos concentricos; el anillo es un eje ordenado; color, forma y contorno por otros ejes). Debe salir de datos del store sin codigo por diagrama (drawer: task-un-diagrama-de-anillos-concentricos-por-ejes...).

## Goal

_Describe the concrete result this task must produce._

Una notacion de specIR (contenido, no codigo) declara: anillo = tag de un eje ordenado, color/forma/contorno = tags de otros ejes, aristas = RelationDoc de dependencia; una spec de ejemplo la usa y graph_ui la dibuja con un layout radial por anillos.

## Scope

_State what is in scope and what is out of scope._

specIR: la notacion y una spec sintetica de ejemplo. graph_ui: el layout radial por anillos en la vista de notacion si no existe (layout declarado por la notacion, no un if por notacion). sldb solo si falta algo generico: nota.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer sldb/docs/spec/piezas.md y piezas.html, sldb/docs/architecture/notations-and-views.md y como graph_ui resuelve layouts (UIs/graph_ui/frontends/mindmap/views/specs/notation/notation-layout.mjs).

## Validation

_List the checks required before this task can close._

- pytest de la notacion en specIR; node --test del layout radial en graph_ui.

## Done When

_Name the observable condition that makes the task complete._

specir diagram render --renderer reader-html de la spec de ejemplo da un HTML con los nodos en anillos segun su eje; prueba sintetica en specIR y en graph_ui.
