---
sldb:
  by: agent
  at: '2026-12-17T13:57:46Z'
  authority: generated
  via: create_document
id: task-mc-m1-estado-del-spec-y-anclas
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m0-cerrar-lo-abierto
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1 estado del spec y anclas

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: el spec se declara antes que el código y specIR comprueba cuándo quedó implementado

## Goal

_Describe the concrete result this task must produce._

Un elemento del spec tiene estado, se ancla al docstring que lo implementa y se sabe si sigue verificado

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: onto, readers, views. Máquina de estados en SCXML, ancla al docstring, verificación de lo que no se ancla, versiones y migraciones, evidencia y desconocidos (antes, probar REA sobre el blog). Fuera: modelos nuevos en Python

## Implementation Path

_Outline the expected implementation route or affected surface._

Microtareas y orden en desk/drawer/plans/modelo-coherente/README.md, sección M1. Cada micro valida solo con el test que toca.

## Validation

_List the checks required before this task can close._

- pytest de kimun-plugin-specir con KIMUN_BIN del repo de kimun
- kimun pkg check --lean

## Done When

_Name the observable condition that makes the task complete._

Un elemento pasa de por implementar a implementado solo si sus pruebas corren, y cambiar su docstring le quita el verificado
