---
sldb:
  by: agent
  at: '2026-12-15T02:43:36Z'
  authority: generated
  via: create_document
id: task-la-regla-de-invokes-de-specir-acepta-envoltorios-http-configurables-y-lee-el-method-del-segundo-argu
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

# la regla de invokes de specIR acepta envoltorios HTTP configurables y lee el method del segundo argumento

## Rationale

_Explain why this task exists or the business driver behind it._

Plan desk/drawer/plans/graph-ui-diccionario-de-componentes, nodo T6 (VIVO): extract/react_tsx.py:50-56 solo reconoce fetch.get y verbos canonicos; sldb ya trae las options del segundo argumento (875730516).

## Goal

_Describe the concrete result this task must produce._

Envoltorios (request, getJSON...) declarados en la configuracion del extract; el metodo HTTP sale de {method:'POST'} del segundo argumento.

## Scope

_State what is in scope and what is out of scope._

src/specir/extract/react_tsx.py y su configuracion; sin leer codigo en specIR (solo facts de sldb).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer desk/drawer/plans/graph-ui-diccionario-de-componentes/README.md (T4, T6) y los facts de llamadas de sldb.

## Validation

_List the checks required before this task can close._

- pytest de extract en rama y base.

## Done When

_Name the observable condition that makes the task complete._

Un fixture TSX sintetico con fetch(url,{method:'POST'}) y un envoltorio configurado produce invokes con su metodo; test.
