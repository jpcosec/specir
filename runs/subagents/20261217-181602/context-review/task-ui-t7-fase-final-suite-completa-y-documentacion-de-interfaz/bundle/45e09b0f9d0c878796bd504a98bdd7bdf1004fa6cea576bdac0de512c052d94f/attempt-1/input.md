FILE:desk/tasks/task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz.md
---
sldb:
  by: agent
  at: '2026-12-17T18:15:35Z'
  authority: generated
  via: save_document_payload
id: task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz
status: draft
summary: ''
tags:
- host:robocop2
- system:specir
current_node: ritual-execution
history: []
references:
- skills/use-specir/SKILL.md
- docs/modelo/README.md
depends_on:
- task-ui-t2-notacion-ifml-y-vistas-de-interfaz
- task-ui-t4-tareas-de-pantalla-desde-el-modelo
- task-ui-t5-contrato-de-los-datos-de-demo
- task-ui-t6-extractor-de-operaciones-desde-openapi
pills: []
files: []
pointers: []
task_type: task.code
phase: mc-f0
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ui T7 fase final suite completa y documentacion de interfaz

## Rationale

_Explain why this task exists or the business driver behind it._

Es el cierre del piloto del modelo de interfaz. La suite completa necesita Chrome para los tests de mermaid, y este computador no lo tiene: aquí fallan 42 por el ambiente (mermaid sin Chrome y specir sin instalar como paquete). robocop2 sí tiene Chrome.

## Goal

_Describe the concrete result this task must produce._

La suite completa pasa y el uso desde otro repo queda documentado

## Scope

_State what is in scope and what is out of scope._

skills/use-specir/SKILL.md y la corrida de la suite. Fuera: cambiar src/ dentro de esta tarea; si la suite falla por src/, lo arregla otra tarea (paso 3).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. En skills/use-specir/SKILL.md, una sección "Modelo de interfaz" que explique cinco usos desde otro repo. No hay comando de CLI para ellos: son funciones de Python. Los cinco: (a) matriz y habilitación, build_matrix y build_enablement de specir.ux.matrix; (b) ficha, build_lab de specir.ux.lab; (c) tareas de pantalla, build_screen_tasks de specir.ux.screen_tasks; (d) contrato de datos de demo, check_contract de specir.ux.contract; (e) operaciones desde OpenAPI, extract_openapi de specir.extract.openapi. De cada uno: qué recibe, qué entrega y una llamada de ejemplo, tomada de su test en tests/ux o de tests/extract/test_openapi_extraction.py. Cada ejemplo se corre antes de escribirlo. 2. En el checkout de specIR de robocop2 (/mnt/ssd/proyectos/SLDB_1/specir), con git pull de main, correr el comando que está en la clave integrate.suite de desk/config.json. 3. Por cada excepción distinta (tipo y mensaje), una tarea nueva con su salida. Esa tarea nueva arregla la causa, aunque esté en src/, y se agrega a depends_on de esta: mientras haya una abierta, esta no se cierra. Cuando cierran todas se repite el paso 2, hasta que pase. No se saltan tests.

## Validation

_List the checks required before this task can close._

- en robocop2, el comando integrate.suite de desk/config.json

## Done When

_Name the observable condition that makes the task complete._

La suite completa pasa en robocop2 sobre el main integrado y la skill explica los cinco usos.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:instruccion
Cold-bundle de la tarea task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- en robocop2, el comando integrate.suite de desk/config.json

