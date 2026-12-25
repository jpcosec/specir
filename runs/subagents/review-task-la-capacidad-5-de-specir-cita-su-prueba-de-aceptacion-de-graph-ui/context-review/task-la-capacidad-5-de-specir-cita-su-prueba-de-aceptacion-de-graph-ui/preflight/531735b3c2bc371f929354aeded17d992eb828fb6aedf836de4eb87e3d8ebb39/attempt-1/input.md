FILE:desk/tasks/task-la-capacidad-5-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui.md
---
sldb:
  by: agent
  at: '2026-12-18T07:38:18Z'
  authority: generated
  via: create_document
id: task-la-capacidad-5-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui
status: draft
summary: ''
tags:
- topic:capacidades
current_node: ritual-execution
history: []
references:
- task-las-capacidades-1-a-3-de-specir-citan-su-prueba-de-aceptacion-de-graph-ui
- 88c42d3e
depends_on: []
pills: []
files:
- specir/capabilities/materialization-capacidad-5-editar-desde-el-diagrama.md
- specir/edges/capacidad-5-editar-desde-el-diagrama-accepted-by.md
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# La capacidad 5 de specIR cita su prueba de aceptacion de graph_ui

## Rationale

_Explain why this task exists or the business driver behind it._

graph_ui escribió la prueba de la capacidad 5, editar desde el diagrama (graph_ui 8e487eb, nota del 2026-12-18 04:23). Pasa: 2 passed el 2026-12-18. specIR la cita igual que citó la 1, la 2, la 3 y la 6.

## Goal

_Describe the concrete result this task must produce._

deskops doctor deja de marcar la capacidad 5 en rule-specir-capability-has-an-acceptance-test. Solo queda la 4.

## Scope

_State what is in scope and what is out of scope._

specIR: una materialización en specir/capabilities y un RelationDoc en specir/edges, creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1. Fuera: la prueba de graph_ui y la capacidad 4.

## Implementation Path

_Outline the expected implementation route or affected surface._

Igual que la capacidad 1: specir/capabilities/materialization-capacidad-1-ver-los-8-tipos-de-diagrama.md y specir/edges/capacidad-1-ver-los-8-tipos-de-diagrama-accepted-by.md son el modelo, campo por campo.
0. Correr la prueba en graph_ui; si falla, detenerse y reportarlo.
1. Materialización specir/capabilities/materialization-capacidad-5-editar-desde-el-diagrama.md (id materialization-capacidad-5-editar-desde-el-diagrama, title "capacidad-5-editar-desde-el-diagrama graph_ui:tests/e2e_acceptance_edit_from_diagram.py", source_atoms [CapabilityDoc:capacidad-5-editar-desde-el-diagrama], target_kind test, target_identity graph_ui:tests/e2e_acceptance_edit_from_diagram.py, intent "La prueba de aceptación de capacidad-5-editar-desde-el-diagrama es tests/e2e_acceptance_edit_from_diagram.py de graph_ui.", validation ["cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_edit_from_diagram.py"], tags [system:ir, topic:capacidades]).
2. RelationDoc specir/edges/capacidad-5-editar-desde-el-diagrama-accepted-by.md (title "capacidad-5-editar-desde-el-diagrama accepted_by materialization-capacidad-5-editar-desde-el-diagrama", source_id CapabilityDoc:capacidad-5-editar-desde-el-diagrama, target_id MaterializationContractDoc:materialization-capacidad-5-editar-desde-el-diagrama, relation_type accepted_by, attributes como JSON {"origen": "declarado", "verificacion": "sin_verificar"}).
3. deskops doctor: solo queda marcada la capacidad 4.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_edit_from_diagram.py
- cd /home/jp/proyectos/SLDB_1/specir && deskops doctor --root . 2>&1 | grep -o "rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]" | grep -o "capacidad-[0-9]" | sort -u

## Done When

_Name the observable condition that makes the task complete._

Pasa la prueba de graph_ui y la segunda validación lista solo capacidad-4.

FILE:instruccion
Revisión en frío preflight de la tarea task-la-capacidad-5-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
