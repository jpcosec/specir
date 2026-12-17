FILE:desk/tasks/task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea.md
---
sldb:
  by: agent
  at: '2026-12-17T14:25:28Z'
  authority: generated
  via: create_document
id: task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/README.md
depends_on:
- task-mc-m0-cerrar-lo-abierto
pills:
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
files:
- docs/modelo/rea.md
pointers: []
task_type: task.docs
phase: mc-f1
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1a que evidencia y que desconocidos entrega REA

## Rationale

_Explain why this task exists or the business driver behind it._

JP pidió tomar lo bueno de REA. Lo que se quiere tomar (evidencia con identidad y registro de desconocidos) se conoce por su documentación y su lista de herramientas, no por haberlo corrido.

## Goal

_Describe the concrete result this task must produce._

Un documento que dice, con salida real, qué campos tiene una evidencia y un desconocido en REA, y cuáles toma specIR.

## Scope

_State what is in scope and what is out of scope._

docs/modelo/rea.md. Se corre REA sobre el frontend del blog de los fixtures de specIR. Fuera: declarar clases en la ontología (es M1d) y depender de REA.

## Implementation Path

_Outline the expected implementation route or affected surface._

Ubicar el frontend del blog en tests/fixtures. Con las herramientas MCP de REA: analizar el bundle o la aplicación JavaScript, registrar un desconocido (record_unknown), listarlo, y exportar el paquete de evidencia. Para cada campo de lo obtenido: qué significa, con qué término de PROV-O corresponde y si specIR lo toma. Si REA no puede analizar el fixture, decirlo con el error y terminar ahí; no inventar la salida.

## Validation

_List the checks required before this task can close._

- docs/modelo/rea.md tiene un ejemplo real de evidencia y uno de desconocido, cada uno con el comando que lo produjo

## Done When

_Name the observable condition that makes the task complete._

M1d puede escribir sus clases leyendo solo ese documento.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

