FILE:desk/tasks/task-mc-m1-estado-del-spec-y-anclas.md
---
sldb:
  by: agent
  at: '2026-12-17T14:29:13Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1-estado-del-spec-y-anclas
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea
- task-mc-m1b-como-se-verifica-lo-que-no-se-ancla
- task-mc-m1c-el-estado-de-un-elemento-del-spec
- task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios
- task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa
- task-mc-m1f-implementado-exige-comprobacion
- task-mc-m1g-versiones-y-migraciones-de-un-elemento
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

Siete micro en cinco fases del Board. mc-f1: M1a, M1b y M1c en paralelo, porque solo M1c edita la ontología. Después en serie, porque todas la editan: M1d (mc-f2), M1e (mc-f3), M1f (mc-f4), M1g (mc-f5). Cada fase se cierra con su validación de integración y la revisión de sus pills. Al cerrar mc-f5 se redactan completas las micro de M2, M3 y M6.

## Validation

_List the checks required before this task can close._

- pytest de kimun-plugin-specir con KIMUN_BIN del repo de kimun
- kimun pkg check --lean

## Done When

_Name the observable condition that makes the task complete._

Un elemento pasa de por implementar a implementado solo si sus pruebas corren, y cambiar su docstring le quita el verificado

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1-estado-del-spec-y-anclas: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

