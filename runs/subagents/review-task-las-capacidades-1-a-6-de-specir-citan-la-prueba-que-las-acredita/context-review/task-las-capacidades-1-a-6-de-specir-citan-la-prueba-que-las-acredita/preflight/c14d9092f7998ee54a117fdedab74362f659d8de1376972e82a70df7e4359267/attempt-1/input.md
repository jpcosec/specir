FILE:desk/tasks/task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita.md
---
sldb:
  by: agent
  at: '2026-12-18T01:34:05Z'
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
- specir/capabilities/materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html.md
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

La capacidad 6 cita la prueba de graph_ui que la acredita. Para las capacidades 1 a 5, graph_ui recibe el pedido de una prueba para cada una. Ninguna se retira: siguen pendientes de su prueba.

## Scope

_State what is in scope and what is out of scope._

specir/capabilities, specir/edges y desk/materializations de specIR. Fuera: escribir las pruebas de graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

Revisado el 2026-12-17 contra UIs/graph_ui/tests, leyendo el docstring de cada e2e. Solo la capacidad 6 tiene una prueba que hace lo que dice: UIs/graph_ui/tests/e2e_notation_export.py. Ahí, de un spec sale un .svg y un .html autocontenido que se abren sin servidor. Antes de citarla tiene que pasar en verde con `cd UIs/graph_ui && python -m pytest -q tests/e2e_notation_export.py`; si no pasa, la tarea se detiene y lo reporta.
1. Materialización, con sldb docs create --store .sldb y el modelo MaterializationContractDoc, en specir/capabilities/materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html.md. Usa como modelo specir/capabilities/materialization-capacidad-7-validar-una-spec-y-sincronizarla-al-store.md, con estos campos:
   - id: materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html
   - source_atoms: [CapabilityDoc:capacidad-6-incrustar-un-diagrama-como-svg-o-html]
   - target_kind: test
   - target_identity: graph_ui:tests/e2e_notation_export.py
   - validation: ["cd UIs/graph_ui && python -m pytest -q tests/e2e_notation_export.py"]
   - tags: [system:ir, topic:capacidades]
2. RelationDoc, también con sldb docs create, en specir/edges/capacidad-6-incrustar-un-diagrama-como-svg-o-html-accepted-by.md, con estos campos:
   - source_id: CapabilityDoc:capacidad-6-incrustar-un-diagrama-como-svg-o-html
   - target_id: MaterializationContractDoc:materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html
   - relation_type: accepted_by
   - attributes: {origen: declarado, verificacion: sin_verificar}
3. Una nota con deskops message send --root . --to graph_ui --kind suggestion. Pide una prueba de aceptación por capacidad, con estos títulos:
   - 1 "Ver cualquiera de los 8 tipos de diagrama del store, con su notación"
   - 2 "Navegar el catálogo por categoría": hoy e2e_mindmap_notation.py la prueba con la categoría vacía.
   - 3 "Abrir un nodo y ver su documento, sus átomos y sus referencias"
   - 4 "Anotar un diagrama o un nodo, guardado en el store"
   - 5 "Editar desde el diagrama": hoy e2e_mindmap_doc_edit.py edita desde un diálogo, no desde el diagrama.
   La nota dice que, cuando cada prueba exista, specIR la citará como se citó la 6.
Las capacidades 1 a 5 siguen dando el error de la regla hasta que existan sus pruebas: es el estado verdadero y esta tarea no lo esconde.

## Validation

_List the checks required before this task can close._

- cd ../UIs/graph_ui && python -m pytest -q tests/e2e_notation_export.py
- deskops doctor --root .

## Done When

_Name the observable condition that makes the task complete._

La prueba de la 6 pasa. En la salida de deskops doctor, rule-specir-capability-has-an-acceptance-test ya no nombra a capacidad-6 y sigue nombrando a la 1, 2, 3, 4 y 5 (el doctor no sale limpio, y eso es lo esperado). graph_ui tiene en su inbox la nota con los cinco pedidos.

FILE:instruccion
Revisión en frío preflight de la tarea task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
