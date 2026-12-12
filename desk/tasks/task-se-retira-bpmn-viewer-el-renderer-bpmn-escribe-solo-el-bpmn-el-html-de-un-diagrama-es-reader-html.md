---
sldb:
  by: agent
  at: '2026-12-12T18:31:00Z'
  authority: generated
  via: create_document
id: task-se-retira-bpmn-viewer-el-renderer-bpmn-escribe-solo-el-bpmn-el-html-de-un-diagrama-es-reader-html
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

# se retira bpmn_viewer: el renderer bpmn escribe solo el .bpmn, el HTML de un diagrama es reader-html

## Rationale

_Explain why this task exists or the business driver behind it._

ftcourier migró su panel a reader-html (ftcourier#119 d2663de, #120 056a413 sacó los .bpmn.html del repo; make check 647 en verde) y confirmó que puede retirarse el visor: make specs sigue usando --renderer bpmn solo por el .bpmn. Con esto el HTML de un diagrama sale solo del modo lector de graph_ui.

## Goal

_Describe the concrete result this task must produce._

Que specIR no tenga visor BPMN propio: --renderer bpmn escribe el .bpmn y nada más.

## Scope

_State what is in scope and what is out of scope._

Dentro: borrar src/specir/visual/renderers/bpmn_viewer.py, la escritura del .bpmn.html en render_file (_write_bpmn), lo que solo él usaba, sus pruebas y menciones en docs/skill; bpmn_palette.py se queda si bpmn.py o la notación lo usan. Fuera: el XML BPMN (bpmn.py) y reader-html.

## Implementation Path

_Outline the expected implementation route or affected surface._

grep de bpmn_viewer y .bpmn.html en src, tests, skills y docs. Prueba: render bpmn de una actividad con carriles escribe solo <stem>.bpmn.

## Validation

_List the checks required before this task can close._

- pytest tests/visual

## Done When

_Name the observable condition that makes the task complete._

No existe bpmn_viewer; --renderer bpmn deja solo el .bpmn; la suite no tiene fallos nuevos.
