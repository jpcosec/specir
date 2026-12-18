---
sldb:
  by: agent
  at: '2026-12-18T08:22:38Z'
  authority: generated
  via: save_document_payload
id: task-mc-m5-documentos-por-composicion
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m4-todos-los-aspectos
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M5 documentos por composicion

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: API, estilo y componentes se declaran una sola vez y el documento que cubre todo es una composición transversal

## Goal

_Describe the concrete result this task must produce._

Un documento de spec se compone de elementos declarados una sola vez

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: relación de composición y vista que arma el documento, con la pantalla del blog como caso. Solo documentos estables (spec, ADR), no tareas

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar M4: compone elementos que M4 declara. El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md, en la sección Microtareas. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k composition

## Done When

_Name the observable condition that makes the task complete._

Cambiar el estilo o un componente se ve en todos los documentos que lo componen, sin editarlos
