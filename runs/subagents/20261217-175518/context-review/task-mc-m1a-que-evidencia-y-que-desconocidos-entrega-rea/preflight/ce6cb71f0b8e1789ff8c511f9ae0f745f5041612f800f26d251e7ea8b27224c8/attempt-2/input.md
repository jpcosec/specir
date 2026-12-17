FILE:desk/tasks/task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea.md
---
sldb:
  by: agent
  at: '2026-12-17T14:47:11Z'
  authority: generated
  via: save_document_payload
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

Un documento, docs/modelo/rea.md. REA se usa para correrla una vez y aprender de su salida; specIR no queda dependiendo de ella. Se corre sobre tests/fixtures/blog_frontend de specIR. Fuera: declarar clases en la ontología (es M1d).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Con las herramientas MCP de REA, analizar tests/fixtures/blog_frontend (analyze_javascript_application o analyze_web_bundle). 2. Registrar un desconocido con record_unknown, listarlo con list_unknowns y exportar el paquete con export_evidence_bundle hacia una carpeta temporal fuera del repo. 3. Escribir una tabla con cada campo devuelto: qué significa, con qué término de PROV-O corresponde (o "sin correspondencia") y si specIR lo toma. Se toma si sirve para una de tres cosas: citar la evidencia desde más de un hecho, saber de dónde salió, o cerrar un desconocido; lo demás se descarta con su motivo. Si REA no puede analizar el fixture, la tarea no se cierra: se guarda el error en el documento y se le pregunta a JP si se prueba con otra aplicación.

## Validation

_List the checks required before this task can close._

- docs/modelo/rea.md tiene una evidencia y un desconocido reales, cada uno con la herramienta y los argumentos que lo produjeron
- la tabla cubre todos los campos de esos dos ejemplos

## Done When

_Name the observable condition that makes the task complete._

Cada campo de los dos ejemplos tiene significado, correspondencia y decisión de tomarlo o no.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

