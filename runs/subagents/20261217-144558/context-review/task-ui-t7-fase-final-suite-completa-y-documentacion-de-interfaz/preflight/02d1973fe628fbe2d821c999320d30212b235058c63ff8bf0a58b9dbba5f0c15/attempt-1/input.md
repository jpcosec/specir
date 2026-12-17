FILE:desk/tasks/task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz.md
---
sldb:
  by: agent
  at: '2026-12-17T14:40:46Z'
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
- rama ui-model (subida, sin integrar a main)
- 'pendiente: actualizar las aserciones de tests/test_package_declaration.py, tests/test_install.py
  y tests/models/test_screens_and_navigation.py (tipos, relaciones y glifos nuevos)'
- 'pendiente: comandos en la CLI para matriz, ficha, tareas, contrato y OpenAPI; docs
  y skills/use-specir'
- 'pendiente: suite completa, rebase sobre main, squash y cierre de T1-T7'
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

skills/use-specir/SKILL.md y la corrida de la suite. Fuera: cambiar src/.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. En skills/use-specir/SKILL.md, una sección de modelo de interfaz que explique cinco usos desde otro repo, con lo que existe hoy: no hay comando de CLI para los cuatro primeros, son funciones de Python. build_matrix y build_enablement (src/specir/ux/matrix.py), build_lab (lab.py), build_screen_tasks (screen_tasks.py), check_contract (contract.py), y la extracción desde OpenAPI en src/specir/extract. De cada uno: qué recibe, qué entrega y un ejemplo. 2. En robocop2, con main integrado, correr la suite con el comando integrate.suite de desk/config.json. 3. Por cada test que falle, una tarea nueva con su salida; tests que fallan por la misma excepción van en una. No se saltan tests.

## Validation

_List the checks required before this task can close._

- en robocop2, el comando integrate.suite de desk/config.json

## Done When

_Name the observable condition that makes the task complete._

La suite completa pasa en robocop2 sobre el main integrado y la skill explica los cinco usos.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-ui-t7-fase-final-suite-completa-y-documentacion-de-interfaz: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

