---
sldb:
  by: agent
  at: '2026-12-15T02:43:28Z'
  authority: generated
  via: create_document
id: task-specir-ux-dictionary-proyecta-el-diccionario-de-controles-por-vista-en-md-y-json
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

# specir ux dictionary proyecta el diccionario de controles por vista en md y json

## Rationale

_Explain why this task exists or the business driver behind it._

Plan desk/drawer/plans/graph-ui-diccionario-de-componentes, nodo T8 (auditoria e8-109 2026-12-14: VIVO). Los controles ya estan en el store (specir_nodes los lista) pero no hay proyeccion por vista.

## Goal

_Describe the concrete result this task must produce._

specir ux dictionary --store <.sldb> [--view <id>] --format md|json lista por vista sus controles con localizador, accion e invokes.

## Scope

_State what is in scope and what is out of scope._

src/specir/cli.py grupo ux y un modulo de proyeccion en specir; lee el store por sldb.api.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer desk/drawer/plans/graph-ui-diccionario-de-componentes/README.md (T8) y el grupo ux de cli.py; reusar lo que lista specir_nodes.

## Validation

_List the checks required before this task can close._

- pytest del test nuevo en rama y base.

## Done When

_Name the observable condition that makes the task complete._

El comando da md y json deterministas sobre un store sintetico; test.
