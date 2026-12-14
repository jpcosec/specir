---
sldb:
  by: agent
  at: '2026-12-14T06:01:44Z'
  authority: generated
  via: create_document
id: task-specir-queda-sin-clones-de-codigo-en-src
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

# specIR queda sin clones de código en src

## Rationale

_Explain why this task exists or the business driver behind it._

jscpd --min-lines 6 encuentra 12 clones exactos (119 líneas, 0.81%) en src: renderers de vista (view_mermaid 19 líneas, view_d2, view_plantuml, view_class), renderers de archivo (d2, mermaid, plantuml, vega) y extract/react_tsx.

## Goal

_Describe the concrete result this task must produce._

jscpd --min-lines 6 sin clones en src, con las salidas idénticas.

## Scope

_State what is in scope and what is out of scope._

Dentro: los archivos con clones. Fuera: tests y data.

## Implementation Path

_Outline the expected implementation route or affected surface._

Extraer cada clon a un helper compartido; comparar las salidas de todos los renderers byte a byte con la base.

## Validation

_List the checks required before this task can close._

- pytest tests/visual tests/test_extract*.py

## Done When

_Name the observable condition that makes the task complete._

jscpd sin clones en src, ruff y lizard -C 15 limpios, renders idénticos y pruebas de visual y extract iguales a la base.
