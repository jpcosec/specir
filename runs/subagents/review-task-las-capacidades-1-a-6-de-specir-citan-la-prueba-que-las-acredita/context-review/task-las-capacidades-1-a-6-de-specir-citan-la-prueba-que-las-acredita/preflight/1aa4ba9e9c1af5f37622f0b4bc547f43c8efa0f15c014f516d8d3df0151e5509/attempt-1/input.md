FILE:desk/tasks/task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita.md
---
sldb:
  by: agent
  at: '2026-12-18T01:01:25Z'
  authority: generated
  via: save_document_payload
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
- specir/edges/capacidad-6-incrustar-un-diagrama-como-svg-o-html-accepted-by.md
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

Revisado el 2026-12-17 contra UIs/graph_ui/tests, leyendo el docstring de cada e2e. Solo la capacidad 6 (incrustar un diagrama como SVG o HTML estático) tiene una prueba que hace lo que dice: tests/e2e_notation_export.py, donde del spec sale un .svg y un .html autocontenido que se abren sin servidor. Para las otras hay pruebas parecidas que no la acreditan: la 2 se prueba con la categoría vacía en e2e_mindmap_notation.py, y la 5 edita desde un diálogo, no desde el diagrama (e2e_mindmap_doc_edit.py). 1. Para la capacidad 6: una materialización con target_kind test y target_identity graph_ui:tests/e2e_notation_export.py, creada con deskops add materialization. Además, un RelationDoc accepted_by de CapabilityDoc:capacidad-6-incrustar-un-diagrama-como-svg-o-html hacia esa materialización, escrito como specir/edges/capacidad-7-validar-una-spec-y-sincronizarla-al-store-accepted-by.md, que es el modelo. 2. Para las capacidades 1 a 5: una nota al inbox de graph_ui (deskops message send --to graph_ui --kind suggestion) que pide una prueba de aceptación por cada una, con su título y lo que hoy se parece. Esta tarea no inventa pruebas. 3. Mientras graph_ui no las tenga, las cinco siguen dando el error de la regla. Esta tarea cierra con la 6 citada y la nota mandada.

## Validation

_List the checks required before this task can close._

- deskops doctor --root .

## Done When

_Name the observable condition that makes the task complete._

deskops doctor ya no da rule-specir-capability-has-an-acceptance-test para la capacidad 6, y graph_ui tiene en su inbox el pedido de las otras cinco.

FILE:instruccion
Revisión en frío preflight de la tarea task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
