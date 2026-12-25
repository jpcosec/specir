FILE:desk/tasks/task-la-capacidad-4-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui.md
---
sldb:
  by: agent
  at: '2026-12-18T08:11:59Z'
  authority: generated
  via: save_document_payload
id: task-la-capacidad-4-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui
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
- specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md
- specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# La capacidad 4 de specIR cita su prueba de aceptacion de graph_ui

## Rationale

_Explain why this task exists or the business driver behind it._

graph_ui escribió la prueba de la capacidad 4, anotar un diagrama o un nodo (graph_ui 75e4e5f, AnnotationDoc de sldb, W3C Web Annotation; nota del 2026-12-18 04:58). Pasa: 1 passed el 2026-12-18. specIR la cita igual que citó la 1, la 2, la 3, la 5 y la 6.

## Goal

_Describe the concrete result this task must produce._

deskops doctor deja de marcar la capacidad 4 en rule-specir-capability-has-an-acceptance-test. No queda ninguna capacidad marcada: la segunda validación no imprime nada.

## Scope

_State what is in scope and what is out of scope._

specIR: una materialización en specir/capabilities y un RelationDoc en specir/edges, creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1. Fuera: la prueba de graph_ui y la capacidad 5.

## Implementation Path

_Outline the expected implementation route or affected surface._

Igual que la capacidad 1: specir/capabilities/materialization-capacidad-1-ver-los-8-tipos-de-diagrama.md y specir/edges/capacidad-1-ver-los-8-tipos-de-diagrama-accepted-by.md son el modelo, campo por campo.
0. Correr la prueba en graph_ui; si falla, detenerse y reportarlo.
1. Materialización specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md (id materialization-capacidad-4-anotar-un-diagrama-o-un-nodo, title "capacidad-4-anotar-un-diagrama-o-un-nodo graph_ui:tests/e2e_acceptance_annotate.py", source_atoms [CapabilityDoc:capacidad-4-anotar-un-diagrama-o-un-nodo], target_kind test, target_identity graph_ui:tests/e2e_acceptance_annotate.py, intent "La prueba de aceptación de capacidad-4-anotar-un-diagrama-o-un-nodo es tests/e2e_acceptance_annotate.py de graph_ui.", validation ["cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_annotate.py"], tags [system:ir, topic:capacidades]).
2. RelationDoc specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md (title "capacidad-4-anotar-un-diagrama-o-un-nodo accepted_by materialization-capacidad-4-anotar-un-diagrama-o-un-nodo", source_id CapabilityDoc:capacidad-4-anotar-un-diagrama-o-un-nodo, target_id MaterializationContractDoc:materialization-capacidad-4-anotar-un-diagrama-o-un-nodo, relation_type accepted_by, attributes como JSON {"origen": "declarado", "verificacion": "sin_verificar"}).
3. deskops doctor: no queda ninguna capacidad marcada.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_acceptance_annotate.py
- cd /home/jp/proyectos/SLDB_1/specir && deskops doctor --root . 2>&1 | grep -o "rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]" | grep -o "capacidad-[0-9]" | sort -u

## Done When

_Name the observable condition that makes the task complete._

Pasa la prueba de graph_ui y la segunda validación no lista ninguna capacidad.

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
Cold-bundle de la tarea task-la-capacidad-4-de-specir-cita-su-prueba-de-aceptacion-de-graph-ui: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
