---
sldb:
  by: agent
  at: '2026-12-12T21:44:44Z'
  authority: generated
  via: create_document
id: task-los-exportes-d2-y-plantuml-respetan-la-contencion-de-boundary-los-colores-neutrales-de-style-kinds-y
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

# los exportes d2 y plantuml respetan la contención de boundary, los colores neutrales de style.kinds y los ids con guion

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de mepu 20261209-164426 (spec component con style.kinds y boundaries con contains): (1) d2 dibuja cada miembro de un boundary dos veces (dentro con el id, suelto con su label; las flechas van al suelto) y no emite colores de style.kinds; (2) plantuml solo lee style.kinds.<kind>.plantuml, no las claves neutrales fill/stroke que usa mermaid, y aun así el PNG/SVG sale gris; (3) plantuml falla con ids con guion (ZONA-afuera).

## Goal

_Describe the concrete result this task must produce._

Que d2 y plantuml dibujen un componente con boundaries y style.kinds igual que mermaid: cada miembro una vez dentro de su contenedor, con los colores neutrales, y con ids con guion.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/visual/renderers/view_d2.py, view_plantuml.py (desde 64a0eef leen la vista resuelta para component) y lo que haga falta en d2.py/plantuml.py; pruebas con un spec sintético (boundary con contains, style.kinds con fill/stroke, ids con guion). Fuera: specs de mepu; cambiar sldb (si la vista no trae algo, nota).

## Implementation Path

_Outline the expected implementation route or affected surface._

Reproducir con un spec sintético. Para ids con guion, sanitizar el identificador del motor y conservar el label. Validar la salida con d2 y plantuml si están instalados (si no, con su sintaxis).

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_view_d2.py tests/visual/test_view_plantuml.py

## Done When

_Name the observable condition that makes the task complete._

El spec sintético sale en d2 y plantuml con cada miembro una sola vez dentro de su boundary, con fill/stroke de style.kinds, y plantuml acepta ids con guion.
