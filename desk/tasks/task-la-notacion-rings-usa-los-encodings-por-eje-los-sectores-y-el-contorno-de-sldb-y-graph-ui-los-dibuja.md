---
sldb:
  by: agent
  at: '2026-12-15T03:31:47Z'
  authority: generated
  via: create_document
id: task-la-notacion-rings-usa-los-encodings-por-eje-los-sectores-y-el-contorno-de-sldb-y-graph-ui-los-dibuja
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

# la notacion rings usa los encodings por eje, los sectores y el contorno de sldb y graph_ui los dibuja

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 643c163cc y 1eebff632 dan lo que faltaba para piezas.html: stroke_style (solid|dashed|open), encodings field->shape|fill|stroke|stroke_style sin producto cruzado, ring_order con sectores ([[0a,0b],1,2]) y DiagramType rings.

## Goal

_Describe the concrete result this task must produce._

La notacion rings de specIR declara forma, color y contorno por eje con encodings (sin los 16 glifos cruzados), el centro partido como sector y diagram_type rings (sin metadata.x-notation); graph_ui dibuja stroke_style y los sectores.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/data/notations/rings.yml, la spec de ejemplo, reader_html.py (quitar el rodeo x-notation) y sus tests. graph_ui: notation-rings.mjs y notation.mjs (sectores, stroke_style) y su test.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer en sldb origin/main los tests de 643c163cc y 1eebff632 para la forma exacta de encodings y sectores.

## Validation

_List the checks required before this task can close._

- pytest de rings en specIR; node --test de notacion en graph_ui; rama y base.

## Done When

_Name the observable condition that makes the task complete._

La spec de ejemplo con estado=abierto dibuja contorno abierto, 0a y 0b como mitades del centro, sin glifos cruzados; tests en los dos repos.
