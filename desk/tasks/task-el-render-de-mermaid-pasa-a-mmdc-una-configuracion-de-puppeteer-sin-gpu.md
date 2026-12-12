---
sldb:
  by: agent
  at: '2026-12-12T21:44:46Z'
  authority: generated
  via: create_document
id: task-el-render-de-mermaid-pasa-a-mmdc-una-configuracion-de-puppeteer-sin-gpu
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

# el render de mermaid pasa a mmdc una configuración de puppeteer sin GPU

## Rationale

_Explain why this task exists or the business driver behind it._

Nota reenviada de mepu 20261127-150216: el render de mermaid (mmdc con Chrome headless de puppeteer) se traba en la GPU (procesos gpu-process en estado D sobre /dev/dri/renderD128, imposibles de matar, se acumulan y llenan swap). Hoy cada agente lo esquiva con variables de entorno (VK_ICD_FILENAMES=/nonexistent, LIBGL_ALWAYS_SOFTWARE=1, GALLIUM_DRIVER=llvmpipe).

## Goal

_Describe the concrete result this task must produce._

Que toda llamada de specIR a mmdc use una configuración de puppeteer sin GPU, sin depender de que el agente exporte variables.

## Scope

_State what is in scope and what is out of scope._

Dentro: donde specIR llama a mmdc (lint_mermaid, assert_mermaid_ok y el render que lo use): un puppeteer config con args --disable-gpu --use-angle=swiftshader --no-sandbox según corresponda, pasado con -p; prueba de que la llamada lleva ese config. Fuera: cambiar mmdc o puppeteer.

## Implementation Path

_Outline the expected implementation route or affected surface._

grep de mmdc en src. El archivo de config se genera en un tmp o vive como dato del paquete.

## Validation

_List the checks required before this task can close._

- pytest de la prueba nueva

## Done When

_Name the observable condition that makes the task complete._

Toda invocación de mmdc desde specIR lleva -p con --disable-gpu; la prueba lo comprueba sin necesitar mmdc instalado (mock del subprocess).
