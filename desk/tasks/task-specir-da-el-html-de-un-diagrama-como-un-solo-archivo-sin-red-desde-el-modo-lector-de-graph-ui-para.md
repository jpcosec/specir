---
sldb:
  by: agent
  at: '2026-12-12T15:17:25Z'
  authority: generated
  via: create_document
id: task-specir-da-el-html-de-un-diagrama-como-un-solo-archivo-sin-red-desde-el-modo-lector-de-graph-ui-para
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

# specir da el HTML de un diagrama como un solo archivo sin red desde el modo lector de graph_ui, para retirar el visor BPMN

## Rationale

_Explain why this task exists or the business driver behind it._

El panel de ftcourier publica en producción los rendered/*.bpmn.html de specir (bpmn_viewer): /api/diagramas los lista y /diagramas/<carpeta>/<nombre> sirve esa página autocontenida, sin red (ftcourier src/ftcourier/app/api.py:82-118, pantalla Diagramas, FTC-36). graph_ui ya exporta el modo lector como HTML autocontenido (1a88667, /api/notation/export con elk vendorizado), pero desde su servidor y un spec del store. ftcourier cambia su Makefile y su panel cuando exista el reemplazo; hasta entonces el visor BPMN se queda.

## Goal

_Describe the concrete result this task must produce._

Que specir render (o el comando que corresponda) dé, a partir de un spec YAML de actividad con particiones, un HTML de un solo archivo que funcione sin red y lo dibuje con el modo lector de graph_ui, sin levantar un servidor.

## Scope

_State what is in scope and what is out of scope._

Dentro: el camino de specir para pedir ese HTML al modo lector de graph_ui sin servidor (store temporal con el spec, vista resuelta por sldb.api, export de graph_ui como función o comando); prueba de que el archivo no hace pedidos de red. Fuera: borrar bpmn_viewer (eso se hace cuando ftcourier haya migrado), cambiar el panel de ftcourier. Si graph_ui no ofrece el export sin servidor, se le pide por su inbox y esta tarea espera.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer cómo graph_ui arma el export (frontends/mindmap y /api/notation/export, commit 1a88667) y si se puede llamar como función Python o CLI. Con un spec de ejemplo de actividad con carriles (sintético, como el de flujo-de-datos de ftcourier), comparar contra la salida de bpmn_viewer qué ve una persona: pool, carriles, pasos, eventos, notas.

## Validation

_List the checks required before this task can close._

- pytest de la prueba nueva (archivo único, sin URLs externas, nombra los nodos del spec)

## Done When

_Name the observable condition that makes the task complete._

Un spec YAML de actividad sale como un .html de un solo archivo que abre sin red y muestra pool, carriles, pasos, eventos y notas; ftcourier recibe el commit para migrar.
