---
sldb:
  by: agent
  at: '2026-12-12T10:17:19Z'
  authority: generated
  via: create_document
id: task-antonia-html-espera-las-fuentes-antes-de-dibujar-mermaid-como-hacia-spec2viz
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

# antonia-html espera las fuentes antes de dibujar mermaid, como hacía spec2viz

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de ftcourier 20261212-071649-unclear-ftcourier-con-specir-82aa482-mermaid-igual-bpmn-sin-pool-ni-lanes-y-antonia-html-sin-espera-de-fuentes: spec2viz llamaba mermaid.run() después de document.fonts.ready y de cargar 14px Manrope, con startOnLoad false, para que las cajas no corten la última letra; specir (src/specir/visual/renderers/antonia_html.py) volvió a startOnLoad: true sin esa espera. Ejemplo: rendered/datos/flujo-de-datos.html de ftcourier; la versión de spec2viz está en el commit bb3de1d de ftcourier y la regla en origin/legacy de specir.

## Goal

_Describe the concrete result this task must produce._

Que el HTML de antonia-html inicialice mermaid con startOnLoad false y llame a mermaid.run() cuando las fuentes (Manrope 14px) estén cargadas.

## Scope

_State what is in scope and what is out of scope._

Dentro: la plantilla de antonia_html.py y una prueba. Fuera: otros renderers HTML (se borrarán con el modo lector de graph_ui) y el BPMN (tarea de paridad BPMN aparte).

## Implementation Path

_Outline the expected implementation route or affected surface._

Ver en origin/legacy cómo lo hacía spec2viz; aplicar la misma capacidad en la plantilla; prueba que el HTML generado tenga startOnLoad false y la espera de document.fonts.ready antes de mermaid.run().

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests -k antonia

## Done When

_Name the observable condition that makes the task complete._

El HTML de antonia-html no dibuja mermaid antes de document.fonts.ready y de cargar Manrope, y la prueba lo verifica.
