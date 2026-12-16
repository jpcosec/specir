---
sldb:
  by: agent
  at: '2026-12-16T04:00:18Z'
  authority: generated
  via: create_document
id: task-specir-diagram-render-mermaid-escribe-el-mmd-aunque-falte-chrome-y-no-llama-rechazo-a-un-motor-ausen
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

# specir diagram render mermaid escribe el mmd aunque falte chrome y no llama rechazo a un motor ausente

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261216-003210-unclear-specir-diagram-render-renderer-mermaid-falla-sin-chrome-y-no-deja-el-mmd de deskops: con specir main 8f442d3, 'specir diagram render piezas.yml --out out --renderer mermaid' en una máquina sin Chrome para puppeteer sale con 'mermaid engine (mmdc) rejected the diagram: Could not find Chrome' y out/ queda vacío: no hay forma de obtener el texto Mermaid.

## Goal

_Describe the concrete result this task must produce._

El .mmd se escribe siempre; si mmdc no puede correr por falta de navegador (o mmdc no está), se avisa como motor no disponible, con código de salida distinto de un diagrama inválido, y no como rechazo; un diagrama que mmdc sí rechaza sigue siendo error.

## Scope

_State what is in scope and what is out of scope._

src/specir/visual (renderer mermaid y su validación) y tests.

## Implementation Path

_Outline the expected implementation route or affected surface._

Distinguir el error de entorno de mmdc (Could not find Chrome / ejecutable ausente) del rechazo del diagrama; escribir el .mmd antes de validar.

## Validation

_List the checks required before this task can close._

- pytest de las pruebas del renderer mermaid.

## Done When

_Name the observable condition that makes the task complete._

Pruebas: con un mmdc falso que falla por Chrome, el .mmd queda escrito y el mensaje dice motor no disponible; con un mmdc falso que rechaza, sigue el error de diagrama rechazado.
