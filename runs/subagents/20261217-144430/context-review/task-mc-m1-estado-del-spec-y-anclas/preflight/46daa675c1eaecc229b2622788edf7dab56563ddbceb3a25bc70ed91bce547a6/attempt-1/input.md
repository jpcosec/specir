FILE:desk/tasks/task-mc-m1-estado-del-spec-y-anclas.md
---
sldb:
  by: agent
  at: '2026-12-17T14:41:35Z'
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

Un elemento del spec tiene estado, se ancla al docstring que lo implementa y se sabe si sigue verificado.

## Scope

_State what is in scope and what is out of scope._

Agregado: no tiene trabajo propio, lo cumplen sus siete micro M1a a M1g, que definen estados, anclas, evidencia y versiones. Fuera: modelos nuevos en el specIR de Python.

## Implementation Path

_Outline the expected implementation route or affected surface._

Siete micro en cinco fases del Board. mc-f1: M1a, M1b y M1c en paralelo, porque solo M1c edita la ontología. Después en serie, porque todas la editan: M1d (mc-f2), M1e (mc-f3), M1f (mc-f4), M1g (mc-f5). Cada fase se cierra con su validación de integración y la revisión de sus pills. Al cerrar mc-f5 se redactan completas las micro de M2, M3 y M6.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean (responde ok y cero findings)

## Done When

_Name the observable condition that makes the task complete._

Un elemento pasa de por implementar a implementado solo si sus pruebas corren, y cambiar su docstring le quita el verificado

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1-estado-del-spec-y-anclas: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

