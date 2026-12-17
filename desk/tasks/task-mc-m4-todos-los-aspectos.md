---
sldb:
  by: agent
  at: '2026-12-17T14:29:45Z'
  authority: generated
  via: save_document_payload
id: task-mc-m4-todos-los-aspectos
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m1-estado-del-spec-y-anclas
- task-mc-m2-extraccion-liviana
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4 todos los aspectos

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: hay que modelarlos todos, no elegir uno

## Goal

_Describe the concrete result this task must produce._

Todos los aspectos del software están en un modelo coherente

## Scope

_State what is in scope and what is out of scope._

onto de kimun-plugin-specir, una microtarea por aspecto y en serie: API, dominio y herencia, testeo, arquitectura, datos y ETL, políticas y negocio, procesos (con el BPMN que pidió deskops), estilo y componentes, linting

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar M2 y M3: cada aspecto usa el estado, las anclas y las clases que salgan de M1 a M3. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- pytest de kimun-plugin-specir con KIMUN_BIN del repo de kimun
- kimun pkg check --lean

## Done When

_Name the observable condition that makes the task complete._

Cada aspecto tiene clases, relaciones, al menos una forma, y un caso del blog que cumple y otro que viola
