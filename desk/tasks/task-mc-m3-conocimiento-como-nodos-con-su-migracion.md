---
sldb:
  by: agent
  at: '2026-12-17T14:29:34Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3-conocimiento-como-nodos-con-su-migracion
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m1-estado-del-spec-y-anclas
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3 conocimiento como nodos con su migracion

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: lo que en deskops eran átomos acá son nodos del grafo; specIR declara un migrate.sh y un migrate.md

## Goal

_Describe the concrete result this task must produce._

Cada tipo de conocimiento estable tiene su clase en la ontología y los átomos existentes se pueden migrar

## Scope

_State what is in scope and what is out of scope._

onto de kimun-plugin-specir; migrate.sh (determinista) y migrate.md (guía para un agente que corrige lo que el script deja pendiente). Fuera: migrar los cinco repos; se ensaya sobre una copia

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar mc-f5: a qué clase va cada átomo depende de la tabla de M1b. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- migrate.sh sobre una copia del desk de specIR
- kimun doctor sobre el resultado

## Done When

_Name the observable condition that makes the task complete._

Sobre una copia del desk de specIR todo átomo queda convertido o listado como pendiente, ninguno se pierde en silencio
