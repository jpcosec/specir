---
sldb:
  by: agent
  at: '2026-12-15T05:00:19Z'
  authority: generated
  via: create_document
id: task-specir-ux-coverage-cruza-el-diccionario-de-controles-con-los-localizadores-de-las-pruebas-e2e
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

# specir ux coverage cruza el diccionario de controles con los localizadores de las pruebas e2e

## Rationale

_Explain why this task exists or the business driver behind it._

Plan desk/drawer/plans/graph-ui-diccionario-de-componentes, nodo T9 (auditoria e8-109: VIVO). Con el diccionario (ux dictionary) hecho, falta saber que controles ya ejercita una prueba e2e y cuales no.

## Goal

_Describe the concrete result this task must produce._

specir ux coverage --store <.sldb> --tests <dir> [--format md|json] lista por vista cada control con su localizador y si alguna prueba e2e lo usa (get_by_test_id, get_by_role con name, data-testid), y el porcentaje cubierto.

## Scope

_State what is in scope and what is out of scope._

src/specir/ux/ (coverage junto a dictionary), el grupo ux de cli.py y tests. Los localizadores de las pruebas salen de facts de sldb (code_facts de Python), no de leer codigo en specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Reusar build_dictionary; pedir a sldb los facts de llamadas de los tests e2e (ver que trae code_facts para get_by_test_id/get_by_role); si falta algo, nota a sldb y parar.

## Validation

_List the checks required before this task can close._

- pytest del test nuevo en rama y base.

## Done When

_Name the observable condition that makes the task complete._

Sobre un store sintetico y un test e2e sintetico, coverage marca cubiertos los controles cuyos localizadores aparecen y da el porcentaje; md y json deterministas.
