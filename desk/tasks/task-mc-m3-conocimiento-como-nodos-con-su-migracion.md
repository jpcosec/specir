---
sldb:
  by: agent
  at: '2026-12-18T08:02:26Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3-conocimiento-como-nodos-con-su-migracion
status: ready_for_closeout
summary: ''
tags: []
current_node: ritual-closeout
history:
- task_hands_to_testing
- task_hands_to_closeout
references:
- bcfb3304
- 37ca74d3
- 3a67bd09
- e8a4fac9
- repo-kimun-plugin-specir:b8981f4
- repo-kimun-plugin-specir:4508643
- desk/drawer/plans/modelo-coherente/m3-grupos.yaml
- desk/drawer/plans/modelo-coherente/m3-grupos-specir.yaml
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

JP, 2026-12-17: lo que en deskops eran átomos acá son nodos del grafo; specIR declara un migrate.sh y un migrate.md. El mismo día decidió que todo specIR vive en kimun y que sldb queda solo como origen de la mudanza, así que se muda también el spec ya escrito.

## Goal

_Describe the concrete result this task must produce._

Cada tipo de conocimiento estable tiene su clase en la ontología, y los átomos y los specs que hoy están en stores de sldb se pueden mudar a kimun.

## Scope

_State what is in scope and what is out of scope._

onto de kimun-plugin-specir; migrate.sh (determinista) y migrate.md (guía para un agente que corrige lo que el script deja pendiente), para átomos, nodos del spec y sus relaciones. Fuera: mudar los repos de verdad; se ensaya sobre copias de los stores de specIR y de deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar mc-f5: a qué clase va cada átomo depende de la tabla de M1b. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- migrate.sh sobre una copia del desk de specIR y otra del spec de deskops (desk/spec)
- kimun doctor sobre cada resultado

## Done When

_Name the observable condition that makes the task complete._

Sobre esas copias, todo átomo, nodo y relación queda convertido o listado como pendiente, ninguno se pierde en silencio, y kimun da sobre lo mudado el mismo veredicto que daba leyendo el store de sldb.
