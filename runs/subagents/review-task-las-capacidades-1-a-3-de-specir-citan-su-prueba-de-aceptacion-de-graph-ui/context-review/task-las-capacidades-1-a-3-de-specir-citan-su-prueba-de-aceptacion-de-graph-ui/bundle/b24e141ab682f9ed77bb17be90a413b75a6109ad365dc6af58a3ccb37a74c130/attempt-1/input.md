FILE:desk/tasks/task-las-capacidades-1-a-3-de-specir-citan-su-prueba-de-aceptacion-de-graph-ui.md
---
sldb:
  by: agent
  at: '2026-12-18T06:49:01Z'
  authority: generated
  via: create_document
id: task-las-capacidades-1-a-3-de-specir-citan-su-prueba-de-aceptacion-de-graph-ui
status: draft
summary: ''
tags:
- topic:capacidades
current_node: ritual-execution
history: []
references:
- task-las-capacidades-1-a-6-de-specir-citan-la-prueba-que-las-acredita
- a10a67f5
depends_on: []
pills: []
files:
- specir/capabilities/materialization-capacidad-1-ver-los-8-tipos-de-diagrama.md
- specir/capabilities/materialization-capacidad-2-navegar-el-catalogo-por-categoria.md
- specir/capabilities/materialization-capacidad-3-abrir-un-nodo-y-ver-su-documento.md
- specir/edges/capacidad-1-ver-los-8-tipos-de-diagrama-accepted-by.md
- specir/edges/capacidad-2-navegar-el-catalogo-por-categoria-accepted-by.md
- specir/edges/capacidad-3-abrir-un-nodo-y-ver-su-documento-accepted-by.md
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Las capacidades 1 a 3 de specIR citan su prueba de aceptacion de graph_ui

## Rationale

_Explain why this task exists or the business driver behind it._

graph_ui escribió las pruebas de aceptación de las capacidades 1, 2 y 3 (graph_ui fb4054d, nota del 2026-12-18 03:39). Pasan: 11 passed el 2026-12-18. specIR las cita como citó la 6 (a10a67f5). La 4 y la 5 no tienen prueba porque la UI todavía no las hace: siguen marcadas.

## Goal

_Describe the concrete result this task must produce._

deskops doctor deja de marcar las capacidades 1, 2 y 3 en rule-specir-capability-has-an-acceptance-test. Solo quedan la 4 y la 5.

## Scope

_State what is in scope and what is out of scope._

specIR: tres materializaciones en specir/capabilities y tres RelationDoc en specir/edges, todos creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1. Fuera: las pruebas de graph_ui y las capacidades 4 y 5.

## Implementation Path

_Outline the expected implementation route or affected surface._

Igual que la capacidad 6: specir/capabilities/materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html.md y specir/edges/capacidad-6-incrustar-un-diagrama-como-svg-o-html-accepted-by.md son el modelo.
0. Correr las tres pruebas en graph_ui; si una falla, detenerse y reportarlo.
1. Capacidad 1: materialización specir/capabilities/materialization-capacidad-1-ver-los-8-tipos-de-diagrama.md (id materialization-capacidad-1-ver-los-8-tipos-de-diagrama, source_atoms [CapabilityDoc:capacidad-1-ver-los-8-tipos-de-diagrama], target_kind test, target_identity graph_ui:tests/e2e_acceptance_diagram_types.py, validation ["cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_diagram_types.py"], tags [system:ir, topic:capacidades]) y RelationDoc specir/edges/capacidad-1-ver-los-8-tipos-de-diagrama-accepted-by.md (title "capacidad-1-ver-los-8-tipos-de-diagrama accepted_by materialization-capacidad-1-ver-los-8-tipos-de-diagrama", source_id CapabilityDoc:capacidad-1-ver-los-8-tipos-de-diagrama, target_id MaterializationContractDoc:materialization-capacidad-1-ver-los-8-tipos-de-diagrama, relation_type accepted_by, attributes {origen: declarado, verificacion: sin_verificar}).
2. Capacidad 2: materialización specir/capabilities/materialization-capacidad-2-navegar-el-catalogo-por-categoria.md (id materialization-capacidad-2-navegar-el-catalogo-por-categoria, source_atoms [CapabilityDoc:capacidad-2-navegar-el-catalogo-por-categoria], target_kind test, target_identity graph_ui:tests/e2e_acceptance_catalog_category.py, validation ["cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_catalog_category.py"], tags [system:ir, topic:capacidades]) y RelationDoc specir/edges/capacidad-2-navegar-el-catalogo-por-categoria-accepted-by.md (title "capacidad-2-navegar-el-catalogo-por-categoria accepted_by materialization-capacidad-2-navegar-el-catalogo-por-categoria", source_id CapabilityDoc:capacidad-2-navegar-el-catalogo-por-categoria, target_id MaterializationContractDoc:materialization-capacidad-2-navegar-el-catalogo-por-categoria, relation_type accepted_by, attributes {origen: declarado, verificacion: sin_verificar}).
3. Capacidad 3: materialización specir/capabilities/materialization-capacidad-3-abrir-un-nodo-y-ver-su-documento.md (id materialization-capacidad-3-abrir-un-nodo-y-ver-su-documento, source_atoms [CapabilityDoc:capacidad-3-abrir-un-nodo-y-ver-su-documento], target_kind test, target_identity graph_ui:tests/e2e_acceptance_node_document.py, validation ["cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_node_document.py"], tags [system:ir, topic:capacidades]) y RelationDoc specir/edges/capacidad-3-abrir-un-nodo-y-ver-su-documento-accepted-by.md (title "capacidad-3-abrir-un-nodo-y-ver-su-documento accepted_by materialization-capacidad-3-abrir-un-nodo-y-ver-su-documento", source_id CapabilityDoc:capacidad-3-abrir-un-nodo-y-ver-su-documento, target_id MaterializationContractDoc:materialization-capacidad-3-abrir-un-nodo-y-ver-su-documento, relation_type accepted_by, attributes {origen: declarado, verificacion: sin_verificar}).
4. deskops doctor: las capacidades marcadas son solo la 4 y la 5.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_diagram_types.py tests/e2e_acceptance_catalog_category.py tests/e2e_acceptance_node_document.py
- cd /home/jp/proyectos/SLDB_1/specir && deskops doctor --root . 2>&1 | grep -o "rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]" | grep -o "capacidad-[0-9]" | sort -u

## Done When

_Name the observable condition that makes the task complete._

Pasan las tres pruebas de graph_ui y la segunda validación lista solo capacidad-4 y capacidad-5.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:instruccion
Cold-bundle de la tarea task-las-capacidades-1-a-3-de-specir-citan-su-prueba-de-aceptacion-de-graph-ui: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
